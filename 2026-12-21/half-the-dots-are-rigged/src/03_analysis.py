"""Half the Dots Are Rigged: faceoff handedness, geometry, and deployment.

Questions:
1. How big is the strong-side effect, raw and with player fixed effects?
2. Is it geometry or selection? (center-ice placebo, within-player splits)
3. Do coaches deploy for it? (strong-side share by zone / stoppage type)
4. What is a weak-side draw worth in expected goals?
5. Which rosters are structurally exposed? (right-shot center share by team)

Outputs: data/summary.json, data/team_table.csv, data/player_splits.csv,
charts/*.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import minimize

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
    "axes.axisbelow": True,
})
INK, ACCENT, GREY, ORANGE = "#1a1a2e", "#c0392b", "#7f8c8d", "#e67e22"

fo = pd.read_csv(os.path.join(DATA, "faceoffs.csv.gz"))
S = {"faceoffs": int(len(fo)), "games": int(fo.game.nunique())}

# ---------------------------------------------------------------- long form
# One row per player per draw (winner row + loser row).
def long_form(fo):
    w = pd.DataFrame(dict(
        game=fo.game, season=fo.season, period=fo.period, t=fo.t,
        pid=fo.winner, name=fo.winner_name, shoots=fo.winner_shoots,
        pos=fo.winner_pos, opp=fo.loser, opp_shoots=fo.loser_shoots, win=1,
        is_home=fo.win_is_home,
        team=np.where(fo.win_is_home, fo.home_ab, fo.away_ab), zone=fo.zone,
        rel=fo.win_rel, strong=fo.win_strong, prev_reason=fo.prev_reason,
        center_ice=fo.center_ice,
        sk_for=np.where(fo.win_is_home, fo.home_sk, fo.away_sk),
        sk_against=np.where(fo.win_is_home, fo.away_sk, fo.home_sk),
        score_diff=np.where(fo.win_is_home, fo.score_home - fo.score_away,
                            fo.score_away - fo.score_home)))
    l = pd.DataFrame(dict(
        game=fo.game, season=fo.season, period=fo.period, t=fo.t,
        pid=fo.loser, name=fo.loser_name, shoots=fo.loser_shoots,
        pos=fo.loser_pos, opp=fo.winner, opp_shoots=fo.winner_shoots, win=0,
        is_home=~fo.win_is_home,
        team=np.where(fo.win_is_home, fo.away_ab, fo.home_ab),
        zone=fo.zone.map({"O": "D", "D": "O", "N": "N"}),
        rel=fo.lose_rel, strong=fo.lose_strong, prev_reason=fo.prev_reason,
        center_ice=fo.center_ice,
        sk_for=np.where(fo.win_is_home, fo.away_sk, fo.home_sk),
        sk_against=np.where(fo.win_is_home, fo.home_sk, fo.away_sk),
        score_diff=np.where(fo.win_is_home, fo.score_away - fo.score_home,
                            fo.score_home - fo.score_away)))
    return pd.concat([w, l], ignore_index=True)


p = long_form(fo)
q = p[~p.center_ice].copy()          # draws with a side
ci = p[p.center_ice]                  # center ice: no side, the placebo

# ------------------------------------------------- 1. matchup matrix (raw)
cells = q.groupby(["shoots", "opp_shoots", "strong"])["win"].agg(["mean", "count"])
S["cells"] = {f"{a}v{b}_strong{int(c)}": {"win": float(r["mean"]), "n": int(r["count"])}
              for (a, b, c), r in cells.iterrows()}
S["center_ice"] = {f"{a}v{b}": {"win": float(r["mean"]), "n": int(r["count"])}
                   for (a, b), r in ci.groupby(["shoots", "opp_shoots"])["win"].agg(["mean", "count"]).iterrows()}
S["home_win_raw"] = float(p[p.is_home]["win"].mean())
S["home_win_center_ice"] = float(ci[ci.is_home]["win"].mean())

# dot-side geography: share of defensive-zone dots on the lefty-strong side
dz = q[q.zone == "D"].copy()
dz["dot_Lstrong"] = dz.rel == 1
S["dz_dot_Lstrong_share"] = float(dz.dot_Lstrong.mean())
S["dz_dot_Lstrong_by_reason"] = {
    k: {"share": float(v["mean"]), "n": int(v["count"])}
    for k, v in dz.groupby("prev_reason")["dot_Lstrong"].agg(["mean", "count"]).iterrows()
    if v["count"] >= 500}

# ------------------------------------------------- 2. player fixed effects
# Faceoff-level logistic: home win ~ matchup cell + zone + strength + score
# + period + skill[home center] - skill[away center]. Ridge on skills.
f = fo[~fo.center_ice & (fo.period <= 3)].copy()
f["home_win"] = f.win_is_home.astype(int)
f["home_pid"] = np.where(f.win_is_home, f.winner, f.loser)
f["away_pid"] = np.where(f.win_is_home, f.loser, f.winner)
f["home_shoots"] = np.where(f.win_is_home, f.winner_shoots, f.loser_shoots)
f["away_shoots"] = np.where(f.win_is_home, f.loser_shoots, f.winner_shoots)
f["home_strong"] = np.where(f.win_is_home, f.win_strong, f.lose_strong)
f["home_zone"] = np.where(f.win_is_home, f.zone,
                          f.zone.map({"O": "D", "D": "O", "N": "N"}))
counts = pd.concat([f.home_pid, f.away_pid]).value_counts()
keep = sorted(counts[counts >= 150].index)
f = f[f.home_pid.isin(keep) & f.away_pid.isin(keep)].reset_index(drop=True)
pidx = {pid: i for i, pid in enumerate(keep)}
S["fe_draws"], S["fe_players"] = int(len(f)), int(len(keep))

CELL_LIST = [("L", "L", 1), ("L", "L", 0), ("R", "R", 1), ("R", "R", 0),
             ("L", "R", 1), ("R", "L", 1), ("R", "L", 0)]  # ref: L v R, both weak
names, cols = [], []
def add(name, vals):
    names.append(name); cols.append(np.asarray(vals, float))
add("home_intercept", np.ones(len(f)))
for a, b, s in CELL_LIST:
    add(f"cell_{a}v{b}_homeStrong{s}",
        ((f.home_shoots == a) & (f.away_shoots == b) & (f.home_strong == s)).astype(float))
add("home_zone_O", (f.home_zone == "O").astype(float))
add("home_zone_D", (f.home_zone == "D").astype(float))
add("sk_diff", (f.home_sk - f.away_sk).clip(-2, 2))
add("score_diff", (f.score_home - f.score_away).clip(-3, 3))
add("period2", (f.period == 2).astype(float))
add("period3", (f.period == 3).astype(float))
X = np.column_stack(cols)
rows = np.arange(len(f))
P = sparse.csr_matrix(
    (np.concatenate([np.ones(len(f)), -np.ones(len(f))]),
     (np.concatenate([rows, rows]),
      np.concatenate([f.home_pid.map(pidx), f.away_pid.map(pidx)]))),
    shape=(len(f), len(keep)))
y = f.home_win.values.astype(float)
LAM = 2.0

def fg(beta):
    eta = X @ beta[:X.shape[1]] + P @ beta[X.shape[1]:]
    pr = 1 / (1 + np.exp(-eta))
    r = pr - y
    nll = -np.sum(y * np.log(pr + 1e-12) + (1 - y) * np.log(1 - pr + 1e-12)) \
        + LAM * np.sum(beta[X.shape[1]:] ** 2)
    grad = np.concatenate([X.T @ r, P.T @ r + 2 * LAM * beta[X.shape[1]:]])
    return nll, grad

res = minimize(fg, np.zeros(X.shape[1] + len(keep)), jac=True,
               method="L-BFGS-B", options=dict(maxiter=300))
coef = dict(zip(names, res.x[:X.shape[1]]))
S["fe_coef"] = {k: float(v) for k, v in coef.items()}
# geometry swings in logit and pp at 50%
S["fe_swing_LL_logit"] = float(coef["cell_LvL_homeStrong1"] - coef["cell_LvL_homeStrong0"])
S["fe_swing_RR_logit"] = float(coef["cell_RvR_homeStrong1"] - coef["cell_RvR_homeStrong0"])
for k in ("fe_swing_LL_logit", "fe_swing_RR_logit"):
    S[k.replace("logit", "pp")] = float(100 * (1 / (1 + np.exp(-S[k] / 2))
                                               - 1 / (1 + np.exp(S[k] / 2))))
name_of = {}
for pid, nm in zip(fo.winner, fo.winner_name): name_of[pid] = nm
for pid, nm in zip(fo.loser, fo.loser_name): name_of[pid] = nm
skill = pd.Series(res.x[X.shape[1]:], index=keep)
S["skill_top"] = [(name_of[i], float(v)) for i, v in skill.sort_values(ascending=False).head(8).items()]
S["skill_crosby"] = float(skill[[i for i in keep if name_of[i] == "Sidney Crosby"][0]])
S["skill_iqr"] = [float(skill.quantile(0.25)), float(skill.quantile(0.75))]

# ------------------------------------------------- 3. within-player splits
g = q.groupby(["pid", "name", "shoots", "strong"])["win"].agg(["mean", "count"]).reset_index()
piv = g.pivot_table(index=["pid", "name", "shoots"], columns="strong",
                    values=["mean", "count"])
piv.columns = [f"{a}_{int(b)}" for a, b in piv.columns]
piv = piv.dropna().reset_index()
piv["diff"] = piv.mean_1 - piv.mean_0
piv["tot"] = piv.count_0 + piv.count_1
piv.to_csv(os.path.join(DATA, "player_splits.csv"), index=False)
big = piv[piv.tot >= 1200]
S["within_player_median_diff_L"] = float(big[big.shoots == "L"]["diff"].median())
S["within_player_median_diff_R"] = float(big[big.shoots == "R"]["diff"].median())
for nm in ["Sidney Crosby", "Connor McDavid", "Leon Draisaitl",
           "Ryan Nugent-Hopkins", "Auston Matthews"]:
    r = piv[piv.name == nm].iloc[0]
    S[f"split_{nm}"] = {"weak": float(r.mean_0), "strong": float(r.mean_1),
                        "n_weak": int(r.count_0), "n_strong": int(r.count_1)}

# ------------------------------------------------- 4. deployment
S["strong_share_zone_shoots"] = {
    f"{z}_{s}": {"share": float(r["mean"]), "n": int(r["count"])}
    for (z, s), r in q.groupby(["zone", "shoots"])["strong"].agg(["mean", "count"]).iterrows()}
late = dz[(dz.period == 3) & (dz.t >= 900) & (dz.score_diff.abs() <= 1)]
S["late_close_dz"] = {
    s: {"strong_share": float(r["mean"]), "n": int(r["count"])}
    for s, r in late.groupby("shoots")["strong"].agg(["mean", "count"]).iterrows()}
pk = dz[dz.sk_for < dz.sk_against]
S["pk_dz_strong_share"] = {
    s: {"share": float(r["mean"]), "n": int(r["count"])}
    for s, r in pk.groupby("shoots")["strong"].agg(["mean", "count"]).iterrows()}

# ------------------------------------------------- 5. value of a won draw
# Net xG in the 30s after the draw, from the winner's perspective, by the
# winner's zone. The swing from winning vs losing a defensive draw is
# net(DZ win) - net(DZ loss), and net(DZ loss) = -net(OZ win) by symmetry
# of the same faceoff seen from the other bench.
fo5 = fo[(fo.home_sk == 5) & (fo.away_sk == 5)]
val = {}
for z in ["D", "O", "N"]:
    d = fo[fo.zone == z]
    d5 = fo5[fo5.zone == z]
    val[z] = {"n": int(len(d)),
              "net_xg30_winner": float((d.xg30_for - d.xg30_against).mean()),
              "net_xg30_winner_5v5": float((d5.xg30_for - d5.xg30_against).mean()),
              "net_goals30_winner": float((d.goals30_for - d.goals30_against).mean())}
S["draw_value"] = val
S["dz_win_swing_xg30"] = val["D"]["net_xg30_winner"] + val["O"]["net_xg30_winner"]
S["dz_win_swing_xg30_5v5"] = val["D"]["net_xg30_winner_5v5"] + val["O"]["net_xg30_winner_5v5"]
# price of a weak-side lefty-vs-lefty DZ draw vs the strong-side version
S["weak_LL_dz_cost_xg"] = float(S["fe_swing_LL_pp"] / 100 * S["dz_win_swing_xg30_5v5"])

# ------------------------------------------------- 6. team exposure
team = q.groupby(["season", "team"]).agg(
    draws=("win", "size"), win_pct=("win", "mean"), strong_share=("strong", "mean"),
    r_share=("shoots", lambda s: (s == "R").mean())).reset_index()
dz_team = dz.groupby(["season", "team"]).agg(
    dz_draws=("win", "size"), dz_win=("win", "mean"),
    dz_weak_share=("strong", lambda s: 1 - s.mean()),
    dz_r_share=("shoots", lambda s: (s == "R").mean())).reset_index()
team = team.merge(dz_team, on=["season", "team"])
# expected DZ wins left on the table vs a both-strong counterfactual, priced
# crudely: weak-side DZ draws x average geometry penalty (half the LL swing,
# since only same-handedness weak draws carry the full penalty) x swing value
team["weak_dz_draws"] = team.dz_draws * team.dz_weak_share
team["est_xg_cost_season"] = (team.weak_dz_draws * (S["fe_swing_LL_pp"] / 200)
                              * S["dz_win_swing_xg30_5v5"])
team.to_csv(os.path.join(DATA, "team_table.csv"), index=False)
S["corr_rshare_dzweak"] = float(team[["dz_r_share", "dz_weak_share"]].corr().iloc[0, 1])
S["corr_strongshare_winpct"] = float(team[["strong_share", "win_pct"]].corr().iloc[0, 1])
S["team_strong_share_range"] = [float(team.strong_share.min()), float(team.strong_share.max())]
S["edm"] = team[team.team == "EDM"].to_dict("records")

with open(os.path.join(DATA, "summary.json"), "w") as fh:
    json.dump(S, fh, indent=1, default=str)
print(json.dumps(S, indent=1, default=str)[:4000])

# ---------------------------------------------------------------- charts
# 1. matchup cells
labels = ["L vs L\nstrong", "L vs L\nweak", "R vs R\nstrong", "R vs R\nweak",
          "L vs R\nboth strong", "L vs R\nboth weak", "center ice\nL vs R"]
vals = [S["cells"]["LvL_strong1"]["win"], S["cells"]["LvL_strong0"]["win"],
        S["cells"]["RvR_strong1"]["win"], S["cells"]["RvR_strong0"]["win"],
        S["cells"]["LvR_strong1"]["win"], S["cells"]["LvR_strong0"]["win"],
        S["center_ice"]["LvR"]["win"]]
ns = [S["cells"]["LvL_strong1"]["n"], S["cells"]["LvL_strong0"]["n"],
      S["cells"]["RvR_strong1"]["n"], S["cells"]["RvR_strong0"]["n"],
      S["cells"]["LvR_strong1"]["n"], S["cells"]["LvR_strong0"]["n"],
      S["center_ice"]["LvR"]["n"]]
err = [1.96 * np.sqrt(v * (1 - v) / n) for v, n in zip(vals, ns)]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.bar(labels, [100 * v for v in vals], yerr=[100 * e for e in err], capsize=3,
       color=[ACCENT, GREY, ACCENT, GREY, ORANGE, "#b0b7ba", INK])
ax.axhline(50, color=INK, lw=0.9)
ax.set_ylim(40, 60); ax.set_ylabel("faceoff win % (first-named center)")
ax.set_title("Same-handedness draws are rigged by the dot: 56.8 vs 43.2",
             loc="left", fontweight="bold", color=INK)
for i, v in enumerate(vals):
    ax.text(i, 100 * v + 0.7, f"{100*v:.1f}", ha="center", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "01_matchup_cells.png")); plt.close(fig)

# 2. within-player scatter, lefties with 800+ sided draws
pl = piv[(piv.shoots == "L") & (piv.tot >= 800)]
fig, ax = plt.subplots(figsize=(6.4, 5.2))
ax.scatter(100 * pl.mean_0, 100 * pl.mean_1, s=28, color=GREY, alpha=0.75)
ax.plot([35, 65], [35, 65], color=INK, lw=0.8, ls="--")
for nm in ["Sidney Crosby", "Connor McDavid", "Leon Draisaitl", "Tomas Hertl"]:
    r = pl[pl.name == nm].iloc[0]
    ax.scatter([100 * r.mean_0], [100 * r.mean_1], s=70, color=ACCENT, zorder=5)
    ax.annotate(nm.split()[-1], (100 * r.mean_0, 100 * r.mean_1),
                textcoords="offset points", xytext=(6, 6), fontsize=9, color=INK)
ax.set_xlabel("win % on weak side"); ax.set_ylabel("win % on strong side")
ax.set_title("Every lefty center is two players (800+ draws each)",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "02_within_player.png")); plt.close(fig)

# 3. deployment: strong share by zone and handedness
zones = ["D", "N", "O"]
fig, ax = plt.subplots(figsize=(7, 4.2))
x = np.arange(3)
for i, (s, c) in enumerate([("L", ACCENT), ("R", INK)]):
    v = [100 * S["strong_share_zone_shoots"][f"{z}_{s}"]["share"] for z in zones]
    ax.bar(x + (i - 0.5) * 0.36, v, width=0.36, label=f"shoots {s}", color=c)
    for xi, vi in zip(x + (i - 0.5) * 0.36, v):
        ax.text(xi, vi + 1.2, f"{vi:.0f}", ha="center", fontsize=9)
ax.axhline(50, color=GREY, lw=0.9, ls="--")
ax.set_xticks(x, ["defensive zone", "neutral zone", "offensive zone"])
ax.set_ylim(0, 92); ax.set_ylabel("% of draws taken on strong side")
ax.set_title("Coaches deploy for the dot everywhere except lefty DZ draws",
             loc="left", fontweight="bold", color=INK)
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "03_deployment.png")); plt.close(fig)

# 4. team strong share vs win pct (both seasons pooled per team-season)
fig, ax = plt.subplots(figsize=(7, 4.6))
ax.scatter(100 * team.strong_share, 100 * team.win_pct, s=34, color=GREY, alpha=0.8)
for _, r in team.iterrows():
    if r.team in ("EDM", "DAL", "VAN", "NYR", "WSH") and r.season == 20242025:
        ax.scatter([100 * r.strong_share], [100 * r.win_pct], s=70, color=ACCENT, zorder=5)
        ax.annotate(r.team, (100 * r.strong_share, 100 * r.win_pct),
                    textcoords="offset points", xytext=(6, 6), fontsize=9, color=INK)
ax.axhline(50, color=INK, lw=0.8, ls="--")
ax.set_xlabel("team-season strong-side share of all sided draws (%)")
ax.set_ylabel("team faceoff win %")
ax.set_title("Deployment is a team skill, and it shows in the standings column",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "04_team_deployment.png")); plt.close(fig)

# 5. DZ dot geography by stoppage reason
reasons = ["icing", "penalty", "tv-timeout", "puck-in-netting",
           "goalie-stopped-after-sog", "puck-frozen"]
vals = [100 * S["dz_dot_Lstrong_by_reason"][r]["share"] for r in reasons]
fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.barh(reasons[::-1], vals[::-1], color=[GREY] * 5 + [ACCENT])
ax.axvline(50, color=INK, lw=0.9, ls="--")
ax.set_xlabel("% of defensive-zone dots on the lefty-strong side")
ax.set_title("The dots themselves are not 50/50, and icing dots are 27/73",
             loc="left", fontweight="bold", color=INK)
for i, v in enumerate(vals[::-1]):
    ax.text(v + 1, i, f"{v:.0f}", va="center", fontsize=9)
ax.set_xlim(0, 62)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "05_dot_geography.png")); plt.close(fig)

print("charts done")
