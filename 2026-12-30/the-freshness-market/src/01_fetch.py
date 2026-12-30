"""Fetch NHL shift charts + play-by-play for the 2023-24 and 2024-25 regular
seasons (2,624 games).

Sources (NHL public API):
  shifts: https://api.nhle.com/stats/rest/en/shiftcharts?cayenneExp=gameId={id}
  pbp:    https://api-web.nhle.com/v1/gamecenter/{id}/play-by-play

Raw JSON is cached gzipped under data/raw/ (gitignored); re-runs only fetch
what is missing. Fresh requests.get per call: keep-alive sessions hang through
the egress proxy under sustained polling (see repo AGENTS notes).
"""
import gzip
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
os.makedirs(RAW, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (passion-projects research)"}
SEASONS = [2023, 2024]
GAMES_PER_SEASON = 1312


def game_ids():
    for season in SEASONS:
        for n in range(1, GAMES_PER_SEASON + 1):
            yield season * 1000000 + 20000 + n


def fetch_one(kind, game_id):
    path = os.path.join(RAW, f"{kind}_{game_id}.json.gz")
    if os.path.exists(path):
        return "cached"
    if kind == "shifts":
        url = ("https://api.nhle.com/stats/rest/en/shiftcharts"
               f"?cayenneExp=gameId={game_id}")
    else:
        url = f"https://api-web.nhle.com/v1/gamecenter/{game_id}/play-by-play"
    for attempt in range(5):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 404:
                return "404"
            if r.status_code == 429:
                time.sleep(30 * (attempt + 1))
                continue
            r.raise_for_status()
            data = r.json()
            if kind == "shifts" and not data.get("data"):
                return "empty"
            if kind == "pbp" and "plays" not in data:
                return "unexpected"
            with gzip.open(path, "wt") as f:
                json.dump(data, f)
            return "ok"
        except Exception:
            time.sleep(2 ** attempt)
    return "failed"


def main():
    jobs = [(kind, gid) for gid in game_ids() for kind in ("shifts", "pbp")]
    counts = {}
    done = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        for res in ex.map(lambda j: fetch_one(*j), jobs):
            counts[res] = counts.get(res, 0) + 1
            done += 1
            if done % 500 == 0:
                print(done, counts, flush=True)
    print("FINAL", counts)


if __name__ == "__main__":
    main()
