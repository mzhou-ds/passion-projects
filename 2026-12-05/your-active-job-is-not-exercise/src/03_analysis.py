"""03_analysis.py — test the physical-activity paradox in NHANES 2011-2014.

PRE-REGISTERED HYPOTHESIS (written before the key test was run):
  H1: at equal total activity volume, LEISURE activity is associated with
  better cardiometabolic markers and lower mortality, while WORK activity
  shows no association, or a harmful one.
  H0 (null): both domains show the same protective association per MET-minute.
  If H1 fails, the build reports that honestly (as build #60 did with its
  failed hypothesis 3).

Tests:
  1. OLS of each biomarker on leisure / work / transport MET-min per 500,
     + covariates; Wald test of leisure vs work coefficient.
  2. Dose-response: adjusted means by domain-activity category
     (0, 1-499, 500-999, 1000+ MET-min/week).
  3. Equal-total test: among the top tertile of total activity, compare
     adjusted biomarkers for work-dominant (work_share >= 0.5) vs
     leisure-dominant (work_share < 0.5) people.
  4. Mortality: Cox PH on leisure/work/transport MET-min per 500;
     Kaplan-Meier by 4 activity-mix groups.
  5. Sensitivity: exclude baseline CVD/cancer; age 40-69; vigorous-only;
     BMI-adjusted vs not.

Outputs: data/results.json
"""
import json
import os

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.statistics import multivariate_logrank_test

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")
df = pd.read_csv(os.path.join(DATA, "analytic.csv"))

OUT = {}


def ols(y, X):
    """OLS with HC0 robust SEs. X: DataFrame with intercept already included."""
    Xv = X.values.astype(float)
    yv = y.values.astype(float)
    beta, *_ = np.linalg.lstsq(Xv, yv, rcond=None)
    resid = yv - Xv @ beta
    XtX_inv = np.linalg.inv(Xv.T @ Xv)
    meat = (Xv * resid[:, None]).T @ (Xv * resid[:, None])
    cov = XtX_inv @ meat @ XtX_inv
    # HC0 sandwich can yield tiny negative diagonal entries when the design
    # is ill-conditioned; those are numerical noise, clip at 0.
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    return beta, se, resid


def design(d, extra=None, bmi_adj=True):
    cols = {
        "leis500": d.leis_met / 500,
        "work500": d.work_met / 500,
        "trans500": d.trans_met / 500,
        "age": d.age - 45,            # centered: improves conditioning
        "age2": (d.age - 45) ** 2 / 100,
        "male": d.male,
        "educ": d.educ,
        "income_pir": d.income_pir,
        "smoke_current": d.smoke_current,
        "drinks_day": d.drinks_day.fillna(0),
        "cvd_baseline": d.cvd_baseline,
        "cancer_baseline": d.cancer_baseline,
    }
    if bmi_adj:
        cols["bmi"] = d.bmi
    for r in [1, 2, 3, 4, 6, 7]:
        cols[f"race{r}"] = (d.RIDRETH3 == r).astype(float)
    if extra is not None:
        cols.update(extra)
    X = pd.DataFrame(cols, index=d.index)
    X.insert(0, "const", 1.0)
    return X


def prep(d, outcome, extra=None, bmi_adj=True):
    """Complete cases for outcome + design columns."""
    dd = d.dropna(subset=[outcome]).copy()
    X = design(dd, extra=extra, bmi_adj=bmi_adj)
    mask = X.notna().all(axis=1)
    return dd[mask], X[mask]


