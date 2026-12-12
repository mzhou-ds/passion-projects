"""Extract slim event, shot, faceoff-window, icing, and team-game tables
from the raw NHL play-by-play cache (data/raw/*.json.gz).

Outputs (data/):
  events.csv.gz          every play, slim columns
  shots.csv.gz           unblocked shot attempts (SOG + missed + goal), reg. season regulation + OT
  faceoff_windows.csv.gz every faceoff with context + next-60s outcomes
  icings.csv.gz          every icing stoppage with game context
  team_game.csv          per team-game: result, points, score-state exposure, icings by state

Coordinate system: x in [-100, 100], nets at x = -89 and +89, blue lines at
x = -25 and +25, end-zone faceoff dots at x = +/-69. homeTeamDefendingSide
"left" means the home net is at x = -89 (verified against home shot locations).
situationCode digits are [awayGoalie, awaySkaters, homeSkaters, homeGoalie].
"""
import glob
import gzip
import json
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(BASE, "data", "raw")
OUT = os.path.join(BASE, "data")

ATTEMPT_TYPES = {"shot-on-goal", "missed-shot", "blocked-shot", "goal"}
UNBLOCKED_TYPES = {"shot-on-goal", "missed-shot", "goal"}


def mmss(s):
    m, sec = s.split(":")
    return int(m) * 60 + int(sec)


def process_game(d):
    gid = d["id"]
    season = d["season"]
    home_id, away_id = d["homeTeam"]["id"], d["awayTeam"]["id"]
    home_ab, away_ab = d["homeTeam"]["abbrev"], d["awayTeam"]["abbrev"]
    plays = sorted(d["plays"], key=lambda p: p["sortOrder"])

    events = []
    score_home = score_away = 0
    for p in plays:
        det = p.get("details") or {}
        period = p["periodDescriptor"]["number"]
        t = mmss(p["timeInPeriod"])
        sit = p.get("situationCode") or "1551"
        ev = {
            "game_id": gid, "season": season, "period": period,
            "t_period": t, "clock": (period - 1) * 1200 + t if period <= 3 else 3600 + t,
            "type": p["typeDescKey"],
            "team_id": det.get("eventOwnerTeamId"),
            "x": det.get("xCoord"), "y": det.get("yCoord"),
            "zone": det.get("zoneCode"),
            "reason": det.get("reason"),
            "shot_type": det.get("shotType"),
            "away_g": int(sit[0]), "away_skaters": int(sit[1]),
            "home_skaters": int(sit[2]), "home_g": int(sit[3]),
            "home_def_side": p.get("homeTeamDefendingSide"),
            "score_home": score_home, "score_away": score_away,
            "home_id": home_id, "away_id": away_id,
            "home_ab": home_ab, "away_ab": away_ab,
        }
        events.append(ev)
        if p["typeDescKey"] == "goal" and period <= 4:
            score_home, score_away = det.get("homeScore", score_home), det.get("awayScore", score_away)

    ev = pd.DataFrame(events)
    return ev, d


def home_net_sign(side):
    """+1 if home net at x=+89 (defending 'right'), -1 if at x=-89 ('left')."""
    return 1 if side == "right" else -1


