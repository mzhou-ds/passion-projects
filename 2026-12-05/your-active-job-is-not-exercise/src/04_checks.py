"""04_checks.py — robustness battery for the activity-paradox findings.

Each check re-runs the headline biomarker regressions under a different
assumption and asks whether the leisure-vs-work divergence survives:
  1. healthy only (no baseline CVD/cancer) — the reverse-causation test:
     if sick people simply do less leisure activity, the divergence should
     shrink or vanish among the healthy.
  2. age 40-69 only.
  3. vigorous-intensity minutes only (8 METs), dropping moderate activity.
  4. men and women separately.
  5. + sitting minutes/day as a covariate.
  6. survey-weighted (WTMEC2YR/2) least squares.
  7. dropping the top 1% of work-MET reporters (extreme-value check).

Outputs: data/checks.json
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import norm

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")
df = pd.read_csv(os.path.join(DATA, "analytic.csv"))


def ols(y, X, w=None):
    Xv = X.values.astype(float)
    yv = y.values.astype(float)
    if w is not None:
        wv = np.asarray(w, dtype=float)
        sw = np.sqrt(wv)
        beta, *_ = np.linalg.lstsq(Xv * sw[:, None], yv * sw, rcond=None)
        resid = yv - Xv @ beta
        XtX_inv = np.linalg.inv((Xv * wv[:, None]).T @ Xv)
        meat = (Xv * (wv * resid)[:, None]).T @ (Xv * resid[:, None])
        cov = XtX_inv @ meat @ XtX_inv
    else:
        beta, *_ = np.linalg.lstsq(Xv, yv, rcond=None)
        resid = yv - Xv @ beta
        XtX_inv = np.linalg.inv(Xv.T @ Xv)
        meat = (Xv * resid[:, None]).T @ (Xv * resid[:, None])
        cov = XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    return beta, se


def design(d, extra=None, bmi_adj=True):
    cols = {
        "leis500": d.leis_met / 500,
        "work500": d.work_met / 500,
        "trans500": d.trans_met / 500,
        "age": d.age - 45,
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


def regress(d, outcome, extra=None, bmi_adj=True, w=None):
    dd = d.dropna(subset=[outcome]).copy()
    X = design(dd, extra=extra, bmi_adj=bmi_adj)
    mask = X.notna().all(axis=1)
    dd, X = dd[mask], X[mask]
    # drop predictors constant within a subset (e.g. cvd_baseline in the
    # healthy-only check): they make X'X singular.
    const_cols = [c for c in X.columns if c != "const" and X[c].nunique() <= 1]
    X = X.drop(columns=const_cols)
    wv = dd.wt.values if w == "survey" else None
    beta, se = ols(dd[outcome], X, w=wv)
    names = list(X.columns)
    i, j = names.index("leis500"), names.index("work500")
    out = {}
    for key in ["leis500", "work500"]:
        k = names.index(key)
        out[key] = {"beta": float(beta[k]), "se": float(se[k]),
                    "lo": float(beta[k] - 1.96 * se[k]),
                    "hi": float(beta[k] + 1.96 * se[k])}
    # Wald test needs the covariance; recompute HC0 cov for the difference
    Xv = X.values.astype(float)
    yv = dd[outcome].values.astype(float)
    resid = yv - Xv @ beta
    XtX_inv = np.linalg.inv(Xv.T @ Xv)
    meat = (Xv * resid[:, None]).T @ (Xv * resid[:, None])
    covm = XtX_inv @ meat @ XtX_inv
    v = covm[i, i] + covm[j, j] - 2 * covm[i, j]
    z = (beta[i] - beta[j]) / np.sqrt(max(v, 1e-12))
    out["diff_p"] = float(2 * (1 - norm.cdf(abs(z))))
    out["n"] = int(len(dd))
    return out


A = df[df.sample_A == 1].copy()
OUTCOMES = ["pulse", "hdl", "waist", "bmi", "sbp", "risk_count", "srh"]
CHECKS = {}


def run_check(name, d, **kw):
    CH = {}
    for col in OUTCOMES:
        CH[col] = regress(d, col, bmi_adj=(col not in ("bmi", "waist")), **kw)
    CHECKS[name] = CH
    print(f"--- {name} (n~{CH['pulse']['n']}) ---")
    for col in ["pulse", "hdl", "waist", "sbp"]:
        r = CH[col]
        print(f"  {col:6s} leis {r['leis500']['beta']:+.3f}  work {r['work500']['beta']:+.3f}  diff p={r['diff_p']:.4f}")


run_check("main", A)
run_check("healthy_only_no_baseline_CVD_cancer",
          A[(A.cvd_baseline == 0) & (A.cancer_baseline == 0)])
run_check("age40_69", A[A.age >= 40])
run_check("men_only", A[A.male == 1])
run_check("women_only", A[A.male == 0])
run_check("plus_sitting_time", A,
          extra={"sit_hours": A.sit_min_day.fillna(A.sit_min_day.median()) / 60})
run_check("survey_weighted", A, w="survey")
run_check("drop_top1pct_work_met", A[A.work_met <= A.work_met.quantile(0.99)])

# vigorous-only: rebuild the MET variables from vigorous minutes alone
Av = A.copy()
Av["leis_met"] = 8 * Av.leis_vig_min
Av["work_met"] = 8 * Av.work_vig_min
Av["trans_met"] = 0.0
run_check("vigorous_only", Av)

with open(os.path.join(DATA, "checks.json"), "w") as f:
    json.dump(CHECKS, f, indent=2, default=float)
print("saved checks.json")