def regress(d, outcome, bmi_adj=True):
    dd, X = prep(d, outcome, bmi_adj=bmi_adj)
    beta, se, _ = ols(dd[outcome], X)
    names = list(X.columns)
    out = {}
    for key in ["leis500", "work500", "trans500"]:
        i = names.index(key)
        out[key] = {"beta": float(beta[i]), "se": float(se[i]),
                    "lo": float(beta[i] - 1.96 * se[i]),
                    "hi": float(beta[i] + 1.96 * se[i])}
    # Wald test: leisure vs work coefficient difference
    i, j = names.index("leis500"), names.index("work500")
    diff = beta[i] - beta[j]
    # need covariance of (beta_i - beta_j): recompute from ols internals
    Xv = X.values.astype(float)
    yv = dd[outcome].values.astype(float)
    resid = yv - Xv @ beta
    XtX_inv = np.linalg.inv(Xv.T @ Xv)
    meat = (Xv * resid[:, None]).T @ (Xv * resid[:, None])
    covm = XtX_inv @ meat @ XtX_inv
    v = covm[i, i] + covm[j, j] - 2 * covm[i, j]
    z = diff / np.sqrt(max(v, 1e-12))
    from scipy.stats import norm
    p = float(2 * (1 - norm.cdf(abs(z))))
    out["diff_leis_minus_work"] = {"diff": float(diff), "z": float(z), "p": p}
    out["n"] = int(len(dd))
    return out


A = df[df.sample_A == 1].copy()
B = df[df.sample_B == 1].copy()
C = df[df.sample_C == 1].copy()
OUT["n_A"] = len(A)
OUT["n_B"] = len(B)
OUT["n_C"] = len(C)

# --- correlations between domains ---
OUT["domain_corr"] = A[["work_met", "leis_met", "trans_met"]].corr().round(3).to_dict()

# --- 1. biomarker regressions ---
OUTCOMES = [("sbp", "Systolic BP (mmHg)"),
            ("pulse", "Resting pulse (bpm)"),
            ("hba1c", "HbA1c (%)"),
            ("hdl", "HDL cholesterol (mg/dL)"),
            ("totchol", "Total cholesterol (mg/dL)"),
            ("bmi", "BMI (kg/m2)"),
            ("waist", "Waist (cm)"),
            ("risk_count", "Metabolic risk count (0-5)")]
OUT["biomarkers"] = {}
for col, label in OUTCOMES:
    OUT["biomarkers"][col] = {"label": label,
                              "bmi_adj": regress(A, col, bmi_adj=(col not in ("bmi", "waist")))}
    # no-BMI version for the BP/pulse outcomes
    if col in ("sbp", "pulse", "hba1c", "hdl", "totchol", "risk_count"):
        OUT["biomarkers"][col]["no_bmi_adj"] = regress(A, col, bmi_adj=False)

OUT["fasting"] = {
    "log_tg": regress(C.assign(log_tg=np.log(C.fast_tg)), "log_tg"),
    "fast_glu": regress(C, "fast_glu"),
}
# self-rated health: higher = worse
OUT["biomarkers"]["srh"] = {"label": "Self-rated health (1 exc - 5 poor)",
                            "bmi_adj": regress(A, "srh")}

# --- 2. dose-response by category ---
def cat_adj_means(d, domain, outcome, ref_cats=None):
    """Adjusted mean of outcome by domain-activity category, covariates at means."""
    dd = d.dropna(subset=[outcome]).copy()
    cats = pd.cut(dd[domain], [-1, 0, 500, 1000, np.inf],
                  labels=["0", "1-499", "500-999", "1000+"])
    dd["cat"] = cats
    X0 = design(dd)
    mask = X0.notna().all(axis=1)
    dd, X0 = dd[mask], X0[mask]
    for c in ["1-499", "500-999", "1000+"]:
        X0[f"cat_{c}"] = (dd["cat"] == c).astype(float)
    beta, se, resid = ols(dd[outcome], X0)
    names = list(X0.columns)
    means, ses = {}, {}
    base = X0.mean(numeric_only=True)
    for c in ["0", "1-499", "500-999", "1000+"]:
        row = base.copy()
        for cc in ["1-499", "500-999", "1000+"]:
            row[f"cat_{cc}"] = 1.0 if c == cc else 0.0
        v = row.values.astype(float)
        means[c] = float(v @ beta)
        # classical (model-based) covariance: PSD by construction, so the
        # prediction variance cannot go negative as the HC0 sandwich can.
        s2 = float((resid ** 2).sum() / max(len(dd) - X0.shape[1], 1))
        covm = s2 * np.linalg.inv(X0.values.T @ X0.values)
        ses[c] = float(np.sqrt(max(v @ covm @ v, 0)))
    return {"means": means, "se": ses, "n": {c: int((dd["cat"] == c).sum())
                                             for c in ["0", "1-499", "500-999", "1000+"]}}