def build_windows(ev):
    """One row per faceoff: context + outcomes over the next 60s of clock."""
    ev = ev.reset_index(drop=True)
    ctx = None
    ctx_by_idx = {}
    for i, t in enumerate(ev["type"]):
        if t == "faceoff":
            ctx_by_idx[i] = ctx
        if t == "stoppage":
            ctx = ev["reason"].iat[i]
        elif t in ("goal", "penalty", "period-start"):
            ctx = t
    clock = ev["clock"].to_numpy(float)
    period = ev["period"].to_numpy()
    typ = ev["type"].to_numpy()
    team = ev["team_id"].to_numpy(dtype=object)
    xs = ev["x"].to_numpy(dtype=float)
    reasons = ev["reason"].to_numpy(dtype=object)
    rows = []
    for i in np.where(typ == "faceoff")[0]:
        r = ev.iloc[i]
        if r["period"] > 3 or pd.isna(r["x"]):
            continue
        x = r["x"]
        zone = "end" if abs(x) >= 50 else ("center" if x == 0 else "neutral")
        hns = home_net_sign(r["home_def_side"])
        def_is_home = (np.sign(x) == hns) if zone == "end" else None
        t0, per = r["clock"], r["period"]
        j = i + 1
        att_home = att_away = goals_home = goals_away = 0
        exit_sec = next_stop_sec = np.nan
        next_stop_reason = None
        repeat_icing = 0
        net_sign = np.sign(x) if zone == "end" else 0
        while j < len(ev) and period[j] == per and clock[j] <= t0 + 60:
            if clock[j] > t0:
                tj = typ[j]
                if tj in ATTEMPT_TYPES:
                    if team[j] == r["home_id"]:
                        att_home += 1
                    elif team[j] == r["away_id"]:
                        att_away += 1
                    if tj == "goal":
                        if team[j] == r["home_id"]:
                            goals_home += 1
                        elif team[j] == r["away_id"]:
                            goals_away += 1
                if zone == "end" and np.isnan(exit_sec) and not np.isnan(xs[j]):
                    if np.sign(xs[j]) != net_sign or abs(xs[j]) <= 25:
                        exit_sec = clock[j] - t0
                if tj == "stoppage":
                    if np.isnan(next_stop_sec):
                        next_stop_sec = clock[j] - t0
                        next_stop_reason = reasons[j]
                    if reasons[j] == "icing":
                        repeat_icing = 1
            j += 1
        row = {
            "game_id": r["game_id"], "season": r["season"], "period": per,
            "clock": t0, "t_period": r["t_period"], "x": x, "y": r["y"],
            "zone": zone, "context": ctx_by_idx.get(i),
            "home_id": r["home_id"], "away_id": r["away_id"],
            "home_ab": r["home_ab"], "away_ab": r["away_ab"],
            "def_is_home": def_is_home,
            "faceoff_winner_id": r["team_id"],
            "score_home": r["score_home"], "score_away": r["score_away"],
            "away_g": r["away_g"], "away_skaters": r["away_skaters"],
            "home_skaters": r["home_skaters"], "home_g": r["home_g"],
            "att_home": att_home, "att_away": att_away,
            "goals_home": goals_home, "goals_away": goals_away,
        }
        if zone == "end":
            def_id = r["home_id"] if def_is_home else r["away_id"]
            att_id = r["away_id"] if def_is_home else r["home_id"]
            row["def_id"], row["att_id"] = def_id, att_id
            row["def_ab"] = r["home_ab"] if def_is_home else r["away_ab"]
            row["att_ab"] = r["away_ab"] if def_is_home else r["home_ab"]
            row["def_won_faceoff"] = int(r["team_id"] == def_id)
            row["score_diff_def"] = (r["score_home"] - r["score_away"]) if def_is_home else (r["score_away"] - r["score_home"])
            row["skaters_def"] = r["home_skaters"] if def_is_home else r["away_skaters"]
            row["skaters_att"] = r["away_skaters"] if def_is_home else r["home_skaters"]
            row["goalie_def_in"] = r["home_g"] if def_is_home else r["away_g"]
            row["goalie_att_in"] = r["away_g"] if def_is_home else r["home_g"]
            row["att_for"] = att_away if def_is_home else att_home
            row["att_against"] = att_home if def_is_home else att_away
            row["goals_for"] = goals_away if def_is_home else goals_home
            row["goals_against"] = goals_home if def_is_home else goals_away
            row["exit_sec"] = exit_sec
            row["next_stop_sec"] = next_stop_sec
            row["next_stop_reason"] = next_stop_reason
            row["repeat_icing"] = repeat_icing
        rows.append(row)
    return pd.DataFrame(rows)


