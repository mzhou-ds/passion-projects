#!/usr/bin/env python3
"""Analysis for 'HYROX is not the same race twice'.

1. Venue effects per component, identified from repeat athletes: for every
   pair of races by the same athlete, the log-time difference is regressed
   on race-pair dummies plus a fitness-drift term (months between races).
   The athlete is their own control, so field strength cannot contaminate
   the venue estimates. Cluster bootstrap by athlete for uncertainty.
2. Shapley variance decomposition of finish time (share_i = Cov(x_i,total)
   / Var(total), exact for a sum), within race-sex cells.
3. Age and sex profiles by station, normalised within race-sex cells.
4. First-to-second-race improvement, venue-adjusted.
"""
import itertools
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
CHARTS = os.path.join(HERE, "..", "charts")
os.makedirs(CHARTS, exist_ok=True)

STATIONS = ["ski", "sled_push", "sled_pull", "burpee", "row",
            "farmers", "lunges", "wall_balls"]
COMPONENTS = ["run_total"] + STATIONS + ["roxzone"]
ALL_COMPS = COMPONENTS + ["run_rox", "total"]
LABELS = {"run_total": "Runs (8 km)", "ski": "SkiErg", "sled_push": "Sled push",
          "sled_pull": "Sled pull", "burpee": "Burpee broad jump",
          "row": "Row", "farmers": "Farmers carry", "lunges": "Sandbag lunges",
          "wall_balls": "Wall balls", "roxzone": "Roxzone", "total": "Total",
          "run_rox": "Runs + Roxzone"}
RACE_LABELS = {"boston": "Boston", "toronto": "Toronto", "atlanta": "Atlanta",
               "chicago": "Chicago", "phoenix": "Phoenix",
               "washington_dc": "Washington DC", "houston": "Houston",
               "miami": "Miami", "ottawa": "Ottawa"}
AGES = ["16-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
        "55-59", "60-64", "65-69", "70-74"]
rng = np.random.default_rng(20270101)

plt.rcParams.update({"figure.dpi": 150, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})


def load():
    df = pd.read_csv(os.path.join(DATA, "hyrox_na_season8_open.csv.gz"),
                     parse_dates=["date"])
    n0 = len(df)
    df = df.dropna(subset=COMPONENTS + ["total"])
    df = df[(df.total.between(2700, 10800)) & (df.roxzone.between(60, 1500))]
    df["run_rox"] = df.run_total + df.roxzone
    for c in COMPONENTS:
        df = df[df[c] > 20]
    print(f"clean rows {len(df)} of {n0}")
    return df


