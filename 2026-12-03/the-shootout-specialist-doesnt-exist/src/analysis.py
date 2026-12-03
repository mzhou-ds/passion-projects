"""Does the shootout specialist exist?

Tests, on 11 seasons of NHL shootout data (2015-16 .. 2025-26, incl. 2025-26 to date):
1. Shooter year-to-year persistence of conversion rate.
2. Split-half reliability: first half of a shooter's career vs second half.
3. Beta-binomial variance decomposition (season level AND career level):
   how much of the spread in conversion is real skill vs binomial noise.
4. Empirical-Bayes shrinkage leaderboard (career, min 30 attempts).
5. Goalie save% persistence + variance decomposition.
6. Team shootout win% persistence.
7. Monte-Carlo value: what a "specialist" shooter is worth in standings points.
8. Oilers check: current roster career numbers (McDavid / Draisaitl / RNH).

DATA QUIRK: the NHL stats API returns a phantom all-zero row alongside the real
row for many player-seasons. Dedupe: keep the row with the most season shots
(tie-break: most career shots) per (playerId, season).
"""
import json, os, urllib.request
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def dedupe(df, shot_col, career_col):
    d = df.sort_values([shot_col, career_col], ascending=False)
    return d.drop_duplicates(subset=["playerId", "_season"]).copy()

sk_raw = pd.DataFrame(json.load(open(os.path.join(ROOT, "data", "skater_shootout_2015_2026.json"))))
gl_raw = pd.DataFrame(json.load(open(os.path.join(ROOT, "data", "goalie_shootout_2015_2026.json"))))
sk = dedupe(sk_raw, "shootoutShots", "careerShootoutShots")
gl = dedupe(gl_raw, "shootoutShotsAgainst", "careerShootoutShotsAgainst")
sk["season"] = sk["_season"].str[:4].astype(int)
gl["season"] = gl["_season"].str[:4].astype(int)
sk["pct"] = sk["shootoutGoals"] / sk["shootoutShots"].replace(0, np.nan)
gl["svpct"] = gl["shootoutSaves"] / gl["shootoutShotsAgainst"].replace(0, np.nan)

S = {}
S["raw_rows_skater"] = int(len(sk_raw)); S["deduped_rows_skater"] = int(len(sk))
S["raw_rows_goalie"] = int(len(gl_raw)); S["deduped_rows_goalie"] = int(len(gl))

# ---- league baseline (deduped) ----------------------------------------------
tot_shots = int(sk["shootoutShots"].sum()); tot_goals = int(sk["shootoutGoals"].sum())
MU = tot_goals / tot_shots
S["league_shots"] = tot_shots; S["league_goals"] = tot_goals
S["league_shooting_pct"] = round(MU, 4)
S["seasons"] = sorted(sk["season"].unique().tolist())
S["skater_seasons_with_attempt"] = int((sk["shootoutShots"] > 0).sum())
S["median_attempts_per_shooter_season"] = float(sk.loc[sk["shootoutShots"] > 0, "shootoutShots"].median())
S["mean_attempts_per_shooter_season"] = round(float(sk.loc[sk["shootoutShots"] > 0, "shootoutShots"].mean()), 2)
S["max_attempts_one_shooter_season"] = int(sk["shootoutShots"].max())
S["shootout_games_per_season"] = round(float(((gl["shootoutWins"] + gl["shootoutLosses"]).groupby(gl["season"]).sum() / 2).mean()), 1)
S["shootout_games_per_team_season"] = round(float((gl["shootoutWins"] + gl["shootoutLosses"]).groupby([gl["teamAbbrevs"], gl["season"]]).sum().mean()), 2)

# ---- 1. shooter year-to-year persistence -------------------------------------
def yoy(df, id_col, val_col, n_col, min_n):
    d = df[df[n_col] >= min_n][[id_col, "season", val_col]].copy().rename(columns={val_col: "v"})
    p = d.merge(d, on=id_col, suffixes=("_t", "_t1"))
    return p[p["season_t1"] == p["season_t"] + 1]