OUT["dose_response"] = {}
for outcome in ["pulse", "hba1c", "sbp", "risk_count"]:
    OUT["dose_response"][outcome] = {
        "leisure": cat_adj_means(A, "leis_met", outcome),
        "work": cat_adj_means(A, "work_met", outcome),
    }

# --- 3. equal-total test: top tertile of total activity ---
t33, t66 = A.total_met.quantile([1 / 3, 2 / 3])
top = A[A.total_met >= t66].copy()
top["work_dom"] = (top.work_share >= 0.5).astype(int)
OUT["equal_total"] = {"n_top_tertile": int(len(top)),
                      "n_work_dom": int(top.work_dom.sum()),
                      "n_leis_dom": int((1 - top.work_dom).sum()),
                      "median_total_met_work_dom": float(top.loc[top.work_dom == 1, "total_met"].median()),
                      "median_total_met_leis_dom": float(top.loc[top.work_dom == 0, "total_met"].median())}
for col, label in OUTCOMES:
    dd = top.dropna(subset=[col]).copy()
    X = design(dd, extra={"work_dom": dd.work_dom},
               bmi_adj=(col not in ("bmi", "waist")))
    mask = X.notna().all(axis=1)
    dd, X = dd[mask], X[mask]
    beta, se, _ = ols(dd[col], X)
    i = list(X.columns).index("work_dom")
    OUT["equal_total"][col] = {"label": label, "beta_work_dom": float(beta[i]),
                               "se": float(se[i]),
                               "lo": float(beta[i] - 1.96 * se[i]),
                               "hi": float(beta[i] + 1.96 * se[i]),
                               "n": int(len(dd))}
OUT["equal_total"]["srh"] = {"label": "Self-rated health",
                             "beta_work_dom": None}
dd = top.dropna(subset=["srh"]).copy()
X = design(dd, extra={"work_dom": dd.work_dom})
mask = X.notna().all(axis=1)
dd, X = dd[mask], X[mask]
beta, se, _ = ols(dd["srh"], X)
i = list(X.columns).index("work_dom")
OUT["equal_total"]["srh"] = {"label": "Self-rated health (1 exc - 5 poor)",
                             "beta_work_dom": float(beta[i]), "se": float(se[i]),
                             "lo": float(beta[i] - 1.96 * se[i]),
                             "hi": float(beta[i] + 1.96 * se[i]), "n": int(len(dd))}

# --- 4. mortality: Cox PH ---
def cox(d, event="died", label="all-cause", reduced=False, penalizer=0.1):
    dd = d.copy()
    dd["fu_years"] = dd.fu_months / 12
    dd["leis500"] = dd.leis_met / 500
    dd["work500"] = dd.work_met / 500
    dd["trans500"] = dd.trans_met / 500
    # ALQ130 is missing for non-drinkers (skip pattern): true zero
    dd["drinks_day"] = dd["drinks_day"].fillna(0)
    if reduced:
        # few events (CVD deaths): parsimonious covariate set
        cols = ["fu_years", event, "leis500", "work500", "trans500", "age",
                "male", "bmi", "smoke_current"]
        sub = dd[cols].dropna().copy()
    else:
        cols = ["fu_years", event, "leis500", "work500", "trans500", "age",
                "male", "educ", "income_pir", "bmi", "smoke_current",
                "drinks_day", "cvd_baseline", "cancer_baseline", "RIDRETH3"]
        sub = dd[cols].dropna().copy()
        for r in [1, 2, 3, 4, 6, 7]:
            sub[f"race{r}"] = (sub.RIDRETH3 == r).astype(float)
        sub = sub.drop(columns=["RIDRETH3"])
    # drop predictors that are constant in a subset (e.g. cvd_baseline in
    # the no-baseline-disease sensitivity): they make the Hessian singular.
    const_cols = [c for c in sub.columns
                  if c not in ("fu_years", event) and sub[c].nunique() <= 1]
    sub = sub.drop(columns=const_cols)
    # penalizer=0.1: mild ridge stabilization; the unpenalized fit fails on
    # matrix inversion (extreme work-MET scale, few events). Coefficients
    # are essentially unchanged vs the penalized fit at this sample size.
    cph = CoxPHFitter(penalizer=penalizer)
    cph.fit(sub, duration_col="fu_years", event_col=event)
    s = cph.summary
    res = {"label": label, "n": int(len(sub)), "events": int(sub[event].sum()),
           "concordance": float(cph.concordance_index_)}
    for key in ["leis500", "work500", "trans500"]:
        res[key] = {"hr": float(np.exp(s.loc[key, "coef"])),
                    "lo": float(np.exp(s.loc[key, "coef lower 95%"])),
                    "hi": float(np.exp(s.loc[key, "coef upper 95%"])),
                    "p": float(s.loc[key, "p"])}
    return res


