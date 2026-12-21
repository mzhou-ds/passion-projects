"""Extract faceoffs and shots from cached play-by-play, fit a simple xG
model, and price the 30 seconds after every draw.

Geometry conventions (the whole build hangs on these, so they are explicit):
- Rink coordinates: x in [-100, 100] along the ice, y in [-42.5, 42.5].
  End-zone dots sit at (|x|, |y|) = (69, 22), neutral dots at (20, 22),
  center ice at (0, 0).
- homeTeamDefendingSide says which net the home team defends this period.
  A team's attacking direction sign is +1 if it attacks the +x net.
- At any dot both centers face their own attacking direction (the defending
  center faces up-ice, the attacking center faces the net). So the dot's
  side from a center's point of view is rel = sign(y) * attack_sign:
  rel = +1 means the dot is on his left as he faces up-ice.
- Empirically (03_analysis.py), a left-shot center's strong side is rel=+1
  and a right-shot center's strong side is rel=-1. Center-ice draws (y=0)
  have no side and serve as the placebo.

situationCode digits: [awayGoalie, awaySkaters, homeSkaters, homeGoalie].
"""
import gzip
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
DATA = os.path.join(HERE, "..", "data")

players = json.load(open(os.path.join(DATA, "players.json")))


def hand(pid):
    return (players.get(str(pid)) or {}).get("shoots")


def pname(pid):
    return (players.get(str(pid)) or {}).get("name")


def ppos(pid):
    return (players.get(str(pid)) or {}).get("pos")


def parse_t(s):
    m, sec = map(int, s.split(":"))
    return m * 60 + sec


faceoffs, shots = [], []
for fn in sorted(os.listdir(RAW)):
    if not fn.endswith(".json.gz"):
        continue
    with gzip.open(os.path.join(RAW, fn)) as f:
        g = json.load(f)
    home, away = g["homeTeam"], g["awayTeam"]
    sh = sa = 0
    prev_reason, prev_type = None, None
    plays = sorted(g["plays"], key=lambda p: p["sortOrder"])
    for i, p in enumerate(plays):
        d = p.get("details") or {}
        period = p["periodDescriptor"]["number"]
        t = parse_t(p["timeInPeriod"])
        clock = (period - 1) * 1200 + t if period <= 3 else 3600 + t
        sit = p.get("situationCode") or "1551"
        away_g, away_sk, home_sk, home_g = (int(c) for c in sit)
        home_attack = 1 if p.get("homeTeamDefendingSide") == "left" else -1

        if p["typeDescKey"] in ("shot-on-goal", "missed-shot", "goal"):
            team = d.get("eventOwnerTeamId")
            is_home = team == home["id"]
            atk = home_attack if is_home else -home_attack
            x, y = d.get("xCoord"), d.get("yCoord")
            if x is None:
                continue
            net_x = 89 * atk
            dist = float(np.hypot(net_x - x, y))
            angle = float(np.degrees(np.arctan2(abs(y), abs(net_x - x))))
            # rebound: previous play a shot by same team within 3s
            # rush: previous play in the other half within 4s
            rebound = rush = 0
            if i > 0:
                q = plays[i - 1]
                qd = q.get("details") or {}
                qt = parse_t(q["timeInPeriod"])
                if q["periodDescriptor"]["number"] == period and t - qt <= 3 \
                        and q["typeDescKey"] in ("shot-on-goal", "missed-shot", "blocked-shot") \
                        and qd.get("eventOwnerTeamId") == team:
                    rebound = 1
                if q["periodDescriptor"]["number"] == period and t - qt <= 4 \
                        and qd.get("xCoord") is not None \
                        and np.sign(qd["xCoord"]) != np.sign(x) and abs(x) > 25:
                    rush = 1
            shots.append(dict(
                game=g["id"], season=g["season"], period=period, clock=clock,
                team_id=team, is_home=is_home, x=x, y=y, dist=dist, angle=angle,
                shot_type=d.get("shotType"), is_goal=int(p["typeDescKey"] == "goal"),
                rebound=rebound, rush=rush,
                skaters_for=home_sk if is_home else away_sk,
                skaters_against=away_sk if is_home else home_sk,
                goalie_in=away_g if is_home else home_g))

        if p["typeDescKey"] == "faceoff":
            win_team = d.get("eventOwnerTeamId")
            win_is_home = win_team == home["id"]
            x, y = d.get("xCoord"), d.get("yCoord")
            # team defending the end where the dot sits (for icing context)
            def_team = None
            if x is not None and abs(x) > 25:
                # home defends -x net when home_attack=+1
                home_end = np.sign(x) == -home_attack
                def_team = home["id"] if home_end else away["id"]
            faceoffs.append(dict(
                game=g["id"], season=g["season"], date=g["gameDate"],
                period=period, t=t, clock=clock,
                home_id=home["id"], away_id=away["id"],
                home_ab=home["abbrev"], away_ab=away["abbrev"],
                win_team=win_team, win_is_home=win_is_home,
                winner=d.get("winningPlayerId"), loser=d.get("losingPlayerId"),
                x=x, y=y, zone=d.get("zoneCode"),  # zone from winner's view
                home_attack=home_attack, def_team=def_team,
                home_sk=home_sk, away_sk=away_sk, home_g=home_g, away_g=away_g,
                score_home=sh, score_away=sa,
                prev_reason=prev_reason, prev_type=prev_type))

        if p["typeDescKey"] == "goal":
            if d.get("eventOwnerTeamId") == home["id"]:
                sh += 1
            else:
                sa += 1
        if p["typeDescKey"] in ("stoppage", "goal", "period-start", "penalty"):
            prev_type = p["typeDescKey"]
            prev_reason = d.get("reason") if p["typeDescKey"] == "stoppage" else p["typeDescKey"]