for min_n in (3, 5):
    p = yoy(sk, "playerId", "pct", "shootoutShots", min_n)
    r, pv = stats.pearsonr(p["v_t"], p["v_t1"])
    rs, _ = stats.spearmanr(p["v_t"], p["v_t1"])
    S[f"shooter_yoy_min{min_n}"] = {"n_pairs": int(len(p)), "pearson_r": round(float(r), 3),
        "pearson_p": round(float(pv), 4), "spearman_r": round(float(rs), 3)}
    if min_n == 3:
        p.to_csv(os.path.join(OUT, "shooter_yoy_pairs.csv"), index=False)

# ---- 2. split-half reliability (career) --------------------------------------
# first-half seasons vs second-half seasons of each shooter's career
rows = []
for pid, g in sk[sk["shootoutShots"] > 0].sort_values("season").groupby("playerId"):
    if g["shootoutShots"].sum() >= 20 and len(g) >= 4:
        half = len(g) // 2
        a, b = g.iloc[:half], g.iloc[half:]
        rows.append({"playerId": pid, "name": g["skaterFullName"].iloc[0],
                     "n1": int(a["shootoutShots"].sum()), "g1": int(a["shootoutGoals"].sum()),
                     "n2": int(b["shootoutShots"].sum()), "g2": int(b["shootoutGoals"].sum())})
sh = pd.DataFrame(rows)
sh["p1"] = sh["g1"] / sh["n1"]; sh["p2"] = sh["g2"] / sh["n2"]
r, pv = stats.pearsonr(sh["p1"], sh["p2"])
S["split_half"] = {"n_shooters": int(len(sh)), "pearson_r": round(float(r), 3),
                   "pearson_p": round(float(pv), 4)}
sh.to_csv(os.path.join(OUT, "split_half_shooters.csv"), index=False)

# ---- 3. variance decomposition ----------------------------------------------
def var_decomp(df, n_col, g_col, min_n, label, pbar=None):
    d = df[df[n_col] >= min_n].copy()
    pbar = d[g_col].sum() / d[n_col].sum() if pbar is None else pbar
    p = d[g_col] / d[n_col]
    obs_var = float(p.var(ddof=1))
    binom_var = float(np.mean(pbar * (1 - pbar) / d[n_col]))
    true_var = max(obs_var - binom_var, 0.0)
    S[label] = {"n_rows": int(len(d)), "subset_p": round(float(pbar), 4),
                "observed_var": round(obs_var, 5), "binomial_var": round(binom_var, 5),
                "true_skill_var": round(true_var, 5),
                "true_skill_sd_pct_points": round(float(np.sqrt(true_var)) * 100, 2),
                "share_of_variance_that_is_skill": round(float(true_var / obs_var), 3) if obs_var else 0.0}
    return true_var

var_decomp(sk, "shootoutShots", "shootoutGoals", 5, "shooter_var_decomp_season_min5", pbar=MU)
var_decomp(sk, "shootoutShots", "shootoutGoals", 8, "shooter_var_decomp_season_min8", pbar=MU)

# career-level decomp: row with the MAX career total per player (career fields
# are all-time; a phantom zero-row in a player's latest season must not erase them)
latest = sk.loc[sk.groupby("playerId")["careerShootoutShots"].idxmax()]
car = latest[["skaterFullName", "teamAbbrevs", "careerShootoutShots", "careerShootoutGoals"]].copy()
car = car[car["careerShootoutShots"] >= 30].copy()
car["raw_pct"] = car["careerShootoutGoals"] / car["careerShootoutShots"]
car_pbar = car["careerShootoutGoals"].sum() / car["careerShootoutShots"].sum()
obs = float(car["raw_pct"].var(ddof=1))
binom = float(np.mean(car_pbar * (1 - car_pbar) / car["careerShootoutShots"]))
true_var_car = max(obs - binom, 0.0)
S["shooter_var_decomp_career_min30"] = {
    "n_players": int(len(car)), "subset_p": round(float(car_pbar), 4),
    "observed_var": round(obs, 5), "binomial_var": round(binom, 5),
    "true_skill_var": round(true_var_car, 5),
    "true_skill_sd_pct_points": round(float(np.sqrt(true_var_car)) * 100, 2),
    "share_of_variance_that_is_skill": round(float(true_var_car / obs), 3)}