# ---------------------------------------------------------------- venue FE
def venue_effects(df, sex, comp, n_boot=300):
    """Pairwise-difference FE: log time ~ athlete + race + drift*months."""
    sub = df[df.sex == sex].copy()
    races = sorted(sub.race.unique(), key=lambda r: sub[sub.race == r].date.min())
    ridx = {r: i for i, r in enumerate(races)}
    pairs = []  # athlete, race_a, race_b, dlog, months
    for ath, g in sub.groupby("athlete"):
        if len(g) < 2:
            continue
        g = g.sort_values("date")
        g = g.assign(order=range(1, len(g) + 1))
        for (_, a), (_, b) in itertools.combinations(g.iterrows(), 2):
            if a.race == b.race:
                continue
            # experience gain: 1->2 is the big step, later steps smaller
            exp_gain = (np.log(b.order) - np.log(a.order))
            pairs.append((ath, a.race, b.race,
                          np.log(b[comp]) - np.log(a[comp]),
                          (b.date - a.date).days / 30.44, exp_gain))
    P = pd.DataFrame(pairs, columns=["athlete", "ra", "rb", "y", "months", "exp"])
    if len(P) < 100:
        return None

    def design(P):
        X = np.zeros((len(P), len(races)))  # race effects (sum-to-zero later)
        for i, (ra, rb) in enumerate(zip(P.ra, P.rb)):
            X[i, ridx[rb]] += 1
            X[i, ridx[ra]] -= 1
        return np.column_stack([X, P.exp.values])

    # sum-zero contrast basis for race effects (honest SEs for every venue).
    # Note: months-between-races is NOT included: each race has one date, so
    # calendar drift is perfectly collinear with venue and cannot be split
    # from it. Experience (race order) varies by athlete and is identified.
    Cmat = np.eye(len(races)) - 1.0 / len(races)
    basis, _ = np.linalg.qr(Cmat[:, :-1])

    def fit(P):
        X, y = design(P), P.y.values
        Z = np.column_stack([X[:, :len(races)] @ basis, X[:, len(races):]])
        beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
        return basis @ beta[:len(races) - 1], 0.0, beta[-1]

    eff, drift, exp_effect = fit(P)
    # cluster bootstrap by athlete
    athletes = P.athlete.unique()
    by_ath = {a: P[P.athlete == a] for a in athletes}
    boots = []
    for _ in range(n_boot):
        sample = rng.choice(athletes, size=len(athletes), replace=True)
        Pb = pd.concat([by_ath[a] for a in sample], ignore_index=True)
        try:
            boots.append(fit(Pb)[0])
        except np.linalg.LinAlgError:
            pass
    boots = np.array(boots)
    link_counts = {r: int(((P.ra == r) | (P.rb == r)).sum()) for r in races}
    return {"races": races, "effect": eff, "drift_per_month": drift,
            "exp_effect_log_order": float(exp_effect),
            "link_counts": link_counts,
            "n_pairs": len(P), "n_athletes": len(athletes),
            "se": boots.std(axis=0),
            "sd": float(eff.std(ddof=1)),
            "sd_boot": boots.std(axis=1, ddof=1),
            "range": float(eff.max() - eff.min()),
            "boots": boots}


# ------------------------------------------------------------------- charts
def chart_venue_total(res, medians):
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    for sex, color, dy in [("M", "#1f6f8b", 0.18), ("W", "#c75146", -0.18)]:
        r = res[(sex, "total")]
        secs = (np.exp(r["effect"]) - 1) * medians[sex]
        se = r["se"] * medians[sex]
        y = np.arange(len(r["races"])) + dy
        ax.errorbar(secs, y, xerr=1.96 * se, fmt="o", color=color,
                    ecolor=color, alpha=.85, capsize=3,
                    label="Men" if sex == "M" else "Women")
    ax.set_yticks(range(len(r["races"])))
    ax.set_yticklabels([RACE_LABELS[x] for x in r["races"]])
    ax.axvline(0, color="grey", lw=.8)
    ax.set_xlabel("Venue effect on finish time, seconds vs average venue\n"
                  "(repeat-athlete fixed effects, 95% CI)")
    ax.set_title("Same athlete, same season, different city:\n"
                 "the venue alone moves your finish time")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "venue_effect_total.png"))
    plt.close(fig)


def chart_station_spread(res, medians_comp):
    comps = ["run_rox"] + STATIONS + ["total"]
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    y = np.arange(len(comps))
    for sex, color, dy in [("M", "#1f6f8b", 0.2), ("W", "#c75146", -0.2)]:
        ranges, los, his = [], [], []
        for c in comps:
            r = res[(sex, c)]
            med = medians_comp[(sex, c)]
            secs = (np.exp(r["effect"]) - 1) * med
            ranges.append(secs.max() - secs.min())
            los.append(ranges[-1]); his.append(ranges[-1])
        ax.barh(y + dy, ranges, height=0.38, color=color,
                label="Men" if sex == "M" else "Women")
        for yi, v in zip(y + dy, ranges):
            ax.text(v + 1.5, yi, f"{v:.0f}s", va="center", fontsize=8.5)
    ax.set_yticks(y)
    ax.set_yticklabels([LABELS[c] for c in comps])
    ax.invert_yaxis()
    ax.set_xlabel("Slowest minus fastest venue, seconds at the median split\n"
                  "(repeat-athlete fixed effects)")
    ax.set_title("Which parts of the race change with the building?")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "venue_spread_by_station.png"))
    plt.close(fig)


