"""Fetch Kworb's Spotify artist tables (snapshot 2026-12-20).

Two static tables:
- /spotify/artists.html   top 3,000 artists by lifetime streams, with
  total / as-lead / solo / as-feature stream splits and daily streams.
  Units on the page are millions of streams.
- /spotify/listeners.html top 2,500 artists by monthly listeners, with
  current listeners, peak rank and peak listeners.

Kworb's "solo" = tracks where the artist is the only credited name.
"As lead" includes co-billed lead credits; "as feature" is streams on
tracks where someone else leads. Lead + feature = total; solo is a
subset of lead. Co-lead (lead minus solo) is derived in analysis.

Raw HTML is saved so the snapshot is auditable after Kworb updates.
"""
import csv
import os
import re
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rosters import ROSTERS

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(BASE, "data", "raw")
HEADERS = {"User-Agent": "Mozilla/5.0 (research; Musing with Mike build #102)"}


def fetch(url, fname):
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    r.encoding = "utf-8"
    path = os.path.join(RAW, fname)
    with open(path, "w", encoding="utf-8") as f:
        f.write(r.text)
    print(f"{url} -> {fname} ({len(r.text):,} chars)")
    return r.text


def table_rows(html):
    rows = []
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        cells = [
            re.sub(r"<[^>]+>", "", c).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)
        ]
        link = re.search(r'href="(/spotify/artist/[^"]+)"', row)
        rows.append((cells, link.group(1) if link else ""))
    return rows


def num(s):
    s = s.replace(",", "").strip()
    return float(s) if s not in ("", "-") else 0.0


def main():
    os.makedirs(RAW, exist_ok=True)
    artists_html = fetch("https://kworb.net/spotify/artists.html",
                         "kworb_artists_2026-12-20.html")
    listeners_html = fetch("https://kworb.net/spotify/listeners.html",
                           "kworb_listeners_2026-12-20.html")

    artists = []
    for cells, link in table_rows(artists_html)[1:]:
        if len(cells) != 6:
            continue
        artists.append({
            "artist": cells[0],
            "streams_m": num(cells[1]),
            "daily_m": num(cells[2]),
            "lead_m": num(cells[3]),
            "solo_m": num(cells[4]),
            "feature_m": num(cells[5]),
            "artist_page": link,
        })
    listeners = {}
    for cells, _ in table_rows(listeners_html)[1:]:
        if len(cells) != 6:
            continue
        listeners[cells[1].lower()] = {
            "listeners_rank": int(cells[0]),
            "monthly_listeners": num(cells[2]),
            "peak_rank": cells[4],
            "peak_listeners": num(cells[5]),
        }
    print(f"artists table: {len(artists)} rows, "
          f"cutoff {artists[-1]['streams_m']:,.0f}M streams")
    print(f"listeners table: {len(listeners)} rows")

    with open(os.path.join(BASE, "data", "kworb_artists.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(artists[0].keys()))
        w.writeheader()
        w.writerows(artists)

    by_name = {a["artist"].lower(): a for a in artists}
    roster_rows = []
    for genre, entries in ROSTERS.items():
        matched = 0
        for name, cohort in entries:
            a = by_name.get(name.lower())
            row = {"genre": genre, "cohort": cohort, "roster_name": name,
                   "in_top3000": bool(a)}
            if a:
                matched += 1
                row.update(a)
                row.update(listeners.get(name.lower(), {
                    "listeners_rank": "", "monthly_listeners": "",
                    "peak_rank": "", "peak_listeners": ""}))
            roster_rows.append(row)
        print(f"{genre}: {matched}/{len(entries)} in top 3000; missing: "
              + ", ".join(n for n, _ in entries
                          if n.lower() not in by_name))

    fields = ["genre", "cohort", "roster_name", "in_top3000", "artist",
              "streams_m", "daily_m", "lead_m", "solo_m", "feature_m",
              "artist_page", "listeners_rank", "monthly_listeners",
              "peak_rank", "peak_listeners"]
    with open(os.path.join(BASE, "data", "roster_matched.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(roster_rows)
    print("wrote data/kworb_artists.csv and data/roster_matched.csv")


if __name__ == "__main__":
    main()
