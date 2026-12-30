"""Extract line-change events, goal context, and a sampled second-by-second
panel from cached shift charts + play-by-play (2023-24, 2024-25).

Definitions
-----------
Change event: a cluster of skater shift starts for one team in one period,
chained with gaps <= 3s (span capped at 10s), excluding period-opening
lineups (start = 0:00). Goalies excluded.
On-the-fly: no faceoff within [start-3, start+1] game-clock seconds.
  (Stoppage changes start at the ensuing faceoff.)
Strength / puck zone: from the last play at or before the change start.
  situationCode digits are [away goalie, away skaters, home skaters,
  home goalie], so 5v5 = 1551.
Panel: every 5 game-clock seconds of regulation, with each team's seconds
since its last on-the-fly change, mean on-ice shift age, score diff, and
whether a goal follows within 20s. Regulation only; OT is 3v3 and changes
mean something different there.
"""
import gzip
import json
import os
from collections import Counter

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
DATA = os.path.join(HERE, "..", "data")
REG_SECONDS = 3600


def mmss(s):
    m, sec = s.split(":")
    return int(m) * 60 + int(sec)


def load(kind, gid):
    path = os.path.join(RAW, f"{kind}_{gid}.json.gz")
    if not os.path.exists(path):
        return None
    with gzip.open(path, "rt") as f:
        return json.load(f)


