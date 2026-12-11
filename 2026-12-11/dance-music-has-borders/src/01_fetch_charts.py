"""Fetch iTunes top-songs charts (top 100) per storefront x genre, plus the
Apple Music most-played top 100 per storefront as a streaming cross-check.

iTunes RSS: https://itunes.apple.com/{cc}/rss/topsongs/limit=100/genre={id}/json
Apple Music: https://rss.applemarketingtools.com/api/v2/{cc}/music/most-played/100/songs.json

Raw responses are cached under data/raw/ so reruns never refetch.
Paced at 0.4s/request.
"""
import json
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import COUNTRIES, GENRES

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
HEADERS = {"User-Agent": "MusingWithMike/1.0 (research; passion-projects daily build)"}


def fetch(url, path):
    if os.path.exists(path):
        return "cached"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                json.dump(r.json(), open(path, "w"))
                return "ok"
            if r.status_code in (403, 404):
                return f"http{r.status_code}"
        except Exception as e:
            print(f"  retry {attempt}: {e}", flush=True)
        time.sleep(2 * (attempt + 1))
    return "fail"


def jobs():
    for cc in COUNTRIES:
        for genre, gid in GENRES.items():
            path = os.path.join(RAW, f"itunes_{genre}_{cc}.json")
            if gid is None:
                url = f"https://itunes.apple.com/{cc}/rss/topsongs/limit=100/json"
            else:
                url = f"https://itunes.apple.com/{cc}/rss/topsongs/limit=100/genre={gid}/json"
            yield url, path
        # Apple Music most-played (streaming) cross-check
        yield (f"https://rss.applemarketingtools.com/api/v2/{cc}/music/most-played/100/songs.json",
               os.path.join(RAW, f"applemusic_all_{cc}.json"))


def main():
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(RAW, exist_ok=True)
    todo = [(u, p) for u, p in jobs() if not os.path.exists(p)]
    print(f"{len(todo)} to fetch", flush=True)

    def work(job):
        url, path = job
        status = fetch(url, path)
        time.sleep(0.3)
        print(f"{os.path.basename(path)}: {status}", flush=True)
        return status

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(work, todo))
    from collections import Counter
    print("DONE", Counter(results))


if __name__ == "__main__":
    main()