# beta prior from career decomp (method of moments)
mu_c, var_c = car_pbar, true_var_car
k = mu_c * (1 - mu_c) / var_c - 1 if var_c > 0 else np.inf
ALPHA, BETA = mu_c * k, (1 - mu_c) * k
S["beta_prior"] = {"alpha": round(float(ALPHA), 2), "beta": round(float(BETA), 2)}
car["posterior_pct"] = (car["careerShootoutGoals"] + ALPHA) / (car["careerShootoutShots"] + ALPHA + BETA)
car = car.sort_values("posterior_pct", ascending=False)
car.to_csv(os.path.join(OUT, "career_shooters_shrunk.csv"), index=False)
S["career_shooters_min30"] = int(len(car))
S["career_raw_spread_top_bottom"] = [round(float(car["raw_pct"].max()), 3), round(float(car["raw_pct"].min()), 3)]
S["career_posterior_spread_top_bottom"] = [round(float(car["posterior_pct"].max()), 3), round(float(car["posterior_pct"].min()), 3)]
z = (car["raw_pct"] - MU) / np.sqrt(MU * (1 - MU) / car["careerShootoutShots"])
S["career_shooters_significant_at_95pct"] = int((np.abs(z) > 1.96).sum())
S["career_shooters_significant_above_avg"] = int((z > 1.96).sum())
S["top5_shrunk"] = car.head(5)[["skaterFullName", "careerShootoutShots", "careerShootoutGoals",
                                 "raw_pct", "posterior_pct"]].round(3).to_dict("records")
S["bottom5_shrunk"] = car.tail(5)[["skaterFullName", "careerShootoutShots", "careerShootoutGoals",
                                    "raw_pct", "posterior_pct"]].round(3).to_dict("records")
# famous names, wherever they rank
for nm in ("Connor McDavid", "Sidney Crosby", "Alex Ovechkin", "T.J. Oshie", "Frans Nielsen",
           "Patrick Kane", "Leon Draisaitl", "Auston Matthews", "Nikita Kucherov"):
    row = car[car["skaterFullName"] == nm]
    if len(row):
        r0 = row.iloc[0]
        S[f"famous_{nm.split()[-1].lower().replace('.','')}"] = {
            "shots": int(r0["careerShootoutShots"]), "goals": int(r0["careerShootoutGoals"]),
            "raw_pct": round(float(r0["raw_pct"]), 3), "posterior_pct": round(float(r0["posterior_pct"]), 3),
            "rank_of_%d" % len(car): int(car.index.get_loc(r0.name)) + 1 if False else int((car["posterior_pct"] > r0["posterior_pct"]).sum()) + 1}

# ---- 4. goalies --------------------------------------------------------------
for min_n in (10, 15):
    p = yoy(gl, "playerId", "svpct", "shootoutShotsAgainst", min_n)
    r, pv = stats.pearsonr(p["v_t"], p["v_t1"])
    rs, _ = stats.spearmanr(p["v_t"], p["v_t1"])
    S[f"goalie_yoy_min{min_n}"] = {"n_pairs": int(len(p)), "pearson_r": round(float(r), 3),
        "pearson_p": round(float(pv), 4), "spearman_r": round(float(rs), 3)}
    if min_n == 10:
        p.to_csv(os.path.join(OUT, "goalie_yoy_pairs.csv"), index=False)

var_decomp(gl, "shootoutShotsAgainst", "shootoutSaves", 15, "goalie_var_decomp_season_min15", pbar=1 - MU)
gl_latest = gl.loc[gl.groupby("playerId")["careerShootoutShotsAgainst"].idxmax()]
gcar = gl_latest[["goalieFullName", "teamAbbrevs", "careerShootoutShotsAgainst",
                  "careerShootoutSaves"]].copy()
gcar = gcar[gcar["careerShootoutShotsAgainst"] >= 50].copy()
gcar["raw_sv"] = gcar["careerShootoutSaves"] / gcar["careerShootoutShotsAgainst"]
gcar = gcar.sort_values("raw_sv", ascending=False)
gcar.to_csv(os.path.join(OUT, "career_goalies.csv"), index=False)
S["career_goalies_min50"] = int(len(gcar))
gz = (gcar["raw_sv"] - (1 - MU)) / np.sqrt(MU * (1 - MU) / gcar["careerShootoutShotsAgainst"])
S["career_goalies_significant_above_avg"] = int((gz > 1.96).sum())
S["career_goalies_significant_below_avg"] = int((gz < -1.96).sum())
S["top5_goalies"] = gcar.head(5)[["goalieFullName", "careerShootoutShotsAgainst",
                                   "careerShootoutSaves", "raw_sv"]].round(3).to_dict("records")