def chart_variance(df):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.6), sharex=True)
    for ax, sex in zip(axes, "MW"):
        sub = df[df.sex == sex]
        # demean within race cells so venue/field mix does not inflate shares
        X = sub[COMPONENTS].copy()
        for c in COMPONENTS:
            X[c] = X[c] - sub.groupby("race")[c].transform("mean")
        total = X.sum(axis=1)
        shares = np.array([np.cov(X[c], total)[0, 1] for c in COMPONENTS])
        shares = shares / shares.sum()
        time_share = sub[COMPONENTS].median() / sub.total.median()
        order = np.argsort(-shares)
        y = np.arange(len(COMPONENTS))
        ax.barh(y, shares[order] * 100, color="#1f6f8b", label="Variance share")
        ax.barh(y, time_share.values[order] * 100, color="none",
                edgecolor="#c75146", lw=1.4, label="Time share")
        ax.set_yticks(y)
        ax.set_yticklabels([LABELS[COMPONENTS[i]] for i in order], fontsize=8.5)
        ax.invert_yaxis()
        ax.set_title("Men" if sex == "M" else "Women")
        ax.set_xlabel("% of finish-time variance / time")
    axes[0].legend(frameon=False, fontsize=8.5)
    fig.suptitle("What actually separates finishers (Shapley variance shares)")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "variance_shares.png"))
    plt.close(fig)


def chart_age(df):
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    for comp, color in [("run_total", "#1f6f8b"), ("sled_push", "#c75146"),
                        ("burpee", "#e0a458"), ("wall_balls", "#5b8c5a"),
                        ("row", "#7d6ba8"), ("roxzone", "grey")]:
        ratios = []
        for age in AGES[:9]:
            vals = []
            for (race, sex), g in df.groupby(["race", "sex"]):
                base = g[g.age_group == "30-34"][comp].median()
                cell = g[g.age_group == age][comp]
                if len(cell) >= 20 and base > 0:
                    vals.append(cell.median() / base)
            ratios.append(np.median(vals) if vals else np.nan)
        ax.plot(AGES[:9], ratios, marker="o", label=LABELS[comp], color=color)
    ax.axhline(1, color="grey", lw=.8)
    ax.set_ylabel("Median split vs age 30-34 (same race & sex)")
    ax.set_xlabel("Age group")
    ax.set_title("Aging is not one curve: it depends on the station")
    ax.legend(frameon=False, ncol=3, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "age_curves.png"))
    plt.close(fig)