def build_icings(ev, windows):
    """Icing stoppages joined to the faceoff that follows them."""
    rows = []
    ev = ev.reset_index(drop=True)
    faceoffs = ev[ev["type"] == "faceoff"]
    for i, r in ev[(ev["type"] == "stoppage") & (ev["reason"] == "icing")].iterrows():
        nxt = faceoffs[faceoffs.index > i]
        if not len(nxt):
            continue
        f = nxt.iloc[0]
        rows.append({
            "game_id": r["game_id"], "season": r["season"], "period": r["period"],
            "clock": r["clock"], "t_period": r["t_period"],
            "home_id": r["home_id"], "away_id": r["away_id"],
            "home_ab": r["home_ab"], "away_ab": r["away_ab"],
            "score_home": r["score_home"], "score_away": r["score_away"],
            "away_g": r["away_g"], "away_skaters": r["away_skaters"],
            "home_skaters": r["home_skaters"], "home_g": r["home_g"],
            "faceoff_x": f["x"], "faceoff_clock": f["clock"],
        })
    ic = pd.DataFrame(rows)
    # icing team = defending team at the ensuing end-zone faceoff
    w = windows[windows["zone"] == "end"][["game_id", "clock", "def_id", "def_ab", "def_is_home",
                                          "score_diff_def", "context"]]
    ic = ic.merge(w, left_on=["game_id", "faceoff_clock"], right_on=["game_id", "clock"],
                  suffixes=("", "_f"), how="left")
    return ic


def build_team_game(ev, d, icings):
    """Score-state exposure (regulation) + icings by state + result/points."""
    home_id, away_id = d["homeTeam"]["id"], d["awayTeam"]["id"]
    final_home, final_away = d["homeTeam"]["score"], d["awayTeam"]["score"]
    last_type = (d.get("gameOutcome") or {}).get("lastPeriodType", "REG")
    # segments between goals (regulation only)
    goals = ev[(ev["type"] == "goal") & (ev["period"] <= 3)].sort_values("clock")
    bounds = [0] + list(goals["clock"]) + [3600]
    states = [(0, 0)]
    for _, g in goals.iterrows():
        states.append((g["score_home"] + (1 if g["team_id"] == home_id else 0),
                       g["score_away"] + (1 if g["team_id"] == away_id else 0)))
    rows = []
    for team_id, ab, is_home in [(home_id, d["homeTeam"]["abbrev"], True),
                                 (away_id, d["awayTeam"]["abbrev"], False)]:
        mins = {"lead": 0.0, "tied": 0.0, "trail": 0.0, "lead1_last5": 0.0, "lead_last5": 0.0}
        for (a, b), (sh, sa) in zip(zip(bounds[:-1], bounds[1:]), states):
            diff = (sh - sa) if is_home else (sa - sh)
            dur = (b - a) / 60.0
            mins["lead" if diff > 0 else "tied" if diff == 0 else "trail"] += dur
            # overlap with last 5 minutes of regulation (clock >= 3300)
            late = max(0.0, (b - max(a, 3300)) / 60.0)
            if diff == 1:
                mins["lead1_last5"] += late
            if diff > 0:
                mins["lead_last5"] += late
        won = (final_home > final_away) if is_home else (final_away > final_home)
        points = 2 if won else (1 if last_type in ("OT", "SO") else 0)
        ic = icings[icings["def_id"] == team_id] if len(icings) else icings
        rows.append({
            "game_id": d["id"], "season": d["season"], "team_id": team_id, "team_ab": ab,
            "is_home": is_home, "gf": final_home if is_home else final_away,
            "ga": final_away if is_home else final_home, "points": points,
            "last_period_type": last_type,
            **{f"min_{k}": v for k, v in mins.items()},
            "icings": len(ic),
            "icings_lead": int((ic["score_diff_def"] > 0).sum()) if len(ic) else 0,
            "icings_tied": int((ic["score_diff_def"] == 0).sum()) if len(ic) else 0,
            "icings_trail": int((ic["score_diff_def"] < 0).sum()) if len(ic) else 0,
            "icings_lead1_last5": int(((ic["score_diff_def"] == 1) & (ic["clock"] >= 3300)).sum()) if len(ic) else 0,
        })
    return pd.DataFrame(rows)