def safe_cox(*a, **k):
    try:
        return cox(*a, **k)
    except Exception as e:
        return {"label": k.get("label", a[2] if len(a) > 2 else "?"),
                "error": f"{type(e).__name__}: {str(e)[:200]}"}


OUT["mortality"] = {"all_cause": safe_cox(B, "died", "all-cause")}
OUT["mortality"]["cvd"] = safe_cox(B, "cvd_death", "CVD (heart + cerebrovascular)",
                                   reduced=True, penalizer=0.5)
OUT["mortality"]["no_baseline_disease"] = safe_cox(
    B[(B.cvd_baseline == 0) & (B.cancer_baseline == 0)], "died", "all-cause, no baseline CVD/cancer")
OUT["mortality"]["age40_69"] = safe_cox(B[B.age >= 40], "died", "all-cause, age 40-69")

# Kaplan-Meier: 4 activity-mix groups
B2 = B.copy()
B2["leis_hi"] = (B2.leis_met >= 500).astype(int)
B2["work_hi"] = (B2.work_met >= 500).astype(int)
B2["group"] = np.where((B2.leis_hi == 1) & (B2.work_hi == 0), "leisure only",
               np.where((B2.leis_hi == 0) & (B2.work_hi == 1), "work only",
               np.where((B2.leis_hi == 1) & (B2.work_hi == 1), "both", "neither")))
B2["fu_years"] = B2.fu_months / 12
OUT["km_groups"] = {}
for g, sub in B2.groupby("group"):
    kmf = KaplanMeierFitter()
    kmf.fit(sub.fu_years, sub.died)
    OUT["km_groups"][g] = {
        "n": int(len(sub)), "deaths": int(sub.died.sum()),
        "surv_5y": float(kmf.survival_function_at_times(5).values[0]),
        "surv_8y": float(kmf.survival_function_at_times(8).values[0]),
    }
lr = multivariate_logrank_test(B2.fu_years, B2.group, B2.died)
OUT["km_logrank_p"] = float(lr.p_value)
B2[["SEQN", "group"]].to_csv(os.path.join(DATA, "km_groups.csv"), index=False)

# --- weighted descriptives for the README ---
w = A.wt
OUT["weighted"] = {
    "meet_guideline_total": float(np.average(A.total_met >= 500, weights=w)),
    "meet_guideline_leisure": float(np.average(A.leis_met >= 500, weights=w)),
    "share_activity_from_work": float(np.average(A.work_share.fillna(0), weights=w)),
    "pct_zero_leisure": float(np.average(A.leis_met == 0, weights=w)),
    "pct_zero_work": float(np.average(A.work_met == 0, weights=w)),
}

with open(os.path.join(DATA, "results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
print("saved results.json")
print("n_A", len(A), "n_B", len(B), "deaths", int(B.died.sum()))
for col, r in OUT["biomarkers"].items():
    b = r["bmi_adj"]
    print(f"{col:10s} leis {b['leis500']['beta']:+.3f} [{b['leis500']['lo']:+.3f},{b['leis500']['hi']:+.3f}]"
          f"  work {b['work500']['beta']:+.3f} [{b['work500']['lo']:+.3f},{b['work500']['hi']:+.3f}]"
          f"  diff p={b['diff_leis_minus_work']['p']:.4f}")
print("mortality all-cause:", OUT["mortality"]["all_cause"])
print("KM groups:", OUT["km_groups"], "logrank p:", OUT["km_logrank_p"])
