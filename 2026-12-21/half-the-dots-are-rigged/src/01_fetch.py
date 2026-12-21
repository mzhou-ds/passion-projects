"""Fetch NHL play-by-play (2023-24, 2024-25 regular seasons), team rosters
(for shootsCatches handedness), and player landing pages for anyone who took
a faceoff but is missing from the season rosters (call-ups, trades).

Sources (NHL public API, api-web.nhle.com):
  /v1/gamecenter/{id}/play-by-play
  /v1/roster/{team}/{season}
  /v1/player/{id}/landing

Raw play-by-play is cached gzipped under data/raw/ (gitignored); re-runs
only fetch what is missing. Fresh requests.get per call: keep-alive sessions
hang through the egress proxy under sustained polling.
"""
import gzip
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
DATA = os.path.join(HERE, "..", "data")
os.makedirs(RAW, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (passion-projects research)"}
SEASONS = [2023, 2024]  # season start years
GAMES_PER_SEASON = 1312  # 32 teams x 82 games / 2
TEAMS = ("ANA BOS BUF CGY CAR CHI COL CBJ DAL DET EDM FLA LAK MIN MTL NSH "
         "NJD NYI NYR OTT PHI PIT SJS SEA STL TBL TOR UTA VAN VGK WSH WPG ARI").split()


def fetch_game(game_id):
    path = os.path.join(RAW, f"{game_id}.json.gz")
    if os.path.exists(path):
        return game_id, "cached"
    url = f"https://api-web.nhle.com/v1/gamecenter/{game_id}/play-by-play"
    for attempt in range(5):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 404:
                return game_id, "404"
            r.raise_for_status()
            data = r.json()
            if data.get("gameType") != 2 or "plays" not in data:
                return game_id, f"unexpected gameType={data.get('gameType')}"
            with gzip.open(path, "wt") as f:
                json.dump(data, f)
            return game_id, "ok"
        except Exception:
            time.sleep(2 ** attempt)
    return game_id, "failed"


def fetch_rosters():
    """shootsCatches + position for every rostered player, both seasons."""
    out = {}
    for season in [20232024, 20242025]:
        for team in TEAMS:
            try:
                r = requests.get(
                    f"https://api-web.nhle.com/v1/roster/{team}/{season}",
                    headers=HEADERS, timeout=20)
                if r.status_code == 404:  # UTA in 23-24, ARI in 24-25
                    continue
                r.raise_for_status()
                j = r.json()
            except Exception as e:
                print("roster fail", team, season, e)
                continue
            for grp in ("forwards", "defensemen", "goalies"):
                for p in j.get(grp, []):
                    out.setdefault(str(p["id"]), {
                        "name": p["firstName"]["default"] + " " + p["lastName"]["default"],
                        "pos": p["positionCode"],
                        "shoots": p.get("shootsCatches"),
                    })
            time.sleep(0.05)
    return out


def faceoff_takers():
    """Every playerId who won or lost a faceoff in the cached play-by-play."""
    ids = set()
    for fn in os.listdir(RAW):
        if not fn.endswith(".json.gz"):
            continue
        with gzip.open(os.path.join(RAW, fn)) as f:
            g = json.load(f)
        for p in g["plays"]:
            if p["typeDescKey"] == "faceoff":
                d = p.get("details") or {}
                ids.add(d.get("winningPlayerId"))
                ids.add(d.get("losingPlayerId"))
    ids.discard(None)
    return ids


def fetch_landing(pid):
    for attempt in range(4):
        try:
            r = requests.get(f"https://api-web.nhle.com/v1/player/{pid}/landing",
                             headers=HEADERS, timeout=20)
            if r.status_code == 200:
                j = r.json()
                return pid, {
                    "name": j.get("firstName", {}).get("default", "") + " " +
                            j.get("lastName", {}).get("default", ""),
                    "pos": j.get("position"),
                    "shoots": j.get("shootsCatches"),
                }
        except Exception:
            time.sleep(2 ** attempt)
    return pid, None


if __name__ == "__main__":
    game_ids = [s * 1000000 + 20000 + i
                for s in SEASONS for i in range(1, GAMES_PER_SEASON + 1)]
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(fetch_game, game_ids))
    from collections import Counter
    print("games:", Counter(s for _, s in results))

    players = fetch_rosters()
    print("roster players:", len(players))

    missing = sorted(faceoff_takers() - {int(k) for k in players})
    print("faceoff takers missing from rosters:", len(missing))
    with ThreadPoolExecutor(max_workers=8) as ex:
        for pid, info in ex.map(fetch_landing, missing):
            if info:
                players[str(pid)] = info
    print("players with handedness:", len(players))

    with open(os.path.join(DATA, "players.json"), "w") as f:
        json.dump(players, f, indent=1, sort_keys=True)
