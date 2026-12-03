"""Fetch NHL shootout data (skaters + goalies) for seasons 2015-16 .. 2025-26.

Source: NHL Stats API (api.nhle.com/stats/rest), public endpoints
  /en/skater/shootout  and  /en/goalie/shootout
Paginated via start/limit. Each row carries season totals AND career totals.
"""
import json, time, urllib.request, os

BASE = "https://api.nhle.com/stats/rest/en"
SEASONS = [f"{y}{y+1}" for y in range(2015, 2026)]  # 20152016 .. 20252026
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 passion-projects research"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch_all(kind, season):
    rows, start = [], 0
    while True:
        url = f"{BASE}/{kind}/shootout?cayenneExp=seasonId={season}&limit=100&start={start}"
        d = get(url)
        batch = d["data"]
        rows.extend(batch)
        if len(batch) < 100:
            break
        start += 100
    return rows

for kind in ("skater", "goalie"):
    rows = []
    for s in SEASONS:
        season_rows = fetch_all(kind, s)
        for row in season_rows:
            row["_season"] = s
        rows.extend(season_rows)
        print(kind, s, len(season_rows))
        time.sleep(0.2)
    with open(os.path.join(DATA, f"{kind}_shootout_2015_2026.json"), "w") as f:
        json.dump(rows, f)
    print(kind, "total rows:", len(rows))
