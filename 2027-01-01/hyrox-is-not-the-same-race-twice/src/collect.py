#!/usr/bin/env python3
"""Collect complete HYROX open-division results (total + every station split)
for eight North American season-8 (2025/26) races from the official results
site (results.hyrox.com, Mika Timing).

The list view can be ranked by any single split, so fetching every ranking
for a race/sex and joining on the entry id (idp) reconstructs the full
split sheet for every finisher without scraping per-athlete detail pages.

Polite by construction: 4 concurrent fresh requests (no keep-alive session),
retries with backoff, every parsed page cached to data/cache/ so a rerun
never refetches. Raw names stay in the local cache only; the committed
dataset is anonymised in build_dataset.py.
"""
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from lxml import html

BASE = "https://results.hyrox.com/season-8/"
CACHE = os.path.join(os.path.dirname(__file__), "..", "data", "cache")
HEADERS = {"User-Agent": "Mozilla/5.0 (passion-projects research; contact via github mzhou-ds)"}

# Day-level division codes. The "Overall" lists are unreliable (Boston's is
# empty, Chicago's holds only a subset), and some day lists duplicate every
# athlete; merging dedupes on entry id. Verified 2027-01-01: each code's
# list title matches the race/day below.
RACES = {
    "boston": ["H_LR3MS4JICD4", "H_LR3MS4JICD3"],
    "toronto": ["H_LR3MS4JICD5", "H_LR3MS4JICD6", "H_LR3MS4JICD7"],
    "atlanta": ["H_LR3MS4JIEB2", "H_LR3MS4JIEC6"],
    "chicago": ["H_LR3MS4JIEEE", "H_LR3MS4JIF02", "H_LR3MS4JIF16"],
    "phoenix": ["H_LR3MS4JI124C", "H_LR3MS4JI124D", "H_LR3MS4JI124F"],
    "washington_dc": ["H_LR3MS4JI12ED", "H_LR3MS4JI12EE"],
    "houston": ["H_LR3MS4JI13C6", "H_LR3MS4JI13C7",
                "H_LR3MS4JI13C8", "H_LR3MS4JI13C9"],
    "miami": ["H_LR3MS4JI14CB", "H_LR3MS4JI14CC"],
    "ottawa": ["H_LR3MS4JI161E", "H_LR3MS4JI161F",
               "H_LR3MS4JI1621", "H_LR3MS4JI1622"],
}
RANKINGS = {
    "total": "time_finish_netto",
    "ski": "time_11",
    "sled_push": "time_12",
    "sled_pull": "time_13",
    "burpee": "time_14",
    "row": "time_15",
    "farmers": "time_16",
    "lunges": "time_17",
    "wall_balls": "time_18",
    "run_total": "time_49",
}


def page_url(event, sex, ranking, page):
    return (
        f"{BASE}?pid=list&fpid=list&lang=EN_CAP&event={event}&num_results=100"
        f"&page={page}&pidp=ranking_nav&ranking={ranking}"
        f"&search%5Bsex%5D={sex}&search%5Bage_class%5D=%25"
        f"&search%5Bnation%5D=%25&search_event={event}"
    )


def parse_page(text):
    tree = html.fromstring(text)
    rows = []
    for li in tree.xpath('//li[contains(@class,"list-group-item")]'):
        a = li.xpath('.//h4[contains(@class,"type-fullname")]/a')
        if not a:
            continue
        href = a[0].get("href") or ""
        m = re.search(r"idp=([^&]+)", href)
        name = a[0].text_content().strip()
        nation_m = re.search(r"\(([A-Z]{3})\)\s*$", name)
        age = [t.strip() for t in li.xpath(
            './/div[contains(@class,"type-age_class")]/text()') if t.strip()]
        times = [t.strip() for t in li.xpath(
            './/div[contains(@class,"type-actual_ranking_time") '
            'or contains(@class,"type-time")]/text()') if t.strip()]
        rows.append({
            "idp": m.group(1) if m else None,
            "name": re.sub(r"\s*\([A-Z]{3}\)\s*$", "", name),
            "nation": nation_m.group(1) if nation_m else None,
            "age_group": age[0] if age else None,
            "times": times,
        })
    count_m = re.search(r"([\d,]+) Results?", text)
    title_m = re.search(r"Results:\s*([^<]{3,80}?)\s*</", text)
    return {
        "count": int(count_m.group(1).replace(",", "")) if count_m else None,
        "title": title_m.group(1).strip() if title_m else None,
        "rows": rows,
    }


def fetch_page(race, event, sex, ranking_name, page):
    path = os.path.join(CACHE, f"{race}_{event}_{sex}_{ranking_name}_p{page}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    url = page_url(event, sex, RANKINGS[ranking_name], page)
    last_err = None
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=60, headers=HEADERS)  # fresh conn
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            parsed = parse_page(r.text)
            if not parsed["rows"] and (parsed["count"] or 0) >= 10:
                raise ValueError("no rows parsed")
            with open(path, "w") as f:
                json.dump(parsed, f)
            return parsed
        except Exception as e:  # noqa: BLE001 - retry any transient failure
            last_err = e
            time.sleep(3 * (attempt + 1) ** 2)
    raise RuntimeError(f"failed {race} {event} {sex} {ranking_name} p{page}: {last_err}")


def run_jobs(jobs, label):
    out, failed = {}, []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch_page, *j): j for j in jobs}
        for i, fut in enumerate(as_completed(futs), 1):
            try:
                out[futs[fut]] = fut.result()
            except Exception as e:  # noqa: BLE001
                failed.append(str(e))
            if i % 250 == 0:
                print(f"  {label} {i}/{len(jobs)}", flush=True)
    print(f"{label}: {len(out)}/{len(jobs)} ok, {len(failed)} failed", flush=True)
    for f in failed[:20]:
        print("FAIL", f, flush=True)
    return out, failed


def main():
    os.makedirs(CACHE, exist_ok=True)
    combos = [(race, ev, sex) for race, evs in RACES.items()
              for ev in evs for sex in "MW"]
    # Phase 1a: total-ranking first pages to learn which combos have a field.
    totals, failed = run_jobs([(r, e, s, "total", 1) for r, e, s in combos],
                              "totals p1")
    live = []
    for (race, ev, sex, _rk, _p), d in sorted(totals.items()):
        print(f"{race} {ev} {sex}: {d['title']} | {d['count']}", flush=True)
        if (d["count"] or 0) >= 10:
            live.append((race, ev, sex))
    # Phase 1b: first page of every other ranking for live combos.
    jobs = [(r, e, s, rk, 1) for r, e, s in live for rk in RANKINGS
            if rk != "total"]
    first, f2 = run_jobs(jobs, "rankings p1")
    first.update(totals)
    failed += f2
    # Phase 2: remaining pages of every live ranking.
    jobs2 = []
    for (race, ev, sex, rk, _p), d in first.items():
        if (race, ev, sex) not in live:
            continue
        pages = math.ceil((d["count"] or 0) / 100)
        jobs2 += [(race, ev, sex, rk, p) for p in range(2, pages + 1)]
    _done, f3 = run_jobs(jobs2, "remaining pages")
    failed += f3
    print(f"ALL DONE, failures={len(failed)}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
