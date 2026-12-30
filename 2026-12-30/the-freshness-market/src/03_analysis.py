"""Analysis: price the line change and the freshness differential.

Questions
1. What happens in the minute after an on-the-fly line change?
2. How much is a shift-age (freshness) differential worth, raw and with
   puck-zone / siege controls?
3. Why does period 2 score more? (long change -> older, more unequal shifts)
4. Do teams that manufacture freshness actually win more? Persistence?
5. What is it worth in goals/season, vs home ice?
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CHARTS = os.path.join(HERE, "..", "charts")
os.makedirs(CHARTS, exist_ok=True)
INK, ACCENT, TEAL, GREY = "#1f2a37", "#e4572e", "#177e89", "#8a94a6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GREY,
                     "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK,
                     "axes.titlesize": 13, "axes.titleweight": "bold"})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, name), dpi=150)
    plt.close(fig)
    print("chart", name)


# ---------------------------------------------------------------- load
ch = pd.read_csv(os.path.join(DATA, "changes.csv.gz"), dtype={"sit": str})
ch["sit"] = ch.sit.str.zfill(4)
pa = pd.read_csv(os.path.join(DATA, "panel_sample.csv.gz"))
go = pd.read_csv(os.path.join(DATA, "goals.csv"), dtype={"sit": str})
go["sit"] = go.sit.str.zfill(4)
GAMES = pa.game_id.nunique()
summary = {"games": int(GAMES)}

# pooled team-perspective panel
h = pd.DataFrame({
    "game_id": pa.game_id, "season": pa.season, "team": pa.home,
    "opp": pa.away, "period": pa.period, "t": pa.t,
    "since_own": pa.since_home_change, "since_opp": pa.since_away_change,
    "age_own": pa.age_home, "age_opp": pa.age_away,
    "gf20": pa.goal_home_20.astype(int), "ga20": pa.goal_away_20.astype(int),
    "score_diff": pa.score_diff_home, "zone": pa.zone_home,
    "zone_age": pa.zone_age, "att_f_prior": pa.att_home_prior30,
    "att_a_prior": pa.att_away_prior30, "is_home": 1})
a = pd.DataFrame({
    "game_id": pa.game_id, "season": pa.season, "team": pa.away,
    "opp": pa.home, "period": pa.period, "t": pa.t,
    "since_own": pa.since_away_change, "since_opp": pa.since_home_change,
    "age_own": pa.age_away, "age_opp": pa.age_home,
    "gf20": pa.goal_away_20.astype(int), "ga20": pa.goal_home_20.astype(int),
    "score_diff": -pa.score_diff_home,
    "zone": pa.zone_home.map({"D": "O", "O": "D", "N": "N"}),
    "zone_age": pa.zone_age, "att_f_prior": pa.att_away_prior30,
    "att_a_prior": pa.att_home_prior30, "is_home": 0})
P = pd.concat([h, a], ignore_index=True)
P["age_diff"] = P.age_opp - P.age_own          # >0: own skaters fresher
P["net20"] = P.gf20 - P.ga20
P["att_diff_prior"] = P.att_f_prior - P.att_a_prior
FIVE_V_FIVE_MIN = len(pa) * 5 / GAMES / 60     # sampled every 5s
summary["five_v_five_min_per_game"] = round(FIVE_V_FIVE_MIN, 1)
summary["home_net60"] = round(
    (pa.goal_home_20.mean() - pa.goal_away_20.mean()) / 20 * 3600, 3)

# ------------------------------------------------- 1. hazard after change
otf = ch[(ch.on_the_fly) & (ch.sit == "1551")].copy()
full = otf[otf.n_in >= 3]
summary["otf_changes_5v5"] = int(len(otf))
summary["full_changes_5v5"] = int(len(full))
summary["full_changes_per_team_game"] = round(len(full) / GAMES / 2, 1)
bins = [("0_10", 10, "0-10s"), ("10_20", 10, "10-20s"),
        ("20_30", 10, "20-30s"), ("30_45", 15, "30-45s"),
        ("45_60", 15, "45-60s"), ("60_120", 60, "60-120s")]
haz = []
for b, w, lab in bins:
    haz.append({"bin": lab,
                "gf60": full[f"gf_{b}"].mean() / w * 3600,
                "ga60": full[f"ga_{b}"].mean() / w * 3600})
haz = pd.DataFrame(haz)
base_gf = P.gf20.mean() / 20 * 3600
summary["baseline_gf60"] = round(base_gf, 2)
summary["hazard_full_change"] = haz.round(2).to_dict("records")
summary["ga60_first10_full"] = round(haz.ga60.iloc[0], 2)
summary["net60_first20_full"] = round(
    ((full.gf_0_10 + full.gf_10_20) - (full.ga_0_10 + full.ga_10_20))
    .mean() / 20 * 3600, 2)
# by period, first 20s
per = full.copy()
per["gf20"] = per.gf_0_10 + per.gf_10_20
per["ga20"] = per.ga_0_10 + per.ga_10_20
summary["post_change_by_period"] = (
    per.groupby("period")
    .apply(lambda d: pd.Series({
        "n": len(d), "gf60": d.gf20.mean() / 20 * 3600,
        "ga60": d.ga20.mean() / 20 * 3600,
        "net60": (d.gf20 - d.ga20).mean() / 20 * 3600}))
    .round(2).to_dict("index"))
summary["full_changes_by_period_per_team_game"] = (
    full.groupby("period").size() / GAMES / 2).round(1).to_dict()

fig, ax = plt.subplots(figsize=(10, 5.2))
x = np.arange(len(haz))
ax.plot(x, haz.gf60, "o-", color=TEAL, lw=2.5, label="Goals for / 60")
ax.plot(x, haz.ga60, "o-", color=ACCENT, lw=2.5, label="Goals against / 60")
ax.axhline(base_gf, color=GREY, ls="--", lw=1.2,
           label=f"5v5 baseline ({base_gf:.2f}/60)")
for i, r in haz.iterrows():
    ax.annotate(f"{r.gf60:.2f}", (i, r.gf60), textcoords="offset points",
                xytext=(0, 8), ha="center", color=TEAL, fontsize=10)
    ax.annotate(f"{r.ga60:.2f}", (i, r.ga60), textcoords="offset points",
                xytext=(0, -16), ha="center", color=ACCENT, fontsize=10)
ax.set_xticks(x, haz.bin)
ax.set_xlabel("Seconds after an on-the-fly full line change (3+ skaters)")
ax.set_ylabel("Goal rate per 60 minutes")
ax.set_title("The safest 10 seconds in hockey are right after you change")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "01_hazard_after_change.png")

# ------------------------------------------------- 2. freshness curve
edges = [-100, -30, -20, -10, -5, 0, 5, 10, 20, 30, 100]
labels = ["<-30", "-30..-20", "-20..-10", "-10..-5", "-5..0",
          "0..5", "5..10", "10..20", "20..30", ">30"]
P["age_bin"] = pd.cut(P.age_diff, edges, labels=labels)
curve = P.groupby("age_bin", observed=True).agg(
    n=("net20", "size"), net60=("net20", lambda s: s.mean() / 20 * 3600),
    gf60=("gf20", lambda s: s.mean() / 20 * 3600),
    ga60=("ga20", lambda s: s.mean() / 20 * 3600)).reset_index()
summary["freshness_curve"] = curve.round(2).to_dict("records")
summary["net60_fresh30"] = round(curve.net60.iloc[-1], 2)
summary["net60_stale30"] = round(curve.net60.iloc[0], 2)

Q = P[P.zone_age <= 10].copy()          # puck zone known recently
Q["age_bin6"] = pd.cut(Q.age_diff, [-100, -20, -10, 0, 10, 20, 100],
                       labels=["<-20", "-20..-10", "-10..0",
                               "0..10", "10..20", ">20"])
zone_curve = Q.pivot_table(index="age_bin6", columns="zone", values="net20",
                           aggfunc=lambda s: s.mean() / 20 * 3600,
                           observed=True)
summary["freshness_by_zone_net60"] = zone_curve.round(2).to_dict()

fig, axes = plt.subplots(1, 2, figsize=(11, 5.2),
                         gridspec_kw={"width_ratios": [1.25, 1]})
ax = axes[0]
ax.plot(curve.age_bin, curve.net60, "o-", color=INK, lw=2.5)
ax.fill_between(range(len(curve)), curve.net60, 0,
                where=curve.net60 > 0, color=TEAL, alpha=.25)
ax.fill_between(range(len(curve)), curve.net60, 0,
                where=curve.net60 < 0, color=ACCENT, alpha=.25)
ax.axhline(0, color=GREY, lw=1)
ax.set_xlabel("Shift-age differential (seconds)\n"
              "positive = your skaters are fresher than theirs")
ax.set_ylabel("Net goals per 60 (next 20s)")
ax.set_title("Freshness is a 6-goal swing")
ax.tick_params(axis="x", rotation=40)
ax.spines[["top", "right"]].set_visible(False)
ax = axes[1]
for zone, color, lab in [("O", TEAL, "Puck in offensive zone"),
                         ("N", GREY, "Neutral zone"),
                         ("D", ACCENT, "Puck in defensive zone")]:
    ax.plot(zone_curve.index, zone_curve[zone], "o-", color=color,
            lw=2.2, label=lab)
ax.axhline(0, color=GREY, lw=1)
ax.set_xlabel("Shift-age differential (seconds)")
ax.set_title("...and it survives puck-zone controls")
ax.legend(frameon=False, fontsize=9)
ax.tick_params(axis="x", rotation=40)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "02_freshness_curve.png")

# ------------------------------------------------- 3. period 2
p2 = P.groupby("period").agg(
    goal_rate20=("gf20", "mean"),
    mean_abs_age_diff=("age_diff", lambda s: s.abs().mean()),
    sd_age_diff=("age_diff", "std"),
    mean_age_own=("age_own", "mean")).reset_index()
p2["total_goals60"] = p2.goal_rate20 / 20 * 3600 * 2
summary["period_table"] = p2.round(3).to_dict("records")
# reweight period-2 seconds to period-1 age-diff distribution
fine = pd.cut(P.age_diff, np.arange(-60, 65, 5))
P["fine"] = fine
w1 = P[P.period == 1].groupby("fine", observed=True).size()
w2 = P[P.period == 2].groupby("fine", observed=True).size()
rate2 = P[P.period == 2].groupby("fine", observed=True).gf20.mean()
common = w1.index.intersection(w2.index)
pred = float((rate2[common] * (w1[common] / w1[common].sum())).sum())
actual2 = float(P[P.period == 2].gf20.mean())
actual1 = float(P[P.period == 1].gf20.mean())
summary["p2_goal_rate_excess_pct"] = round((actual2 / actual1 - 1) * 100, 1)
summary["p2_excess_explained_by_age_mix_pct"] = round(
    (actual2 - pred) / (actual2 - actual1) * 100, 1)

fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
ax = axes[0]
ax.bar(["Period 1", "Period 2", "Period 3"], p2.total_goals60,
       color=[GREY, ACCENT, GREY])
for i, v in enumerate(p2.total_goals60):
    ax.annotate(f"{v:.2f}", (i, v), textcoords="offset points",
                xytext=(0, 6), ha="center")
ax.set_ylim(0, p2.total_goals60.max() * 1.18)
ax.set_ylabel("Total 5v5 goals per 60 (both teams)")
ax.set_title("Period 2 scores more")
ax.spines[["top", "right"]].set_visible(False)
ax = axes[1]
for per_n, color in [(1, GREY), (2, ACCENT), (3, TEAL)]:
    s = P[P.period == per_n].age_diff.clip(-45, 45)
    ax.hist(s, bins=45, density=True, histtype="step", lw=2,
            color=color, label=f"Period {per_n}")
ax.set_xlabel("Shift-age differential (seconds)")
ax.set_ylabel("Density")
ax.set_title("...because its shifts are older and more unequal")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "03_period2.png")

# ------------------------------------------------- 4. teams
tm = P.groupby(["season", "team"]).agg(
    n=("net20", "size"), age_diff=("age_diff", "mean"),
    age_own=("age_own", "mean"), age_opp=("age_opp", "mean"),
    share_fresh10=("age_diff", lambda s: (s > 10).mean()),
    share_stale10=("age_diff", lambda s: (s < -10).mean()),
    net60=("net20", lambda s: s.mean() / 20 * 3600)).reset_index()
tm.to_csv(os.path.join(DATA, "team_table.csv"), index=False)
for col in ["age_diff", "age_own", "age_opp", "net60"]:
    piv = tm.pivot(index="team", columns="season", values=col).dropna()
    summary[f"persistence_{col}"] = round(piv.corr().iloc[0, 1], 2)
summary["corr_team_age_diff_net60"] = round(
    tm[["age_diff", "net60"]].corr().iloc[0, 1], 3)
summary["corr_team_age_own_net60"] = round(
    tm[["age_own", "net60"]].corr().iloc[0, 1], 3)
summary["corr_team_age_opp_net60"] = round(
    tm[["age_opp", "net60"]].corr().iloc[0, 1], 3)
summary["team_age_diff_sd"] = round(tm.age_diff.std(), 2)
edm = tm[tm.team == "EDM"].copy()
edm["age_diff_rank"] = [int((tm[tm.season == s].age_diff > v).sum() + 1)
                        for s, v in zip(edm.season, edm.age_diff)]
summary["edmonton"] = edm.round(2).to_dict("records")
summary["freshest_team_seasons"] = (
    tm.nlargest(5, "age_diff")[["season", "team", "age_diff", "net60"]]
    .round(2).to_dict("records"))
summary["stalest_team_seasons"] = (
    tm.nsmallest(5, "age_diff")[["season", "team", "age_diff", "net60"]]
    .round(2).to_dict("records"))

fig, ax = plt.subplots(figsize=(10, 5.6))
for season, marker in [(20232024, "o"), (20242025, "s")]:
    d = tm[tm.season == season]
    ax.scatter(d.age_diff, d.net60, s=70, alpha=.75, marker=marker,
               color=TEAL if season == 20232024 else ACCENT,
               label=f"{str(season)[:4]}-{str(season)[6:]}")
for _, r in tm.iterrows():
    if r.team in ("EDM", "OTT", "VAN", "CBJ", "MIN", "CGY"):
        ax.annotate(f"{r.team} {str(r.season)[2:4]}-{str(r.season)[6:]}",
                    (r.age_diff, r.net60), textcoords="offset points",
                    xytext=(6, 6), fontsize=9)
ax.axhline(0, color=GREY, lw=1)
ax.axvline(0, color=GREY, lw=1)
ax.set_xlabel("Mean shift-age differential at 5v5 (seconds, + = fresher)")
ax.set_ylabel("5v5 net goals per 60")
ax.set_title("Teams that buy freshness don't win more")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "04_team_freshness.png")

# game level, within team-season
G = P.groupby(["game_id", "season", "team"]).agg(
    age_diff=("age_diff", "mean"),
    net60=("net20", lambda s: s.mean() / 20 * 3600)).reset_index()
G["ad_dm"] = G.age_diff - G.groupby(["season", "team"]).age_diff.transform("mean")
G["net_dm"] = G.net60 - G.groupby(["season", "team"]).net60.transform("mean")
summary["game_level_within_team_corr"] = round(
    G[["ad_dm", "net_dm"]].corr().iloc[0, 1], 3)
summary["game_age_diff_within_sd"] = round(G.ad_dm.std(), 2)
slope_game = np.polyfit(G.ad_dm, G.net_dm, 1)[0]
summary["game_level_slope_net60_per_sec"] = round(float(slope_game), 3)

# ------------------------------------------------- 5. controlled model
def design(df):
    zone = np.where(df.zone_age > 10, "stale", df.zone.fillna("stale"))
    X = np.column_stack([
        np.ones(len(df)),
        df.age_diff / 10,
        (zone == "O").astype(float),
        (zone == "D").astype(float),
        (zone == "stale").astype(float),
        df.score_diff.clip(-3, 3),
        (df.period == 2).astype(float),
        (df.period == 3).astype(float),
        df.att_diff_prior.clip(-3, 3),
        df.is_home,
        (df.since_own <= 10).astype(float),
    ])
    names = ["const", "age_diff_10s", "zone_O", "zone_D", "zone_stale",
             "score_diff", "period2", "period3", "att_diff_prior30",
             "is_home", "changed_last10s"]
    return X, names


X, names = design(P)
y_net60 = P.net20.values / 20 * 3600
beta, *_ = np.linalg.lstsq(X, y_net60, rcond=None)
resid = y_net60 - X @ beta
XtX_inv = np.linalg.inv(X.T @ X)
meat = X.T @ (X * (resid ** 2)[:, None])
se = np.sqrt(np.diag(XtX_inv @ meat @ XtX_inv))
summary["ols_net60"] = {n: {"coef": round(float(b), 3),
                            "se": round(float(s), 3)}
                        for n, b, s in zip(names, beta, se)}
# raw slope for comparison
raw = np.polyfit(P.age_diff / 10, y_net60, 1)[0]
summary["raw_slope_net60_per_10s"] = round(float(raw), 3)
controlled = beta[1]
summary["controlled_slope_net60_per_10s"] = round(float(controlled), 3)


def logit(X, y, iters=25):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(X @ b)))
        W = p * (1 - p)
        g = X.T @ (y - p)
        H = X.T @ (X * W[:, None])
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    cov = np.linalg.inv(H)
    return b, np.sqrt(np.diag(cov))


for label, y in [("gf20", P.gf20.values), ("ga20", P.ga20.values)]:
    b, s = logit(X, y.astype(float))
    summary[f"logit_{label}_age_diff_10s"] = {
        "coef": round(float(b[1]), 3), "se": round(float(s[1]), 3),
        "odds_ratio": round(float(np.exp(b[1])), 3)}

# pricing: goals per season for a 1-SD freshness edge
def goals_per_season(net60):
    return net60 * (FIVE_V_FIVE_MIN / 60) * 82


summary["pricing"] = {
    "controlled_net60_per_10s": round(float(controlled), 3),
    "team_season_sd_sec": summary["team_age_diff_sd"],
    "goals_season_per_team_sd_controlled": round(
        goals_per_season(controlled / 10 * tm.age_diff.std()), 1),
    "goals_season_per_game_sd_controlled": round(
        goals_per_season(controlled / 10 * G.ad_dm.std()), 1),
    "home_ice_goals_season_equiv": round(
        goals_per_season(summary["home_net60"]), 1),
}

# ------------------------------------------------- 6. goal context
g5 = go[go.sit == "1551"].copy()
g5["age_diff"] = g5.age_conceder - g5.age_scorer
summary["goals_5v5"] = int(len(g5))
summary["goal_median_age_diff"] = round(float(g5.age_diff.median()), 1)
summary["goal_share_scorer_fresher"] = round(float((g5.age_diff > 0).mean()), 3)
summary["goal_share_scorer_fresher10"] = round(float((g5.age_diff > 10).mean()), 3)
summary["panel_share_age_diff_pos"] = round(float((P.age_diff > 0).mean()), 3)
summary["goal_share_within20_scorer_change"] = round(
    float((g5.since_scorer_change <= 20).mean()), 3)
summary["goal_share_within20_conceder_change"] = round(
    float((g5.since_conceder_change <= 20).mean()), 3)
summary["panel_share_since_own_le20"] = round(
    float((P.since_own <= 20).mean()), 3)

with open(os.path.join(DATA, "summary.json"), "w") as f:
    json.dump(summary, f, indent=2, default=str)
print(json.dumps(summary, indent=2, default=str))
