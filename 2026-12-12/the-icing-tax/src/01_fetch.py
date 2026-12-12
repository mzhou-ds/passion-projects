"""Fetch NHL play-by-play for the 2023-24 and 2024-25 regular seasons.

Game IDs are sequential: 2023020001..2023021312 and 2024020001..2024021312
(32 teams x 82 games / 2 = 1,312 games per season). Raw JSON is cached
gzipped under data/raw/ (gitignored); re-runs only fetch what's missing.

Source: NHL public API, api-web.nhle.com/v1/gamecenter/{id}/play-by-play
"""
import gzip
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (passion-projects research)"}
SEASONS = [2023, 2024]  # season start years
GAMES_PER_SEASON = 1312


def fetch(game_id):
    path = os.path.join(RAW, f"{game_id}.json.gz")
    if os.path.exists(path):
        return game_id, "cached"
    url = f"https://api-web.nhle.com/v1/gamecenter/{game_id}/play-by-play"
    for attempt in range(5):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)  # fresh conn each time
            if r.status_code == 404:
                return game_id, "404"
            r.raise_for_status()
            data = r.json()
            if data.get("gameType") != 2 or "plays" not in data:
                return game_id, f"unexpected gameType={data.get('gameType')}"
            with gzip.open(path, "wt") as f:
                json.dump(data, f)
            return game_id, "ok"
        except Exception as e:  # noqa: BLE001 - retry with backoff
            if attempt == 4:
                return game_id, f"FAILED {e}"
            time.sleep(2 ** attempt)
    return game_id, "FAILED"


def main():
    ids = [s * 1000000 + 20000 + i for s in SEASONS for i in range(1, GAMES_PER_SEASON + 1)]
    # e.g. 2023 -> 2023020001
    ids = [int(f"{s}02{i:04d}") for s in SEASONS for i in range(1, GAMES_PER_SEASON + 1)]
    counts = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for n, (gid, status) in enumerate(ex.map(fetch, ids), 1):
            counts[status.split()[0]] = counts.get(status.split()[0], 0) + 1
            if status not in ("ok", "cached"):
                print(gid, status, flush=True)
            if n % 400 == 0:
                print(f"{n}/{len(ids)} {counts}", flush=True)
    print("done", counts)


if __name__ == "__main__":
    main()