def main():
    df = load()
    summary = {"n_rows": int(len(df)),
               "n_athletes": int(df.athlete.nunique()),
               "races": {}, "venue": {}, "medians": {}}
    for (race, sex), g in df.groupby(["race", "sex"]):
        summary["races"].setdefault(race, {})[sex] = int(len(g))
    reps = df.groupby(["athlete", "sex"]).size()
    summary["repeat_athletes"] = {
        sex: int((reps.xs(sex, level=1) >= 2).sum()) for sex in "MW"}

    medians = {sex: float(df[df.sex == sex].total.median()) for sex in "MW"}
    medians_comp = {(sex, c): float(df[df.sex == sex][c].median())
                    for sex in "MW" for c in ALL_COMPS}
    summary["medians"] = {f"{s}_{c}": v for (s, c), v in medians_comp.items()}

    res = {}
    for sex in "MW":
        for comp in ALL_COMPS:
            r = venue_effects(df, sex, comp)
            res[(sex, comp)] = r
            med = medians_comp[(sex, comp)]
            summary["venue"][f"{sex}_{comp}"] = {
                "races": r["races"],
                "effect_log": [round(float(x), 4) for x in r["effect"]],
                "effect_sec_at_median": [
                    round(float((np.exp(x) - 1) * med), 1) for x in r["effect"]],
                "se_log": [round(float(x), 4) for x in r["se"]],
                "range_sec": round(float(
                    ((np.exp(r["effect"]) - 1) * med).max()
                    - ((np.exp(r["effect"]) - 1) * med).min()), 1),
                "sd_log": round(r["sd"], 4),
                "drift_per_month": round(float(r["drift_per_month"]), 5),
                "exp_effect_log_order": round(r["exp_effect_log_order"], 4),
                "link_counts": r["link_counts"],
                "range_sec_ci95": [round(float(q), 1) for q in np.quantile(
                    np.ptp((np.exp(r["boots"]) - 1) * med, axis=1),
                    [.025, .975])],
                "n_pairs": int(r["n_pairs"]),
                "n_athletes": int(r["n_athletes"]),
            }
            print(sex, comp, "range_sec",
                  summary["venue"][f"{sex}_{comp}"]["range_sec"],
                  "pairs", r["n_pairs"], flush=True)

    chart_venue_total(res, medians)
    chart_station_spread(res, medians_comp)
    chart_variance(df)
    chart_age(df)

    summary["variance_shares"] = {}
    for sex in "MW":
        sub = df[df.sex == sex]
        X = sub[COMPONENTS].copy()
        for c in COMPONENTS:
            X[c] = X[c] - sub.groupby("race")[c].transform("mean")
        tot = X.sum(axis=1)
        sh = {c: float(np.cov(X[c], tot)[0, 1]) for c in COMPONENTS}
        z = sum(sh.values())
        summary["variance_shares"][sex] = {c: round(v / z, 4) for c, v in sh.items()}
    # sex gap by component (median women / median men, pooled)
    summary["sex_gap_ratio"] = {
        c: round(float(df[df.sex == "W"][c].median() /
                       df[df.sex == "M"][c].median()), 3)
        for c in ALL_COMPS}
    # age profile ratios
    summary["age_ratios"] = {}
    for comp in ALL_COMPS:
        summary["age_ratios"][comp] = {}
        for age in AGES:
            vals = []
            for (race, sex), g in df.groupby(["race", "sex"]):
                base = g[g.age_group == "30-34"][comp].median()
                cell = g[g.age_group == age][comp]
                if len(cell) >= 20 and base > 0:
                    vals.append(cell.median() / base)
            if vals:
                summary["age_ratios"][comp][age] = round(float(np.median(vals)), 3)
    # nation mix
    summary["canada_share"] = {
        race: round(float((g.nation == "CAN").mean()), 3)
        for race, g in df.groupby("race")}
    # first -> second race improvement, venue-adjusted on total + components
    imp = {}
    for sex in "MW":
        eff = {c: dict(zip(res[(sex, c)]["races"], res[(sex, c)]["effect"]))
               for c in ALL_COMPS}
        rows = []
        for ath, g in df[df.sex == sex].groupby("athlete"):
            g = g.sort_values("date")
            if len(g) >= 2 and g.iloc[0].race != g.iloc[1].race:
                a, b = g.iloc[0], g.iloc[1]
                row = {"months": (b.date - a.date).days / 30.44}
                for c in ALL_COMPS:
                    row[c] = ((b[c] * np.exp(-eff[c][b.race])) -
                              (a[c] * np.exp(-eff[c][a.race])))
                rows.append(row)
        R = pd.DataFrame(rows)
        imp[sex] = {"n": int(len(R)), "median_months": round(float(R.months.median()), 1),
                    "median_change_sec": {c: round(float(R[c].median()), 1)
                                          for c in ALL_COMPS},
                    "mean_change_sec": {c: round(float(R[c].mean()), 1)
                                        for c in ALL_COMPS},
                    "share_improved_total": round(float((R.total < 0).mean()), 3)}
    summary["improvement"] = imp

    with open(os.path.join(DATA, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in
                      ["n_rows", "n_athletes", "repeat_athletes",
                       "sex_gap_ratio", "canada_share"]}, indent=1))
    print("improvement", json.dumps(imp, indent=1))


if __name__ == "__main__":
    main()