def process_game(gid):
    pbp = load("pbp", gid)
    shifts = load("shifts", gid)
    if pbp is None or shifts is None:
        return None
    home_id, away_id = pbp["homeTeam"]["id"], pbp["awayTeam"]["id"]
    abbrev = {home_id: pbp["homeTeam"]["abbrev"],
              away_id: pbp["awayTeam"]["abbrev"]}
    season = pbp["season"]
    pos = {r["playerId"]: r["positionCode"] for r in pbp["rosterSpots"]}

    plays = []
    for p in pbp["plays"]:
        per = p["periodDescriptor"]["number"]
        if per > 3:
            continue
        t = (per - 1) * 1200 + mmss(p["timeInPeriod"])
        d = p.get("details") or {}
        plays.append({
            "t": t, "period": per, "type": p["typeDescKey"],
            "sit": p.get("situationCode"),
            "x": d.get("xCoord"), "team": d.get("eventOwnerTeamId"),
            "def_side": p.get("homeTeamDefendingSide"),
            "scoring": d.get("scoringPlayerId"),
        })
    plays.sort(key=lambda r: r["t"])
    play_t = np.array([p["t"] for p in plays])

    goals = [p for p in plays if p["type"] == "goal"]
    faceoff_t = np.array([p["t"] for p in plays if p["type"] == "faceoff"])
    attempts = [p for p in plays
                if p["type"] in ("shot-on-goal", "missed-shot", "goal")]

    # skater shifts per team
    team_shifts = {home_id: [], away_id: []}
    unknown_pos = 0
    for s in shifts["data"]:
        if s["period"] > 3 or s["teamId"] not in team_shifts:
            continue
        if pos.get(s["playerId"]) is None:
            unknown_pos += 1
        if pos.get(s["playerId"]) == "G":
            continue
        start = (s["period"] - 1) * 1200 + mmss(s["startTime"])
        end = (s["period"] - 1) * 1200 + mmss(s["endTime"])
        if end > start:
            team_shifts[s["teamId"]].append((start, end, s["playerId"]))

    def score_diff(team_id, t):
        gf = sum(1 for g in goals if g["t"] < t and g["team"] == team_id)
        ga = sum(1 for g in goals if g["t"] < t and g["team"] != team_id)
        return gf - ga

    def last_play(t):
        i = np.searchsorted(play_t, t, side="right") - 1
        return plays[i] if i >= 0 else None

    def puck_zone(team_id, t):
        """Zone of last located play within 15s, from changing team's view."""
        i = np.searchsorted(play_t, t, side="right") - 1
        while i >= 0 and plays[i]["t"] >= t - 15:
            p = plays[i]
            if p["x"] is not None and p["def_side"]:
                # home defends left => home D zone is x < -25
                home_zone = ("D" if p["x"] < -25 else
                             "O" if p["x"] > 25 else "N")
                if p["def_side"] == "right":
                    home_zone = {"D": "O", "O": "D", "N": "N"}[home_zone]
                if team_id == home_id:
                    return home_zone
                return {"D": "O", "O": "D", "N": "N"}[home_zone]
            i -= 1
        return None

    # ---- change events -------------------------------------------------
    changes = []
    change_starts = {}  # team_id -> sorted np.array of on-the-fly starts
    for team_id in (home_id, away_id):
        starts = sorted({st for st, en, pid in team_shifts[team_id]
                          if st % 1200 != 0})
        start_players = {}
        for st, en, pid in team_shifts[team_id]:
            if st % 1200 != 0:
                start_players.setdefault(st, []).append(pid)
        clusters = []
        for st in starts:
            if (clusters and st - clusters[-1][-1] <= 3
                    and st - clusters[-1][0] <= 10):
                clusters[-1].append(st)
            else:
                clusters.append([st])
        opp_id = away_id if team_id == home_id else home_id
        otf_starts = []
        for cl in clusters:
            t0 = cl[0]
            n_in = sum(len(start_players[s]) for s in cl)
            n_out = sum(1 for st, en, pid in team_shifts[team_id]
                        if t0 - 2 <= en <= t0 + 10)
            near_fo = (len(faceoff_t) and
                       np.any((faceoff_t >= t0 - 3) & (faceoff_t <= t0 + 1)))
            lp = last_play(t0)
            rec = {
                "game_id": gid, "season": season, "team": abbrev[team_id],
                "opp": abbrev[opp_id], "is_home": team_id == home_id,
                "t": t0, "period": t0 // 1200 + 1, "n_in": n_in,
                "n_out": n_out, "span": cl[-1] - cl[0],
                "on_the_fly": not near_fo,
                "sit": lp["sit"] if lp else None,
                "puck_zone": puck_zone(team_id, t0),
                "score_diff": score_diff(team_id, t0),
            }
            for label, lo, hi in [("0_10", 0, 10), ("10_20", 10, 20),
                                  ("20_30", 20, 30), ("30_45", 30, 45),
                                  ("45_60", 45, 60), ("60_120", 60, 120)]:
                rec[f"gf_{label}"] = sum(
                    1 for g in goals
                    if t0 + lo < g["t"] <= t0 + hi and g["team"] == team_id)
                rec[f"ga_{label}"] = sum(
                    1 for g in goals
                    if t0 + lo < g["t"] <= t0 + hi and g["team"] != team_id)
            rec["att_f_0_20"] = sum(
                1 for a in attempts
                if t0 < a["t"] <= t0 + 20 and a["team"] == team_id)
            rec["att_a_0_20"] = sum(
                1 for a in attempts
                if t0 < a["t"] <= t0 + 20 and a["team"] != team_id)
            changes.append(rec)
            if rec["on_the_fly"]:
                otf_starts.append(t0)
        change_starts[team_id] = np.array(sorted(otf_starts))

    # opponent change recency for each change
    for rec in changes:
        team_id = home_id if rec["is_home"] else away_id
        opp_id = away_id if team_id == home_id else home_id
        for key, tid in [("since_own_change", team_id),
                         ("since_opp_change", opp_id)]:
            arr = change_starts[tid]
            i = np.searchsorted(arr, rec["t"], side="left") - 1
            rec[key] = rec["t"] - arr[i] if i >= 0 else np.nan

    # ---- second-by-second panel (sampled every 5s) ---------------------
    sit_arr = np.empty(REG_SECONDS, dtype=object)
    idx = np.searchsorted(play_t, np.arange(REG_SECONDS), side="right") - 1
    sits = [p["sit"] for p in plays]
    for s in range(REG_SECONDS):
        sit_arr[s] = sits[idx[s]] if idx[s] >= 0 else None

    def shift_age(team_id):
        dn = np.zeros(REG_SECONDS + 1)
        ds = np.zeros(REG_SECONDS + 1)
        for st, en, pid in team_shifts[team_id]:
            en = min(en, REG_SECONDS)
            dn[st] += 1; dn[en] -= 1
            ds[st] += st; ds[en] -= st
        n = np.cumsum(dn)[:REG_SECONDS]
        ssum = np.cumsum(ds)[:REG_SECONDS]
        with np.errstate(invalid="ignore", divide="ignore"):
            age = np.where(n > 0, (np.arange(REG_SECONDS) * n - ssum)
                           / np.maximum(n, 1), np.nan)
        return age, n

    age_home, n_home = shift_age(home_id)
    age_away, n_away = shift_age(away_id)

    def since_change(team_id):
        arr = change_starts[team_id]
        secs = np.arange(REG_SECONDS)
        i = np.searchsorted(arr, secs, side="right") - 1
        return np.where(i >= 0, secs - arr[np.maximum(i, 0)], np.nan)

    sc_home, sc_away = since_change(home_id), since_change(away_id)

    # puck zone (home view) from last located play, and its age in seconds
    zone_home = np.empty(REG_SECONDS, dtype=object)
    zone_age = np.full(REG_SECONDS, np.nan)
    last_zone, last_zone_t = None, None
    play_i = 0
    for s in range(REG_SECONDS):
        while play_i < len(plays) and plays[play_i]["t"] <= s:
            p = plays[play_i]
            if p["x"] is not None and p["def_side"]:
                z = "D" if p["x"] < -25 else "O" if p["x"] > 25 else "N"
                if p["def_side"] == "right":
                    z = {"D": "O", "O": "D", "N": "N"}[z]
                last_zone, last_zone_t = z, p["t"]
            play_i += 1
        zone_home[s] = last_zone
        if last_zone_t is not None:
            zone_age[s] = s - last_zone_t

    # unblocked attempts in prior 30s (siege proxy), home view
    att_home_t = np.array([a["t"] for a in attempts if a["team"] == home_id])
    att_away_t = np.array([a["t"] for a in attempts if a["team"] == away_id])

    def prior_count(arr, s, window=30):
        return int(np.searchsorted(arr, s, side="left")
                   - np.searchsorted(arr, s - window, side="left"))
    goal_home_t = np.array([g["t"] for g in goals if g["team"] == home_id])
    goal_away_t = np.array([g["t"] for g in goals if g["team"] == away_id])
    home_score = np.zeros(REG_SECONDS, dtype=int)
    away_score = np.zeros(REG_SECONDS, dtype=int)
    for g in goals:
        if g["team"] == home_id:
            home_score[g["t"]:] += 1
        else:
            away_score[g["t"]:] += 1

    panel = []
    for s in range(0, REG_SECONDS - 20, 5):
        if sit_arr[s] != "1551":
            continue
        panel.append({
            "game_id": gid, "season": season, "t": s,
            "period": s // 1200 + 1,
            "home": abbrev[home_id], "away": abbrev[away_id],
            "score_diff_home": int(home_score[s] - away_score[s]),
            "since_home_change": sc_home[s],
            "since_away_change": sc_away[s],
            "age_home": age_home[s], "age_away": age_away[s],
            "zone_home": zone_home[s], "zone_age": zone_age[s],
            "att_home_prior30": prior_count(att_home_t, s),
            "att_away_prior30": prior_count(att_away_t, s),
            "goal_home_20": bool(np.any((goal_home_t > s)
                                        & (goal_home_t <= s + 20))),
            "goal_away_20": bool(np.any((goal_away_t > s)
                                        & (goal_away_t <= s + 20))),
        })

    # ---- goal context ---------------------------------------------------
    goal_rows = []
    for g in goals:
        t = g["t"]
        # shifts of players on ice for the goal end exactly at t in the
        # shift chart, so read ages/recency one second before the goal
        tb = max(t - 1, 0)
        scorer_home = g["team"] == home_id
        goal_rows.append({
            "game_id": gid, "season": season, "t": t,
            "period": t // 1200 + 1, "sit": g["sit"],
            "scoring_team": abbrev[g["team"]],
            "since_scorer_change": (sc_home[tb] if scorer_home
                                    else sc_away[tb]),
            "since_conceder_change": (sc_away[tb] if scorer_home
                                      else sc_home[tb]),
            "age_scorer": age_home[tb] if scorer_home else age_away[tb],
            "age_conceder": age_away[tb] if scorer_home else age_home[tb],
        })

    return changes, panel, goal_rows, unknown_pos


