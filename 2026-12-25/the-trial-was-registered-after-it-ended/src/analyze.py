"""Audit registration timing, results posting, size and endpoints.

Snapshot date is 2026-12-25 (download date). Main analysis set:
interventional trials with a start date on/after 2018-01-01, after the
FDAAA final rule took effect, so both cohorts play under modern rules.
"Due" trials are COMPLETED with primary completion on/before
2025-12-25, i.e. at least 12 months ago, the FDAAA results deadline.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = pd.Timestamp("2026-12-25")
DUE_CUTOFF = pd.Timestamp("2025-12-25")
OVERDUE2_CUTOFF = pd.Timestamp("2024-12-25")

lines = []


def say(s=""):
    print(s)
    lines.append(str(s))


def wilson(k, n):
    if n == 0:
        return (np.nan, np.nan)
    p, z = k / n, 1.96
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.1%} (95% CI {lo:.1%}-{hi:.1%})" if n else "n=0"


def load():
    df = pd.read_csv(ROOT / "data" / "trials.csv.gz", low_memory=False)
    for c in ["start_date", "primary_completion_date", "completion_date",
              "first_post_date", "results_post_date", "last_update_date"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    df["reg_lag_days"] = (df["first_post_date"] - df["start_date"]).dt.days
    df["registered_after_start"] = df["reg_lag_days"] > 0
    df["registered_after_pc"] = df["first_post_date"] > df["primary_completion_date"]
    df["results_lag_days"] = (df["results_post_date"] - df["primary_completion_date"]).dt.days
    df["duration_days"] = (df["primary_completion_date"] - df["start_date"]).dt.days
    df["sponsor_group"] = df["sponsor_class"].map(
        {"INDUSTRY": "Industry", "OTHER": "Academic/other",
         "NIH": "Government", "OTHER_GOV": "Government", "FED": "Government",
         "INDIV": "Individual", "NETWORK": "Network", "AMBIG": "Ambiguous"})
    # Minimum detectable Cohen's d, two equal arms, 80% power, alpha 0.05:
    # d = (1.96 + 0.84) * sqrt(2 / (n/2)) = 5.6 / sqrt(n)
    df["mde_d"] = 5.6 / np.sqrt(df["enrollment"])
    df["start_year"] = df["start_date"].dt.year
    df["pc_year"] = df["primary_completion_date"].dt.year
    return df


ENDPOINT_PATTERNS = {
    "safety/tolerability": r"adverse|safety|tolerability|tolerated|side effect",
    "biomarker/lab": r"level|concentration|blood|serum|plasma|biomarker|nad\b|glucose|hba1c|cholesterol|ldl|hdl|triglyceride|inflamm|cytokine|epigenetic|methylation|telomere|insulin|hormone|testosterone|cortisol|oxidative|antioxidant|creatinine|egfr|albumin|protein expression|gene expression",
    "hard clinical": r"mortality|death|hospitali|myocardial|stroke|fracture|incidence|survival|major adverse|cardiovascular event|kidney failure|dialysis",
    "functional/performance": r"strength|vo2|walk|gait|grip|endurance|performance|cognit|memory|balance|mobility|exercise capacity|muscle mass|lean mass|body composition|weight|bmi|body mass",
    "subjective/scale": r"score|scale|questionnaire|quality of life|fatigue|sleep quality|stress|mood|pain|well-being|wellbeing|satisfaction|perceived",
}


def endpoint_shares(df):
    text = df["primary_outcomes"].fillna("").str.lower()
    out = {}
    for name, pat in ENDPOINT_PATTERNS.items():
        out[name] = text.str.contains(pat, regex=True).mean()
    return out


def logistic(X, y, names):
    """IRLS logistic regression with standard errors."""
    X = np.column_stack([np.ones(len(X)), X])
    beta = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ beta))
        W = p * (1 - p) + 1e-9
        grad = X.T @ (y - p)
        hess = X.T @ (X * W[:, None])
        step = np.linalg.solve(hess + 1e-8 * np.eye(len(beta)), grad)
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    p = 1 / (1 + np.exp(-X @ beta))
    W = p * (1 - p) + 1e-9
    cov = np.linalg.inv(X.T @ (X * W[:, None]))
    se = np.sqrt(np.diag(cov))
    rows = []
    for name, b, s in zip(["intercept"] + names, beta, se):
        z = b / s
        rows.append((name, b, np.exp(b), 2 * (1 - stats.norm.cdf(abs(z)))))
    return rows


def group_table(df, label):
    say(f"\n### {label}  (n={len(df)})")
    for (cohort, sponsor), g in df.groupby(["cohort", "sponsor_group"]):
        if len(g) < 20:
            continue
        due = g[(g["status"] == "COMPLETED") & (g["primary_completion_date"] <= DUE_CUTOFF)]
        due2 = g[(g["status"] == "COMPLETED") & (g["primary_completion_date"] <= OVERDUE2_CUTOFF)]
        say(f"{cohort:10s} {sponsor:15s} n={len(g):5d} "
            f"regAfterStart {pct(int(g['registered_after_start'].sum()), len(g))} | "
            f"regAfterPC {pct(int(g['registered_after_pc'].sum()), int(g['primary_completion_date'].notna().sum()))} | "
            f"medianLag {g['reg_lag_days'].median():6.0f}d | "
            f"resultsDue {pct(int(due['has_results'].sum()), len(due))} | "
            f"resultsDue2yr {pct(int(due2['has_results'].sum()), len(due2))} | "
            f"medEnroll {g['enrollment'].median():6.0f} | medMDE {g['mde_d'].median():.2f} | "
            f"FDAreg {g['fda_regulated_drug'].mean():.0%}")


def main():
    df = load()
    say(f"Downloaded trials: {len(df)}  cohorts: {df['cohort'].value_counts().to_dict()}")
    say(f"Study types: {df['study_type'].value_counts(dropna=False).to_dict()}")
    say(f"Sponsor classes: {df['sponsor_class'].value_counts(dropna=False).to_dict()}")

    main = df[(df["study_type"] == "INTERVENTIONAL")
              & (df["start_date"] >= "2018-01-01")
              & (df["start_date"] <= SNAPSHOT)
              & df["first_post_date"].notna()].copy()
    say(f"\nMain set (interventional, start>=2018): {len(main)} "
        f"{main['cohort'].value_counts().to_dict()}")
    say(f"Supplement tiers: {main[main.cohort=='supplement']['tier'].value_counts().to_dict()}")

    group_table(main, "HEADLINE: cohort x sponsor, start>=2018")
    group_table(main[main["tier"] != "shelf"], "Sensitivity: core longevity only vs pharma")
    group_table(df[(df["study_type"] == "INTERVENTIONAL") & df["first_post_date"].notna()],
                "Sensitivity: all years")

    # Registration lag distribution
    say("\n### Registration lag percentiles (days, first post minus start)")
    for (cohort, sponsor), g in main.groupby(["cohort", "sponsor_group"]):
        if len(g) < 20:
            continue
        q = g["reg_lag_days"].quantile([0.1, 0.25, 0.5, 0.75, 0.9])
        say(f"{cohort:10s} {sponsor:15s} " + " ".join(f"p{int(i*100)}={v:.0f}" for i, v in q.items())
            + f"  >30d late {(g['reg_lag_days']>30).mean():.0%}  >180d {(g['reg_lag_days']>180).mean():.0%}"
            + f"  >365d {(g['reg_lag_days']>365).mean():.0%}")

    # Era trend
    say("\n### Era trend: registered after start, by start year")
    trend = main.groupby(["start_year", "cohort"])["registered_after_start"].agg(["mean", "count"])
    say(trend.round(3).to_string())

    # Results posting by primary-completion year (due only)
    due_all = main[(main["status"] == "COMPLETED")
                   & (main["primary_completion_date"] <= DUE_CUTOFF)].copy()
    say(f"\nDue completed trials: {len(due_all)} {due_all['cohort'].value_counts().to_dict()}")
    say("### Results posted by primary-completion year")
    say(due_all.groupby(["pc_year", "cohort"])["has_results"].agg(["mean", "count"]).round(3).to_string())

    say("\n### Time from primary completion to results posting (posted trials only)")
    for (cohort, sponsor), g in due_all[due_all["has_results"]].groupby(["cohort", "sponsor_group"]):
        if len(g) < 10:
            continue
        say(f"{cohort:10s} {sponsor:15s} n={len(g)} median {g['results_lag_days'].median():.0f}d "
            f"p75 {g['results_lag_days'].quantile(0.75):.0f}d within12mo {(g['results_lag_days']<=365).mean():.0%}")

    # Size / power
    say("\n### Enrollment and detectable effect size")
    for (cohort, sponsor), g in main.groupby(["cohort", "sponsor_group"]):
        if len(g) < 20:
            continue
        e = g["enrollment"].dropna()
        say(f"{cohort:10s} {sponsor:15s} med {e.median():.0f} p25 {e.quantile(.25):.0f} p75 {e.quantile(.75):.0f} "
            f"<30 {(e<30).mean():.0%} <50 {(e<50).mean():.0%} >=200 {(e>=200).mean():.0%} >=1000 {(e>=1000).mean():.0%} "
            f"totalParticipants {e.sum():,.0f} medMDE {g['mde_d'].median():.2f} "
            f"shareMDE>0.5 {(g['mde_d']>0.5).mean():.0%} shareMDE>0.8 {(g['mde_d']>0.8).mean():.0%}")

    # Design quality markers
    say("\n### Design markers (share of main set)")
    for (cohort, sponsor), g in main.groupby(["cohort", "sponsor_group"]):
        if len(g) < 20:
            continue
        say(f"{cohort:10s} {sponsor:15s} randomized {(g['allocation']=='RANDOMIZED').mean():.0%} "
            f"masked {(g['masking'].fillna('NONE')!='NONE').mean():.0%} "
            f"healthyVol {(g['healthy_volunteers']==True).mean():.0%} "
            f"noPhase {g['phases'].isna().mean():.0%} phase3 {g['phases'].str.contains('PHASE3').mean():.0%} "
            f"medLocations {g['n_locations'].median():.0f} USsite {g['countries'].str.contains('United States').mean():.0%} "
            f"medDurationDays {g['duration_days'].median():.0f} medPrimaryOutcomes {g['n_primary_outcomes'].median():.0f}")

    # Status funnel / zombies
    say("\n### Status mix and zombie trials")
    for cohort, g in main.groupby("cohort"):
        say(f"{cohort}: {g['status'].value_counts(normalize=True).round(3).to_dict()}")
        zombie = g[g["status"].isin(["RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING"])
                   & (g["primary_completion_date"] < DUE_CUTOFF)]
        unknown = g[g["status"] == "UNKNOWN"]
        terminated = g[g["status"].isin(["TERMINATED", "WITHDRAWN", "SUSPENDED"])]
        say(f"  past-PC but still open: {len(zombie)} ({len(zombie)/len(g):.0%}); "
            f"UNKNOWN status {len(unknown)}; terminated/withdrawn/suspended {len(terminated)} "
            f"({len(terminated)/len(g):.0%}), of which results posted {terminated['has_results'].mean():.0%}")

    # Endpoints
    say("\n### Primary endpoint taxonomy (multi-label share of trials)")
    for (cohort, sponsor), g in main.groupby(["cohort", "sponsor_group"]):
        if len(g) < 20:
            continue
        shares = endpoint_shares(g)
        say(f"{cohort:10s} {sponsor:15s} " + "  ".join(f"{k} {v:.0%}" for k, v in shares.items()))

    # Per molecule
    say("\n### Per molecule (main set)")
    rows = []
    for (cohort, mol), g in main.groupby(["cohort", "molecule"]):
        due = g[(g["status"] == "COMPLETED") & (g["primary_completion_date"] <= DUE_CUTOFF)]
        ind = g[g["sponsor_group"] == "Industry"]
        rows.append({
            "cohort": cohort, "molecule": mol, "n": len(g),
            "industry_share": (g["sponsor_group"] == "Industry").mean(),
            "reg_after_start": g["registered_after_start"].mean(),
            "reg_after_pc": g["registered_after_pc"].mean(),
            "median_lag": g["reg_lag_days"].median(),
            "median_enrollment": g["enrollment"].median(),
            "due_n": len(due), "results_rate": due["has_results"].mean() if len(due) else np.nan,
            "industry_n": len(ind),
            "industry_reg_after_pc": ind["registered_after_pc"].mean() if len(ind) else np.nan,
        })
    mol = pd.DataFrame(rows).sort_values(["cohort", "n"], ascending=[True, False])
    say(mol.round(3).to_string(index=False))
    mol.to_csv(ROOT / "output" / "per_molecule.csv", index=False)

    # Top industry supplement sponsors
    say("\n### Top industry sponsors, supplement cohort (main set)")
    ind_supp = main[(main.cohort == "supplement") & (main.sponsor_group == "Industry")]
    top = ind_supp.groupby("sponsor_name").agg(
        n=("nct_id", "count"), reg_after_pc=("registered_after_pc", "mean"),
        results=("has_results", "mean"), med_enroll=("enrollment", "median"))
    say(top.sort_values("n", ascending=False).head(15).round(3).to_string())
    say(f"Distinct industry supplement sponsors: {ind_supp['sponsor_name'].nunique()} for {len(ind_supp)} trials")

    # FDA-regulated mechanism
    say("\n### FDA-regulated-drug flag by cohort x sponsor (main set)")
    say(main.groupby(["cohort", "sponsor_group"])["fda_regulated_drug"]
        .agg(["mean", "count"]).round(3).to_string())
    due_fda = due_all.groupby(["cohort", "fda_regulated_drug"])["has_results"].agg(["mean", "count"])
    say("Results posting among due, by FDA flag:\n" + due_fda.round(3).to_string())

    # Logistic regressions
    def design(d):
        supp = (d["cohort"] == "supplement").astype(float)
        ind = (d["sponsor_group"] == "Industry").astype(float)
        return np.column_stack([
            supp, ind, supp * ind,
            np.log1p(d["enrollment"].fillna(d["enrollment"].median())),
            d["fda_regulated_drug"].fillna(False).astype(float),
            d["registered_after_start"].astype(float),
            d["start_year"] - 2018,
            (d["allocation"] == "RANDOMIZED").astype(float),
        ])

    names = ["supplement", "industry", "supplement_x_industry", "log_enrollment",
             "fda_regulated", "registered_after_start", "start_year_c", "randomized"]
    say("\n### Logistic: results posted among due completed trials")
    d = due_all.dropna(subset=["enrollment"])
    for name, b, orr, p in logistic(design(d), d["has_results"].astype(float).values, names):
        say(f"  {name:26s} beta {b:+.3f}  OR {orr:.3f}  p {p:.4f}")

    say("\n### Logistic: registered after start (main set)")
    d2 = main.dropna(subset=["enrollment"])
    X2 = np.delete(design(d2), 5, axis=1)
    names2 = [n for n in names if n != "registered_after_start"]
    for name, b, orr, p in logistic(X2, d2["registered_after_start"].astype(float).values, names2):
        say(f"  {name:26s} beta {b:+.3f}  OR {orr:.3f}  p {p:.4f}")

    # Counterfactual: if industry supplement posted at pharma-industry rate
    ind_supp_due = due_all[(due_all.cohort == "supplement") & (due_all.sponsor_group == "Industry")]
    ind_pharma_due = due_all[(due_all.cohort == "pharma") & (due_all.sponsor_group == "Industry")]
    acad_supp_due = due_all[(due_all.cohort == "supplement") & (due_all.sponsor_group == "Academic/other")]
    say("\n### Counterfactual participant accounting (due trials)")
    for label, g in [("industry supplement", ind_supp_due),
                     ("academic supplement", acad_supp_due),
                     ("industry pharma", ind_pharma_due)]:
        posted = g[g["has_results"]]
        say(f"{label}: {len(g)} due trials, {g['enrollment'].sum():,.0f} enrolled (as listed); "
            f"results posted for {len(posted)} trials covering {posted['enrollment'].sum():,.0f} enrolled "
            f"({posted['enrollment'].sum()/max(g['enrollment'].sum(),1):.0%} of participants)")
    missing = len(ind_supp_due) * ind_pharma_due["has_results"].mean() - ind_supp_due["has_results"].sum()
    say(f"At the pharma-industry posting rate, industry supplement would have "
        f"~{missing:.0f} more posted result sets than it does.")

    # Save analysis set for charts / explorer
    main.to_csv(ROOT / "output" / "analysis_set.csv.gz", index=False, compression="gzip")
    (ROOT / "findings.txt").write_text("\n".join(lines) + "\n")
    summary = {
        "main_n": int(len(main)),
        "due_n": int(len(due_all)),
        "industry_supplement_due": [int(ind_supp_due["has_results"].sum()), int(len(ind_supp_due))],
        "industry_pharma_due": [int(ind_pharma_due["has_results"].sum()), int(len(ind_pharma_due))],
        "academic_supplement_due": [int(acad_supp_due["has_results"].sum()), int(len(acad_supp_due))],
    }
    (ROOT / "output" / "summary.json").write_text(json.dumps(summary, indent=2))
    say("\nWrote findings.txt, output/per_molecule.csv, output/analysis_set.csv.gz")


if __name__ == "__main__":
    main()