S["bottom3_goalies"] = gcar.tail(3)[["goalieFullName", "careerShootoutShotsAgainst",
                                      "careerShootoutSaves", "raw_sv"]].round(3).to_dict("records")

# ---- 5. team shootout win% persistence ---------------------------------------
gl["so_games"] = gl["shootoutWins"] + gl["shootoutLosses"]
team = gl.groupby(["teamAbbrevs", "season"]).agg(
    so_w=("shootoutWins", "sum"), so_l=("shootoutLosses", "sum"),
    so_games=("so_games", "sum")).reset_index()
team = team[team["so_games"] >= 5]
team["winpct"] = team["so_w"] / team["so_games"]
tp = team.merge(team, on="teamAbbrevs", suffixes=("_t", "_t1"))
tp = tp[tp["season_t1"] == tp["season_t"] + 1]
r, pv = stats.pearsonr(tp["winpct_t"], tp["winpct_t1"])
S["team_so_winpct_yoy"] = {"n_pairs": int(len(tp)), "pearson_r": round(float(r), 3),
                           "pearson_p": round(float(pv), 4)}
tp.to_csv(os.path.join(OUT, "team_yoy_pairs.csv"), index=False)

# ---- 6. Monte-Carlo value of a specialist ------------------------------------
def shootout_winprob(p_you, p_opp, n=300_000):
    """P(win a shootout) with 3 shooters at p_you vs opponents at p_opp.
    Full 3 rounds counted (early clinch doesn't change the winner), then
    sudden-death paired rounds."""
    you = rng.random((n, 3)) < p_you
    opp = rng.random((n, 3)) < p_opp
    y, o = you.sum(1), opp.sum(1)
    win = (y > o)
    idx = np.where(y == o)[0]
    tw = np.zeros(n, dtype=bool)
    while len(idx):
        a = rng.random(len(idx)) < p_you
        b = rng.random(len(idx)) < p_opp
        dec = a != b
        tw[idx[dec]] = a[dec]
        idx = idx[~dec]
    return float((win | tw).mean())

base = shootout_winprob(MU, MU)
S["sim_winprob_league_avg_shooters"] = round(base, 3)
vals = {}
for p in (0.35, 0.40, 0.45, 0.50, 0.55):
    w = shootout_winprob(p, MU)
    vals[str(p)] = {"winprob": round(w, 3),
                    "extra_points_per_shootout_game": round(w - base, 3),
                    "extra_points_per_season": round((w - base) * S["shootout_games_per_team_season"], 2)}
S["sim_specialist_value"] = vals
# sanity: analytic check for 3-round phase only (no sudden death) at p=.45
# (reported in README as a cross-check, not used in the headline)

# ---- 7. Oilers (current roster) ----------------------------------------------
try:
    req = urllib.request.Request("https://api-web.nhle.com/v1/roster/EDM/20252026",
                                 headers={"User-Agent": "Mozilla/5.0"})
    ros = json.load(urllib.request.urlopen(req, timeout=30))
    roster_ids = {p["id"] for grp in ("forwards", "defensemen", "goalies") for p in ros.get(grp, [])}
    S["oilers_roster_size"] = len(roster_ids)
except Exception as e:
    roster_ids = set()
    S["oilers_roster_error"] = str(e)
oil = latest[latest["playerId"].isin(roster_ids)][["skaterFullName", "careerShootoutShots",
      "careerShootoutGoals", "careerShootoutShootingPct"]]
oil = oil[oil["careerShootoutShots"] > 0].sort_values("careerShootoutShots", ascending=False)
oil.to_csv(os.path.join(OUT, "oilers_current_roster_shootout.csv"), index=False)
S["oilers_current_roster"] = oil.round(3).to_dict("records")

# season-by-season league shooting pct
S["league_pct_by_season"] = {int(se): round(g["shootoutGoals"].sum() / g["shootoutShots"].sum(), 3)
    for se, g in sk.groupby("season")}

with open(os.path.join(OUT, "summary.json"), "w") as f:
    json.dump(S, f, indent=2)
print(json.dumps(S, indent=2))