def main():
    files = sorted(glob.glob(os.path.join(RAW, "*.json.gz")))
    print(f"{len(files)} games cached")
    all_ev, all_win, all_ic, all_tg = [], [], [], []
    for n, f in enumerate(files, 1):
        d = json.load(gzip.open(f, "rt"))
        ev, d = process_game(d)
        win = build_windows(ev)
        ic = build_icings(ev, win)
        tg = build_team_game(ev, d, ic)
        all_ev.append(ev)
        all_win.append(win)
        all_ic.append(ic)
        all_tg.append(tg)
        if n % 500 == 0:
            print(n, flush=True)
    ev = pd.concat(all_ev, ignore_index=True)
    win = pd.concat(all_win, ignore_index=True)
    ic = pd.concat(all_ic, ignore_index=True)
    tg = pd.concat(all_tg, ignore_index=True)

    # shots table with xG features
    sh = ev[ev["type"].isin(UNBLOCKED_TYPES) & (ev["period"] <= 3) & ev["x"].notna()].copy()
    hns = sh["home_def_side"].map(home_net_sign)
    shooter_is_home = sh["team_id"] == sh["home_id"]
    # attacked net: home attacks the end opposite its own net
    net_x = np.where(shooter_is_home, -89 * hns, 89 * hns)
    sh["net_x"] = net_x
    sh["dist"] = np.hypot(net_x - sh["x"], sh["y"])
    sh["angle"] = np.degrees(np.arctan2(sh["y"].abs(), (net_x - sh["x"]).abs()))
    sh["is_goal"] = (sh["type"] == "goal").astype(int)
    sh["shooter_is_home"] = shooter_is_home.to_numpy()
    # rebound / rush flags from previous event in same game+period
    ev_sorted = ev.sort_values(["game_id", "clock"]).reset_index(drop=True)
    prev = ev_sorted.shift(1)
    same = (prev["game_id"] == ev_sorted["game_id"]) & (prev["period"] == ev_sorted["period"])
    ev_sorted["prev_type"] = np.where(same, prev["type"], None)
    ev_sorted["prev_team"] = np.where(same, prev["team_id"], np.nan)
    ev_sorted["prev_clock"] = np.where(same, prev["clock"], np.nan)
    ev_sorted["prev_x"] = np.where(same, prev["x"], np.nan)
    ev_sorted["uid"] = ev_sorted.index
    sh = sh.merge(ev_sorted[["game_id", "period", "clock", "type", "team_id", "x", "y", "uid",
                             "prev_type", "prev_team", "prev_clock", "prev_x"]]
                  .drop_duplicates(subset=["game_id", "period", "clock", "type", "team_id", "x", "y"]),
                  on=["game_id", "period", "clock", "type", "team_id", "x", "y"], how="left")
    sh["rebound"] = ((sh["clock"] - sh["prev_clock"] <= 3) &
                     (sh["prev_team"] == sh["team_id"]) &
                     sh["prev_type"].isin(UNBLOCKED_TYPES)).astype(int)
    # rush: previous located event was in the neutral/defensive half <= 4s ago
    sh["rush"] = ((sh["clock"] - sh["prev_clock"] <= 4) &
                  (np.sign(sh["prev_x"].fillna(0)) != np.sign(sh["net_x"]))).astype(int)
    sh["skaters_for"] = np.where(sh["shooter_is_home"], sh["home_skaters"], sh["away_skaters"])
    sh["skaters_against"] = np.where(sh["shooter_is_home"], sh["away_skaters"], sh["home_skaters"])
    sh["goalie_in"] = np.where(sh["shooter_is_home"], sh["away_g"], sh["home_g"])

    ev.to_csv(os.path.join(OUT, "events.csv.gz"), index=False)
    sh.to_csv(os.path.join(OUT, "shots.csv.gz"), index=False)
    win.to_csv(os.path.join(OUT, "faceoff_windows.csv.gz"), index=False)
    ic.to_csv(os.path.join(OUT, "icings.csv.gz"), index=False)
    tg.to_csv(os.path.join(OUT, "team_game.csv"), index=False)
    print(f"events {len(ev):,}  shots {len(sh):,}  faceoff windows {len(win):,}  "
          f"icings {len(ic):,}  team-games {len(tg):,}")
    print("icing -> faceoff context check:")
    print(ic["context"].value_counts(dropna=False).head())
    print("end-zone faceoff contexts:")
    print(win[win["zone"] == "end"]["context"].value_counts(dropna=False))


if __name__ == "__main__":
    main()
