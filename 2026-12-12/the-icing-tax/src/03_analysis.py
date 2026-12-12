"""The Icing Tax: what does an icing actually cost?

Core comparison: defensive-zone faceoffs at 5v5, split by what caused the
stoppage. After an icing the defending team cannot change (tired unit stays
on). After a goalie freeze / puck in netting / etc. it can. Same dot, same
zone -- the difference in the next 60 seconds is the price of the rule.

Steps:
  1. xG model (logistic, cross-fit by season) on unblocked attempts.
  2. Attach xG-for/against to every faceoff window.
  3. Headline tax: raw + regression-adjusted (score, period, clock, home,
     attacking & defending team fixed effects), game-clustered bootstrap.
  4. Mechanisms: faceoff win%, time to zone exit, repeat icing, hazard curve.
  5. When teams ice: rate by score state and clock (exposure-adjusted).
  6. Benchmarks: minor penalty, DZ giveaway, ordinary DZ faceoff.
  7. Team table: score-adjusted icing rate, tax paid per season.
Outputs: data/summary.json, data/team_table.csv, charts/*.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)
rng = np.random.default_rng(20261212)

plt.rcParams.update({
    "figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
    "axes.axisbelow": True,
})
INK, ACCENT, GREY = "#1a1a2e", "#c0392b", "#7f8c8d"

# ---------------------------------------------------------------- load
ev = pd.read_csv(os.path.join(DATA, "events.csv.gz"))
sh = pd.read_csv(os.path.join(DATA, "shots.csv.gz"))
win = pd.read_csv(os.path.join(DATA, "faceoff_windows.csv.gz"))
ic = pd.read_csv(os.path.join(DATA, "icings.csv.gz"))
tg = pd.read_csv(os.path.join(DATA, "team_game.csv"))
print(f"events {len(ev):,} shots {len(sh):,} windows {len(win):,} icings {len(ic):,}")

S = {}

# ---------------------------------------------------------------- xG model
def xg_features(df):
    types = ["wrist", "snap", "slap", "backhand", "tip-in", "deflected", "wrap-around", "bat", "poke", "between-legs", "cradle"]
    d = df["dist"].clip(1, 120).to_numpy(float)
    a = (df["angle"] / 90.0).to_numpy(float)
    behind = ((df["net_x"] - df["x"]) * np.sign(df["net_x"]) < 0).astype(float).to_numpy()
    cols = [np.ones(len(df)), np.log(d), d / 50.0, (d / 50.0) ** 2,
            a, a ** 2, np.log(d) * a, behind,
            df["rebound"].astype(float).to_numpy(), df["rush"].astype(float).to_numpy(),
            (df["skaters_for"] - df["skaters_against"]).astype(float).to_numpy()]
    for t in types[1:]:
        cols.append((df["shot_type"] == t).astype(float).to_numpy())
    return np.column_stack(cols)


def fit_logistic(X, y, l2=1e-4, iters=60):
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        W = p * (1 - p)
        grad = X.T @ (y - p) - l2 * beta
        H = (X.T * W) @ X + l2 * np.eye(X.shape[1])
        step = np.linalg.solve(H, grad)
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return beta


train_mask = (sh["goalie_in"] == 1) & sh["dist"].notna()
sh["xg"] = np.nan
for season in sorted(sh["season"].unique()):
    tr = train_mask & (sh["season"] != season)
    te = train_mask & (sh["season"] == season)
    beta = fit_logistic(xg_features(sh[tr]), sh.loc[tr, "is_goal"].to_numpy(float))
    sh.loc[te, "xg"] = 1 / (1 + np.exp(-xg_features(sh[te]) @ beta))
# empty-net shots: xG not meaningful; leave NaN, excluded from window sums
cal = sh[train_mask].groupby(pd.cut(sh.loc[train_mask, "xg"], [0, .02, .05, .1, .2, .4, 1]))[["xg", "is_goal"]].mean()
print("xG calibration (pred vs actual):\n", cal)
S["xg_shots"] = int(train_mask.sum())
S["xg_goal_rate"] = float(sh.loc[train_mask, "is_goal"].mean())
S["xg_mean_pred"] = float(sh.loc[train_mask, "xg"].mean())

# ------------------------------------------------- attach xG to windows
# Full-window attribution: every shot in (t0, t0+W] counts toward the window,
# even if play stopped and restarted inside the window. (Truncating at the
# next faceoff censors freeze windows faster than icing windows, because the
# puck leaves the zone sooner after a freeze -- differential censoring bias.)
shw = sh[sh["xg"].notna()].copy()


def window_xg(win_df, shots, width, pre=False):
    """Sum shot xG by team in (t0, t0+width] (or [t0-width, t0) if pre)."""
    out_for = np.zeros(len(win_df))
    out_against = np.zeros(len(win_df))
    win_df = win_df.reset_index(drop=True)
    shots_by_game = {g: s for g, s in shots.groupby("game_id")}
    for g, idx in win_df.groupby("game_id").groups.items():
        s = shots_by_game.get(g)
        if s is None or not len(s):
            continue
        s = s.sort_values("clock")
        clocks = s["clock"].to_numpy(float)
        teams = s["team_id"].to_numpy()
        xg = s["xg"].to_numpy(float)
        # cumsum per team
        team_cum = {}
        for t in np.unique(teams):
            m = teams == t
            team_cum[t] = (clocks[m], np.concatenate([[0], np.cumsum(xg[m])]))
        t0 = win_df.loc[idx, "clock"].to_numpy(float)
        per = win_df.loc[idx, "period"].to_numpy()
        # period boundaries: clip window to same period
        lo_bound = (per - 1) * 1200
        hi_bound = per * 1200
        if pre:
            lo, hi = np.maximum(t0 - width, lo_bound), t0
        else:
            lo, hi = t0, np.minimum(t0 + width, hi_bound)
        for col, team_col in [(out_against, "att_id"), (out_for, "def_id")]:
            tids = win_df.loc[idx, team_col].to_numpy()
            vals = np.zeros(len(idx))
            for t in np.unique(tids[~pd.isna(tids)]):
                if t not in team_cum:
                    continue
                c, cum = team_cum[t]
                m = tids == t
                right = np.searchsorted(c, hi[m], side="right" if not pre else "left")
                left = np.searchsorted(c, lo[m], side="right" if not pre else "left")
                vals[m] = cum[right] - cum[left]
            col[np.array(list(idx))] = vals
    return out_for, out_against


for width in (30, 60):
    f, a = window_xg(win, shw, width)
    win[f"xg_for_{width}"] = f
    win[f"xg_against_{width}"] = a
    win[f"xg_net_against_{width}"] = a - f
f, a = window_xg(win, shw, 60, pre=True)
win["pre_xg_for"] = f
win["pre_xg_against"] = a
win["pre_xg_net_against"] = a - f
win["xg_against"] = win["xg_against_60"]
win["xg_for"] = win["xg_for_60"]
win["xg_net_against"] = win["xg_net_against_60"]

# ------------------------------------------------- headline sample: 5v5 DZ faceoffs
dz = win[(win["zone"] == "end") & (win["skaters_def"] == 5) & (win["skaters_att"] == 5)
         & (win["goalie_def_in"] == 1) & (win["goalie_att_in"] == 1)].copy()
dz["ctx_group"] = np.where(dz["context"] == "icing", "icing",
                    np.where(dz["context"].isin(["goalie-stopped-after-sog", "puck-frozen"]),
                             "goalie freeze", "other stoppage"))
print("\n5v5 DZ faceoffs by context:\n", dz["context"].value_counts())
print(dz.groupby("ctx_group").size())
S["n_icing_5v5"] = int((dz["ctx_group"] == "icing").sum())
S["n_freeze_5v5"] = int((dz["ctx_group"] == "goalie freeze").sum())
S["n_other_5v5"] = int((dz["ctx_group"] == "other stoppage").sum())
S["n_icings_total"] = int(len(ic))
S["games"] = int(ev["game_id"].nunique())
S["icings_per_game"] = float(len(ic) / S["games"])

g = dz.groupby("ctx_group").agg(
    n=("xg_against", "size"), xg_against=("xg_against", "mean"),
    xg_for=("xg_for", "mean"), xg_net=("xg_net_against", "mean"),
    xg_net_30=("xg_net_against_30", "mean"), pre_xg_net=("pre_xg_net_against", "mean"),
    att_against=("att_against", "mean"), att_for=("att_for", "mean"),
    goals_against=("goals_against", "mean"), goals_for=("goals_for", "mean"),
    fo_win=("def_won_faceoff", "mean"), exit_med=("exit_sec", "median"),
    repeat_icing=("repeat_icing", "mean"))
print("\nRaw 60s window outcomes by context:\n", g.round(4))
for name in g.index:
    for col in g.columns:
        S[f"raw_{name.replace(' ', '_')}_{col}"] = float(g.loc[name, col])


def ols(X, y):
    return np.linalg.solve(X.T @ X + 1e-8 * np.eye(X.shape[1]), X.T @ y)


def design(df, outcome_ctx=True):
    cols = [np.ones(len(df))]
    names = ["const"]
    if outcome_ctx:
        cols.append((df["ctx_group"] == "icing").astype(float).to_numpy()); names.append("icing")
        cols.append((df["ctx_group"] == "other stoppage").astype(float).to_numpy()); names.append("other")
    cols.append(df["score_diff_def"].clip(-3, 3).to_numpy(float)); names.append("score_diff")
    cols.append((df["period"] == 2).astype(float).to_numpy()); names.append("period2")
    cols.append((df["period"] == 3).astype(float).to_numpy()); names.append("period3")
    cols.append((df["clock"] % 1200 / 1200).to_numpy(float)); names.append("clock_frac")
    cols.append(df["def_is_home"].astype(float).to_numpy()); names.append("def_home")
    for col in ["def_ab", "att_ab"]:
        for team in sorted(df[col].unique())[1:]:
            cols.append((df[col] == team).astype(float).to_numpy()); names.append(f"{col}_{team}")
    return np.column_stack(cols), names


def cluster_bootstrap(df, ycol, n_boot=500):
    """Game-clustered bootstrap via per-game X'X / X'y sufficient statistics."""
    X, names = design(df)
    y = df[ycol].to_numpy(float)
    games = df["game_id"].to_numpy()
    uniq, inv = np.unique(games, return_inverse=True)
    k = X.shape[1]
    XtX_blocks = np.zeros((len(uniq), k, k))
    Xty_blocks = np.zeros((len(uniq), k))
    for gi in range(len(uniq)):
        idx = inv == gi
        XtX_blocks[gi] = X[idx].T @ X[idx]
        Xty_blocks[gi] = X[idx].T @ y[idx]
    beta = np.linalg.solve(XtX_blocks.sum(0) + 1e-8 * np.eye(k), Xty_blocks.sum(0))
    samples = {n: [] for n in ["icing", "other"]}
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        b = np.linalg.solve(XtX_blocks[pick].sum(0) + 1e-8 * np.eye(k),
                            Xty_blocks[pick].sum(0))
        for n in samples:
            samples[n].append(b[names.index(n)])
    out = {}
    for n in samples:
        arr = np.array(samples[n])
        out[n] = {"coef": float(beta[names.index(n)]),
                  "ci_lo": float(np.percentile(arr, 2.5)),
                  "ci_hi": float(np.percentile(arr, 97.5))}
    return out


for outcome in ["xg_against_60", "xg_for_60", "xg_net_against_60", "xg_net_against_30",
                "goals_against", "goals_for", "att_against", "att_for", "def_won_faceoff",
                "pre_xg_net_against"]:
    res = cluster_bootstrap(dz, outcome, n_boot=500)
    print(f"\nAdjusted {outcome}: icing vs goalie-freeze {res['icing']}, other {res['other']}")
    S[f"adj_{outcome}_icing"] = res["icing"]
    S[f"adj_{outcome}_other"] = res["other"]

# robustness: control for pre-window pressure; season splits; exclude last 5 min
def ols_coef(df, extra_cols=()):
    X, names = design(df)
    if extra_cols:
        X = np.column_stack([X] + [df[c].to_numpy(float) for c in extra_cols])
        names = names + list(extra_cols)
    beta = ols(X, df["xg_net_against_60"].to_numpy(float))
    return float(beta[names.index("icing")])

S["robust_tax_control_pre"] = ols_coef(dz, ["pre_xg_net_against"])
S["robust_tax_20232024"] = ols_coef(dz[dz["season"] == 20232024])
S["robust_tax_20242025"] = ols_coef(dz[dz["season"] == 20242025])
S["robust_tax_excl_last5"] = ols_coef(dz[dz["clock"] < 3300])
S["robust_tax_30s_raw_diff"] = float(
    dz.loc[dz["ctx_group"] == "icing", "xg_net_against_30"].mean()
    - dz.loc[dz["ctx_group"] == "goalie freeze", "xg_net_against_30"].mean())
print("Robustness:", {k: round(v, 4) for k, v in S.items() if k.startswith("robust")})

tax = S["adj_xg_net_against_60_icing"]["coef"]       # net xG cost per icing vs freeze
tax_gross = S["adj_xg_against_60_icing"]["coef"]
S["tax_net_xg"] = tax
S["tax_gross_xg"] = tax_gross
# per team-season accounting: icings per team per season (all strengths)
ic_per_team_season = len(ic) / 32 / 2
S["icings_per_team_season"] = float(ic_per_team_season)
S["tax_xg_per_team_season"] = float(ic_per_team_season * tax)
S["tax_wins_per_team_season"] = float(ic_per_team_season * tax / 6.0)  # ~6 goals = 1 win

# tax split by faceoff result + by period / home / score state (raw diffs vs freeze)
for label, sub in [("won_fo", dz[dz["def_won_faceoff"] == 1]),
                   ("lost_fo", dz[dz["def_won_faceoff"] == 0]),
                   ("period2", dz[dz["period"] == 2]),
                   ("period13", dz[dz["period"] != 2]),
                   ("def_home", dz[dz["def_is_home"] == True]),   # noqa: E712
                   ("def_away", dz[dz["def_is_home"] == False]),  # noqa: E712
                   ("leading", dz[dz["score_diff_def"] > 0]),
                   ("tied", dz[dz["score_diff_def"] == 0]),
                   ("trailing", dz[dz["score_diff_def"] < 0])]:
    m = sub.groupby("ctx_group")["xg_net_against"].mean()
    if "icing" in m and "goalie freeze" in m:
        S[f"tax_raw_{label}"] = float(m["icing"] - m["goalie freeze"])
        S[f"n_icing_{label}"] = int((sub["ctx_group"] == "icing").sum())
print("\nRaw net-xG tax splits:", {k: round(v, 4) for k, v in S.items() if k.startswith("tax_raw")})

# ------------------------------------------------- hazard curve
# Segment hazard: attempts against per minute while the post-faceoff segment
# is still alive (until next stoppage or 60s), denominator = windows at risk.
att = ev[ev["type"].isin(["shot-on-goal", "missed-shot", "blocked-shot", "goal"]) & (ev["period"] <= 3)]
dz_seg = dz.copy()
dz_seg["seg_len"] = dz_seg["next_stop_sec"].fillna(60).clip(upper=60)
pairs = dz_seg[["game_id", "period", "clock", "ctx_group", "att_id", "seg_len"]].merge(
    att[["game_id", "period", "clock", "team_id"]], on=["game_id", "period"],
    suffixes=("_f", "_a"))
pairs["gap"] = pairs["clock_a"] - pairs["clock_f"]
pairs = pairs[(pairs["gap"] > 0) & (pairs["gap"] <= pairs["seg_len"])
              & (pairs["team_id"] == pairs["att_id"])]
bins = np.arange(0, 65, 5)
pairs["bin"] = pd.cut(pairs["gap"], bins, labels=bins[:-1])
haz_counts = pairs.groupby(["ctx_group", "bin"], observed=True).size().unstack(0)
at_risk = pd.DataFrame({
    ctx: [(dz_seg.loc[dz_seg["ctx_group"] == ctx, "seg_len"] > b).sum() for b in bins[:-1]]
    for ctx in haz_counts.columns}, index=bins[:-1])
haz_rate = haz_counts / at_risk * 12
print("\nSegment attempt rate against (per min) by seconds since faceoff:\n", haz_rate.round(3))

# shot quality vs conversion in window (full attribution pairs, unblocked)
sh_pairs = dz[["game_id", "period", "clock", "ctx_group", "att_id", "def_id"]].merge(
    shw[["game_id", "period", "clock", "team_id", "xg", "is_goal"]],
    on=["game_id", "period"], suffixes=("_f", "_s"))
sh_pairs["gap"] = sh_pairs["clock_s"] - sh_pairs["clock_f"]
sh_pairs = sh_pairs[(sh_pairs["gap"] > 0) & (sh_pairs["gap"] <= 60)]
for side, col in [("against", "att_id"), ("for", "def_id")]:
    sub = sh_pairs[sh_pairs["team_id"] == sh_pairs[col]]
    agg = sub.groupby("ctx_group").agg(shots=("xg", "size"), mean_xg=("xg", "mean"),
                                       goal_rate=("is_goal", "mean"))
    print(f"\nWindow shots {side}: mean xG vs actual goal rate:\n", agg.round(4))
    for ctx in agg.index:
        S[f"shot_{side}_{ctx.replace(' ', '_')}_mean_xg"] = float(agg.loc[ctx, "mean_xg"])
        S[f"shot_{side}_{ctx.replace(' ', '_')}_goal_rate"] = float(agg.loc[ctx, "goal_rate"])

# ------------------------------------------------- when teams ice
# exposure minutes by score state from team_game; icings by state (all strengths)
exp = tg.groupby("season")[["min_lead", "min_tied", "min_trail", "min_lead1_last5"]].sum()
cnt = tg.groupby("season")[["icings_lead", "icings_tied", "icings_trail", "icings_lead1_last5"]].sum()
rates = {}
for state in ["lead", "tied", "trail"]:
    rates[state] = float(cnt[f"icings_{state}"].sum() / exp[f"min_{state}"].sum() * 60)
rates["lead1_last5"] = float(cnt["icings_lead1_last5"].sum() / exp["min_lead1_last5"].sum() * 60)
S["icing_rate_per60"] = rates
print("\nIcing rate per 60 min by score state:", {k: round(v, 2) for k, v in rates.items()})

# finer: score diff x clock bucket from icings + exposure segments rebuilt from events
ic2 = ic.dropna(subset=["score_diff_def"]).copy()
ic2["clock_bucket"] = pd.cut(ic2["clock"], [0, 1200, 2400, 3000, 3300, 3600],
                             labels=["P1", "P2", "P3 0-10", "P3 10-15", "P3 last 5"])
ic2["diff_bucket"] = pd.cut(ic2["score_diff_def"], [-9, -1.5, -0.5, 0.5, 1.5, 9],
                            labels=["down 2+", "down 1", "tied", "up 1", "up 2+"])
print("\nIcing counts by score diff x clock:\n",
      pd.crosstab(ic2["diff_bucket"], ic2["clock_bucket"]))

# late-game protect-the-lead windows (5v5, def up 1, last 5 min; and up 1 last 10)
for label, sub in [("lead1_last5", dz[(dz["score_diff_def"] == 1) & (dz["clock"] >= 3300)]),
                   ("lead1_last10", dz[(dz["score_diff_def"] == 1) & (dz["clock"] >= 3000)]),
                   ("lead_any_last5", dz[(dz["score_diff_def"] > 0) & (dz["clock"] >= 3300)])]:
    m = sub.groupby("ctx_group").agg(n=("xg_net_against", "size"),
                                     xg_net=("xg_net_against", "mean"),
                                     goals_against=("goals_against", "mean"),
                                     exit_med=("exit_sec", "median"))
    print(f"\n{label}:\n", m.round(4))
    for ctx in m.index:
        S[f"{label}_{ctx.replace(' ', '_')}_n"] = int(m.loc[ctx, "n"])
        S[f"{label}_{ctx.replace(' ', '_')}_xg_net"] = float(m.loc[ctx, "xg_net"])
        S[f"{label}_{ctx.replace(' ', '_')}_goals_against"] = float(m.loc[ctx, "goals_against"])
        S[f"{label}_{ctx.replace(' ', '_')}_exit_med"] = float(m.loc[ctx, "exit_med"])

# ------------------------------------------------- benchmarks
# minor penalty: xG per 2 minutes of 5v4 (shots) over 5v4 exposure minutes
seg = ev[ev["period"] <= 3].sort_values(["game_id", "clock"]).copy()
seg["next_clock"] = seg.groupby("game_id")["clock"].shift(-1)
seg["dur"] = (seg["next_clock"] - seg["clock"]).clip(0, 300)
seg_54 = seg[((seg["home_skaters"] == 5) & (seg["away_skaters"] == 4)) |
             ((seg["home_skaters"] == 4) & (seg["away_skaters"] == 5))]
min_54 = seg_54["dur"].sum() / 60
xg_54 = sh[(sh["skaters_for"] == 5) & (sh["skaters_against"] == 4)]["xg"].sum()
S["benchmark_minor_penalty_xg"] = float(xg_54 / min_54 * 2)
# net of shorthanded xG the other way
xg_sh = sh[(sh["skaters_for"] == 4) & (sh["skaters_against"] == 5)]["xg"].sum()
S["benchmark_minor_penalty_net_xg"] = float((xg_54 - xg_sh) / min_54 * 2)

# DZ giveaway: xG against in next 60s (attribute shots to most recent DZ giveaway)
gv = ev[(ev["type"] == "giveaway") & (ev["zone"] == "D") & (ev["period"] <= 3)].copy()
gv = gv.sort_values("clock").reset_index(drop=True)
gv["gv_idx"] = gv.index
sh_gv = pd.merge_asof(shw.sort_values("clock"),
                      gv[["game_id", "period", "clock", "gv_idx", "team_id"]].rename(columns={"team_id": "gv_team"}),
                      on="clock", by=["game_id", "period"], direction="backward")
gv_clock = gv.set_index("gv_idx")["clock"]
sh_gv["gap"] = sh_gv["clock"] - sh_gv["gv_idx"].map(gv_clock)
sh_gv = sh_gv[(sh_gv["gap"] > 0) & (sh_gv["gap"] <= 60)]
gv_xg = sh_gv[sh_gv["team_id"] != sh_gv["gv_team"]].groupby("gv_idx")["xg"].sum()
S["benchmark_dz_giveaway_xg60"] = float(gv_xg.reindex(gv.index).fillna(0).mean())
S["benchmark_dz_giveaway_n"] = int(len(gv))
print("\nBenchmarks:", {k: round(v, 4) for k, v in S.items() if k.startswith("benchmark")})

# ------------------------------------------------- team table
league_rate = {s: rates[s] / 60 for s in ["lead", "tied", "trail"]}  # per minute
tg["expected_icings"] = (tg["min_lead"] * league_rate["lead"] +
                         tg["min_tied"] * league_rate["tied"] +
                         tg["min_trail"] * league_rate["trail"])
team = tg.groupby(["season", "team_ab"]).agg(
    games=("game_id", "count"), points=("points", "sum"),
    icings=("icings", "sum"), expected=("expected_icings", "sum"),
    icings_lead1_last5=("icings_lead1_last5", "sum"),
    min_lead1_last5=("min_lead1_last5", "sum")).reset_index()
team["icing_ratio"] = team["icings"] / team["expected"]  # score-adjusted style
team["tax_xg_season"] = team["icings"] * tax
team["points_pct"] = team["points"] / (team["games"] * 2)
# team xG share from shots
sh_team = sh[sh["xg"].notna()].copy()
sh_team["team_ab"] = np.where(sh_team["shooter_is_home"], sh_team["home_ab"], sh_team["away_ab"])
xg_for = sh_team.groupby(["season", "team_ab"])["xg"].sum().rename("xg_for")
xg_against = sh_team.copy()
xg_against["team_ab"] = np.where(xg_against["shooter_is_home"], xg_against["away_ab"], xg_against["home_ab"])
xg_against = xg_against.groupby(["season", "team_ab"])["xg"].sum().rename("xg_against")
team = team.merge(xg_for, on=["season", "team_ab"]).merge(xg_against, on=["season", "team_ab"])
team["xg_share"] = team["xg_for"] / (team["xg_for"] + team["xg_against"])
team.to_csv(os.path.join(DATA, "team_table.csv"), index=False)
print("\nTeam icing ratio extremes:\n",
      team.sort_values("icing_ratio").head(5)[["season", "team_ab", "icings", "icing_ratio", "points_pct"]].to_string(index=False))
print(team.sort_values("icing_ratio").tail(5)[["season", "team_ab", "icings", "icing_ratio", "points_pct"]].to_string(index=False))
edm = team[team["team_ab"] == "EDM"]
print("\nEDM:\n", edm.to_string(index=False))
S["corr_icing_ratio_points"] = float(team["icing_ratio"].corr(team["points_pct"]))
S["corr_icing_ratio_xgshare"] = float(team["icing_ratio"].corr(team["xg_share"]))
for _, r in edm.iterrows():
    S[f"edm_{int(r['season'])}"] = {k: float(r[k]) for k in
                                    ["icings", "icing_ratio", "tax_xg_season", "points_pct", "xg_share"]}
S["team_ratio_min"] = team.loc[team["icing_ratio"].idxmin(), ["season", "team_ab", "icing_ratio"]].to_dict()
S["team_ratio_max"] = team.loc[team["icing_ratio"].idxmax(), ["season", "team_ab", "icing_ratio"]].to_dict()
for k in ["team_ratio_min", "team_ratio_max"]:
    S[k] = {kk: (float(vv) if kk != "team_ab" else vv) for kk, vv in S[k].items()}

# repeat-icing spiral: P(another icing in window | icing) vs freeze
S["repeat_icing_after_icing"] = float(g.loc["icing", "repeat_icing"])
S["repeat_icing_after_freeze"] = float(g.loc["goalie freeze", "repeat_icing"])

with open(os.path.join(DATA, "summary.json"), "w") as f:
    json.dump(S, f, indent=2, default=str)
print("\nsummary.json written")

# ------------------------------------------------- charts
# 1. context bars with bootstrap CI on raw means (resample windows within group)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
order = ["goalie freeze", "other stoppage", "icing"]
labels = ["Goalie freeze\n(can change)", "Other stoppage\n(can change)", "Icing\n(no change)"]
vals, los, his = [], [], []
for ctx in order:
    v = dz.loc[dz["ctx_group"] == ctx, "xg_net_against"].to_numpy()
    boot = [rng.choice(v, len(v)).mean() for _ in range(1000)]
    vals.append(v.mean()); los.append(v.mean() - np.percentile(boot, 2.5)); his.append(np.percentile(boot, 97.5) - v.mean())
colors = [GREY, "#b0b7ba", ACCENT]
ax.bar(labels, vals, yerr=[los, his], color=colors, capsize=4, width=0.55)
for i, v in enumerate(vals):
    ax.text(i, v + his[i] + 0.004, f"{v:.3f}", ha="center", fontweight="bold")
ax.set_ylabel("Net xG against, 60s after DZ faceoff (5v5)")
ax.set_title("Same dot, same zone. The no-change rule is the only difference.",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "01_context_bars.png")); plt.close(fig)

# 2. hazard curve
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for ctx, color in [("icing", ACCENT), ("goalie freeze", GREY)]:
    ax.plot(haz_rate.index.astype(int) + 2.5, haz_rate[ctx], marker="o", ms=3,
            color=color, label=ctx)
ax.set_xlabel("Seconds since defensive-zone faceoff")
ax.set_ylabel("Shot attempts against per minute")
ax.set_title("The tax is front-loaded: the first 15 seconds do the damage",
             loc="left", fontweight="bold", color=INK)
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "02_hazard.png")); plt.close(fig)

# 3. icing rate by score state
fig, ax = plt.subplots(figsize=(7.5, 4.2))
states = ["trail", "tied", "lead", "lead1_last5"]
labels3 = ["Trailing", "Tied", "Leading", "Up 1, last 5 min"]
vals3 = [rates[s] for s in states]
ax.bar(labels3, vals3, color=[GREY, GREY, "#e67e22", ACCENT], width=0.55)
for i, v in enumerate(vals3):
    ax.text(i, v + 0.15, f"{v:.1f}", ha="center", fontweight="bold")
ax.set_ylabel("Icings per 60 minutes in that state")
ax.set_title("Teams ice most exactly when the tax hurts most",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "03_icing_rate_by_state.png")); plt.close(fig)

# 4. team lollipop (2024-25), Oilers highlighted
t25 = team[team["season"] == 20242025].sort_values("icing_ratio")
fig, ax = plt.subplots(figsize=(7.5, 8))
colors4 = [ACCENT if ab == "EDM" else GREY for ab in t25["team_ab"]]
ax.hlines(t25["team_ab"], 1, t25["icing_ratio"], color=colors4, alpha=0.7)
ax.plot(t25["icing_ratio"], t25["team_ab"], "o", color=INK, ms=4)
ax.axvline(1, color=INK, lw=0.8)
ax.set_xlabel("Icings vs expected given score-state exposure (2024-25)")
ax.set_title("Icing is a style, and styles differ by 40%",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "04_team_icing_style.png")); plt.close(fig)

# 5. benchmarks
fig, ax = plt.subplots(figsize=(7.5, 4.2))
bench_labels = ["Icing tax\n(vs freeze)", "Ordinary DZ faceoff\n(net xG, 60s)", "DZ giveaway\n(xG against, 60s)",
                "Minor penalty\n(net xG, 2 min)"]
bench_vals = [tax, float(g.loc["goalie freeze", "xg_net"]),
              S["benchmark_dz_giveaway_xg60"], S["benchmark_minor_penalty_net_xg"]]
ax.bar(bench_labels, bench_vals, color=[ACCENT, GREY, "#e67e22", INK], width=0.55)
for i, v in enumerate(bench_vals):
    ax.text(i, v + 0.02, f"{v:.3f}", ha="center", fontweight="bold")
ax.set_ylabel("Expected goals")
ax.set_title("Pricing the icing against plays coaches actually fear",
             loc="left", fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(CHARTS, "05_benchmarks.png")); plt.close(fig)

print("charts written")