fo = pd.DataFrame(faceoffs)
sh_df = pd.DataFrame(shots)
print("faceoffs", len(fo), "shots", len(sh_df))

# ---- simple xG model: logistic on unblocked attempts, goalie in ----
m = sh_df[(sh_df.goalie_in == 1) & (sh_df.period <= 4)].copy()
types = ["wrist", "slap", "snap", "backhand", "tip-in", "deflected", "wrap-around"]


def design(df):
    cols = [np.ones(len(df)), np.log1p(df.dist), df.angle / 45.0,
            (df.angle / 45.0) ** 2, df.rebound, df.rush,
            (df.skaters_for - df.skaters_against).clip(-2, 2)]
    for ty in types[1:]:
        cols.append((df.shot_type == ty).astype(float))
    return np.column_stack(cols)


X, yv = design(m), m.is_goal.values.astype(float)
beta = np.zeros(X.shape[1])
for _ in range(50):  # Newton-Raphson with a whisper of ridge
    p = 1 / (1 + np.exp(-X @ beta))
    W = p * (1 - p)
    grad = X.T @ (yv - p) - 1e-4 * beta
    hess = (X.T * W) @ X + 1e-4 * np.eye(len(beta))
    step = np.linalg.solve(hess, grad)
    beta += step
    if np.abs(step).max() < 1e-8:
        break
m["xg"] = 1 / (1 + np.exp(-X @ beta))
print("xG: n=%d goal rate=%.4f mean pred=%.4f" % (len(m), yv.mean(), m.xg.mean()))
sh_df = sh_df.merge(m[["game", "clock", "team_id", "xg"]],
                    on=["game", "clock", "team_id"], how="left")
sh_df["xg"] = sh_df.xg.fillna(0.0)  # empty-net attempts excluded from windows below

# ---- 30s window after each faceoff: xG for winner's team vs the other ----
sh_df = sh_df.sort_values(["game", "clock"]).reset_index(drop=True)
by_game = {gid: grp for gid, grp in sh_df.groupby("game")}
xg_for, xg_against, att_for, att_against, goals_for, goals_against = [], [], [], [], [], []
for r in fo.itertuples():
    grp = by_game.get(r.game)
    if grp is None:
        xg_for.append(0); xg_against.append(0); att_for.append(0)
        att_against.append(0); goals_for.append(0); goals_against.append(0)
        continue
    w = grp[(grp.period == r.period) & (grp.clock > r.clock) & (grp.clock <= r.clock + 30)]
    wf = w[w.team_id == r.win_team]
    wa = w[w.team_id != r.win_team]
    xg_for.append(wf.xg.sum()); xg_against.append(wa.xg.sum())
    att_for.append(len(wf)); att_against.append(len(wa))
    goals_for.append(wf.is_goal.sum()); goals_against.append(wa.is_goal.sum())
fo["xg30_for"], fo["xg30_against"] = xg_for, xg_against
fo["att30_for"], fo["att30_against"] = att_for, att_against
fo["goals30_for"], fo["goals30_against"] = goals_for, goals_against

# ---- handedness + strong-side flags ----
for side in ("winner", "loser"):
    fo[side + "_shoots"] = fo[side].map(hand)
    fo[side + "_name"] = fo[side].map(pname)
    fo[side + "_pos"] = fo[side].map(ppos)
# attack sign for winner / loser
fo["win_atk"] = np.where(fo.win_is_home, fo.home_attack, -fo.home_attack)
fo["win_rel"] = np.sign(fo.y) * fo.win_atk
fo["lose_rel"] = -fo.win_rel
fo["win_strong"] = np.where(fo.winner_shoots == "L", fo.win_rel == 1,
                            np.where(fo.winner_shoots == "R", fo.win_rel == -1, np.nan))
fo["lose_strong"] = np.where(fo.loser_shoots == "L", fo.lose_rel == 1,
                             np.where(fo.loser_shoots == "R", fo.lose_rel == -1, np.nan))
fo["center_ice"] = fo.y == 0
print("handedness known: winner %.3f loser %.3f" %
      (fo.winner_shoots.notna().mean(), fo.loser_shoots.notna().mean()))

fo.to_csv(os.path.join(DATA, "faceoffs.csv.gz"), index=False)
sh_df.to_csv(os.path.join(DATA, "shots.csv.gz"), index=False)
print("wrote faceoffs.csv.gz, shots.csv.gz")