def main():
    all_changes, all_panel, all_goals = [], [], []
    diag = Counter()
    gids = [season * 1000000 + 20000 + n
            for season in (2023, 2024) for n in range(1, 1313)]
    for i, gid in enumerate(gids):
        out = process_game(gid)
        if out is None:
            diag["missing_game"] += 1
            continue
        changes, panel, goal_rows, unknown_pos = out
        all_changes += changes
        all_panel += panel
        all_goals += goal_rows
        diag["games"] += 1
        diag["unknown_pos_shifts"] += unknown_pos
        if i % 500 == 0:
            print(i, diag, flush=True)

    ch = pd.DataFrame(all_changes)
    pa = pd.DataFrame(all_panel)
    go = pd.DataFrame(all_goals)
    ch.to_csv(os.path.join(DATA, "changes.csv.gz"), index=False)
    pa.to_csv(os.path.join(DATA, "panel_sample.csv.gz"), index=False)
    go.to_csv(os.path.join(DATA, "goals.csv"), index=False)
    print(diag)
    print("changes", len(ch), "on-the-fly", int(ch.on_the_fly.sum()),
          "5v5 otf", int(((ch.sit == "1551") & ch.on_the_fly).sum()))
    print("panel rows", len(pa), "goals", len(go))
    print(ch.groupby(["on_the_fly", "sit"]).size().head(12))
    print("n_in dist (otf 5v5):")
    print(ch[(ch.sit == "1551") & ch.on_the_fly].n_in.value_counts()
          .sort_index())
    print("puck_zone coverage (otf 5v5):",
          ch[(ch.sit == "1551") & ch.on_the_fly].puck_zone
          .value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    main()
