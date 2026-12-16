"""Sample US supplement labels for 12 biohacking molecules from NIH DSLD.

Sampling design: for each ingredient, search-filter returns a relevance-ranked
list. We take 24-label windows at the 0/20/40/60/80th percentiles of that
list (120 ids), then systematically keep every second id -> ~60 labels per
ingredient spread across the relevance spectrum (hero products at the top,
incidental mentions in multivitamins/blends at the tail). Each label is then
fetched in full so ingredient amounts, serving sizes, entry year and
off-market status come from the label itself, not the search index.

DSLD API rate limit is 1,000 requests/hour/IP without a key; this script
makes ~12*5 search + ~720 label requests. Raw labels are cached to
data/raw/labels.jsonl (gitignored) and the script resumes from cache.
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

BASE = "https://api.ods.od.nih.gov/dsld/v9"
ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "data", "raw")
os.makedirs(RAW, exist_ok=True)
CACHE = os.path.join(RAW, "labels.jsonl")

INGREDIENTS = {
    "melatonin": "melatonin",
    "vitamin_d": '"vitamin D3"',
    "vitamin_b12": '"vitamin B12"',
    "magnesium": '"magnesium glycinate"',
    "zinc": '"zinc picolinate"',
    "ashwagandha": "ashwagandha",
    "creatine": '"creatine monohydrate"',
    "l_theanine": '"L-theanine"',
    "berberine": "berberine",
    "nmn": '"nicotinamide mononucleotide"',
    "lions_mane": '"lion\'s mane"',
    "tongkat_ali": '"tongkat ali"',
}

HEADERS = {"User-Agent": "musing-with-mike-daily-build/1.0 (research)"}


def get(url, params=None):
    # fresh connection per call: keep-alive sessions hang through the egress proxy
    last = None
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=60)
            if r.status_code == 429:
                time.sleep(30 * (attempt + 1))
                continue
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


def search_ids(query):
    """Return (total_count, sampled_ids) using percentile windows."""
    first = get(f"{BASE}/search-filter", params={"q": query, "size": 24, "from": 0})
    first.raise_for_status()
    payload = first.json()
    total = payload["stats"]["count"]
    ids = [h["_id"] for h in payload["hits"]]
    # Elasticsearch caps from+size at 10,000; sample percentiles of the
    # reachable window and disclose that for the huge vitamin categories.
    window = min(total, 10000)
    for frac in (0.2, 0.4, 0.6, 0.8):
        offset = int(window * frac)
        if offset + 24 > window:
            offset = max(0, window - 24)
        r = get(f"{BASE}/search-filter",
                params={"q": query, "size": 24, "from": offset})
        r.raise_for_status()
        ids += [h["_id"] for h in r.json()["hits"]]
        time.sleep(0.25)
    # dedupe, keep order, systematic every-second sample
    seen, uniq = set(), []
    for i in ids:
        if i not in seen:
            seen.add(i)
            uniq.append(i)
    return total, uniq[::2][:60]


def fetch_label(dsld_id):
    try:
        return get(f"{BASE}/label/{dsld_id}").json()
    except requests.RequestException:
        return None


def main():
    cached = {}
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            for line in f:
                rec = json.loads(line)
                cached[(rec["ingredient"], rec["dsld_id"])] = rec
    print(f"cache: {len(cached)} labels")

    plan = {}
    for name, query in INGREDIENTS.items():
        total, ids = search_ids(query)
        plan[name] = {"query": query, "total_labels": total, "sampled_ids": ids}
        print(f"{name:14s} total={total:6d} sampled={len(ids)}")
    with open(os.path.join(ROOT, "data", "sampling_plan.json"), "w") as f:
        json.dump(plan, f, indent=2)

    todo = [(name, i) for name, p in plan.items() for i in p["sampled_ids"]
            if (name, i) not in cached]
    print(f"fetching {len(todo)} labels")

    def job(item):
        name, dsld_id = item
        label = fetch_label(dsld_id)
        return {"ingredient": name, "dsld_id": dsld_id, "label": label}

    done = 0
    with open(CACHE, "a") as out, ThreadPoolExecutor(max_workers=4) as pool:
        for rec in pool.map(job, todo):
            out.write(json.dumps(rec) + "\n")
            out.flush()
            done += 1
            if done % 60 == 0:
                print(f"  {done}/{len(todo)}")
    print("done")


if __name__ == "__main__":
    main()
