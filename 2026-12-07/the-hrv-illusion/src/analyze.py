#!/usr/bin/env python3
"""
The HRV Illusion — analysis script (build #87).

Question: how much of heart-rate variability is just heart rate?
Data: PhysioNet Fantasia database (Iyengar et al., 1996) — 40 healthy adults
(20 young, 21-34 y; 20 older, 68-85 y), ~2 h of supine resting ECG at 250 Hz
while watching a film, with expert beat annotations. The closest thing to a
gold-standard resting HRV dataset that is fully public.

Method
------
1. Read each record's .ecg annotation (normal beats only) -> RR interval series.
2. Clean: drop RR < 300 ms or > 2000 ms, drop intervals adjacent to ectopic /
   non-normal beats (annotation symbol != 'N'), drop jumps > 20% vs previous.
3. Whole-record metrics per subject: mean HR, mean RR, RMSSD, SDNN, pNN50.
4. 5-minute windows (non-overlapping, >= 200 beats): per-window mean HR and
   RMSSD -> within-person coupling of HR and HRV.
5. Regressions: log(RMSSD) ~ mean HR (between-person); age-group gap in
   log(RMSSD) raw vs after residualizing on HR (ANCOVA-style); the same for
   SDNN. Also a naive "recovery score" (z-scored RMSSD) vs HR.
6. HR-corrected HRV: RMSSD / mean RR (a.k.a. coefficient-of-variation style
   correction) and re-test the age gap.

Outputs: output/subject_metrics.csv, output/window_metrics.csv,
output/regression_results.json, charts/*.png
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import wfdb
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # project root .../the-hrv-illusion
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "output")
CHARTS = os.path.join(ROOT, "charts")
os.makedirs(OUT, exist_ok=True)
os.makedirs(CHARTS, exist_ok=True)

SUBJECTS = []
for prefix in ("f1y", "f1o", "f2y", "f2o"):
    for i in range(1, 11):
        SUBJECTS.append(f"{prefix}{i:02d}")


def parse_header(rec):
    """Age / sex from the .hea comment lines."""
    age, sex = None, None
    with open(os.path.join(RAW, rec + ".hea")) as f:
        for line in f:
            if line.startswith("# Age:"):
                try:
                    age = int(line.split(":")[1].strip().split()[0])
                except ValueError:
                    pass
            if line.startswith("# Sex:"):
                sex = line.split(":")[1].strip()
    group = "young" if "y" in rec[2] else "older"
    return age, sex, group


def clean_rr(rr_ms, symbols):
    """Keep only intervals between two consecutive normal ('N') beats, in range,
    and without >20% jump vs the previous kept interval."""
    rr = np.asarray(rr_ms, dtype=float)
    ok = np.ones(len(rr), dtype=bool)
    ok &= (rr >= 300) & (rr <= 2000)
    # interval i is between beat i and beat i+1; both must be normal
    normal = np.array([s == "N" for s in symbols])
    ok &= normal[:-1] & normal[1:]
    rr = rr[ok]
    # drop >20% jumps (artifact / missed beat protection)
    keep = np.ones(len(rr), dtype=bool)
    keep[1:] = np.abs(np.diff(rr)) / rr[:-1] <= 0.20
    return rr[keep]


def hrv_metrics(rr_ms):
    rr = np.asarray(rr_ms, dtype=float)
    if len(rr) < 50:
        return None
    d = np.diff(rr)
    return {
        "mean_rr_ms": float(np.mean(rr)),
        "mean_hr_bpm": float(60000.0 / np.mean(rr)),
        "sdnn_ms": float(np.std(rr, ddof=1)),
        "rmssd_ms": float(np.sqrt(np.mean(d ** 2))),
        "pnn50_pct": float(100.0 * np.mean(np.abs(d) > 50)),
        "n_beats": int(len(rr) + 1),
    }


rows, win_rows = [], []
for rec in SUBJECTS:
    try:
        ann = wfdb.rdann(os.path.join(RAW, rec), "ecg")
        recinfo = wfdb.rdheader(os.path.join(RAW, rec))
    except Exception as e:
        print(f"SKIP {rec}: {e}", file=sys.stderr)
        continue
    fs = recinfo.fs
    samples = ann.sample
    symbols = list(ann.symbol)
    rr_ms = np.diff(samples) / fs * 1000.0
    rr = clean_rr(rr_ms, symbols)
    age, sex, group = parse_header(rec)
    m = hrv_metrics(rr)
    if m is None:
        print(f"SKIP {rec}: too few beats", file=sys.stderr)
        continue
    m.update({"subject": rec, "age": age, "sex": sex, "group": group,
              "duration_min": float(samples[-1] / fs / 60.0)})
    rows.append(m)

    # 5-minute windows, using the cleaned beat times is complex; instead split
    # the raw annotation sample stream into 5-min blocks and clean within each.
    win_len = int(5 * 60 * fs)
    for w0 in range(0, samples[-1] - win_len, win_len):
        idx = (samples >= w0) & (samples < w0 + win_len)
        s_win = samples[idx]
        sym_win = [s for s, k in zip(symbols, idx) if k]
        if len(s_win) < 200:
            continue
        rr_w = clean_rr(np.diff(s_win) / fs * 1000.0, sym_win)
        mw = hrv_metrics(rr_w)
        if mw is None:
            continue
        mw.update({"subject": rec, "group": group,
                   "window_start_min": float(w0 / fs / 60.0)})
        win_rows.append(mw)
    print(f"{rec}: {group} age={age} HR={m['mean_hr_bpm']:.1f} "
          f"RMSSD={m['rmssd_ms']:.1f} SDNN={m['sdnn_ms']:.1f} "
          f"n_windows={sum(1 for r in win_rows if r['subject'] == rec)}")

subj = pd.DataFrame(rows)
wins = pd.DataFrame(win_rows)
subj.to_csv(os.path.join(OUT, "subject_metrics.csv"), index=False)
wins.to_csv(os.path.join(OUT, "window_metrics.csv"), index=False)
print(f"\nsubjects: {len(subj)}, windows: {len(wins)}")
print(subj.groupby("group")[["mean_hr_bpm", "rmssd_ms", "sdnn_ms", "pnn50_pct"]].mean())

# ---------------------------------------------------------------- regressions
res = {}
subj["log_rmssd"] = np.log(subj["rmssd_ms"])
subj["log_sdnn"] = np.log(subj["sdnn_ms"])
subj["rmssd_per_rr"] = subj["rmssd_ms"] / subj["mean_rr_ms"]  # HR-corrected
subj["log_rmssd_per_rr"] = np.log(subj["rmssd_per_rr"])

def ols_r2(y, X):
    n = len(np.asarray(X[0], dtype=float))
    X = np.column_stack([np.ones(n)] + [np.asarray(c, dtype=float) for c in X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    yhat = X @ beta
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    return 1 - ss_res / ss_tot, beta

# 1b. Within each age group, and partial correlation controlling for age group
#     (age confounds the pooled correlation: older adults have lower HR *and*
#     much lower HRV, which suppresses the raw HR-HRV link).
def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])

young = subj[subj.group == "young"]
older = subj[subj.group == "older"]
is_old = (subj["group"] == "older").astype(float).values
r_young = pearson(young["mean_hr_bpm"], np.log(young["rmssd_ms"]))
r_older = pearson(older["mean_hr_bpm"], np.log(older["rmssd_ms"]))

def resid_on_age(v):
    X = np.column_stack([np.ones(len(v)), is_old])
    b_, *_ = np.linalg.lstsq(X, np.asarray(v, dtype=float), rcond=None)
    return np.asarray(v, dtype=float) - X @ b_

partial_r = pearson(resid_on_age(subj["mean_hr_bpm"]),
                    resid_on_age(subj["log_rmssd"]))
# partial R2: variance in log RMSSD explained by HR *beyond* age group
ss_age = float(np.sum(resid_on_age(subj["log_rmssd"]) ** 2))
X2 = np.column_stack([np.ones(len(subj)), is_old, subj["mean_hr_bpm"].values])
b2, *_ = np.linalg.lstsq(X2, subj["log_rmssd"].values, rcond=None)
ss_both = float(np.sum((subj["log_rmssd"].values - X2 @ b2) ** 2))
partial_r2 = 1 - ss_both / ss_age
r2_hr, beta = ols_r2(subj["log_rmssd"].values, [subj["mean_hr_bpm"].values])
r2_hr_age, _ = ols_r2(subj["log_rmssd"].values,
                      [subj["mean_hr_bpm"].values,
                       (subj["group"] == "older").astype(float).values])
r2_age, _ = ols_r2(subj["log_rmssd"].values,
                   [(subj["group"] == "older").astype(float).values])
r2_hr_sdnn, _ = ols_r2(subj["log_sdnn"].values, [subj["mean_hr_bpm"].values])
res["between_person"] = {
    "n_subjects": int(len(subj)),
    "pearson_r_logRMSSD_vs_HR": float(np.corrcoef(subj["mean_hr_bpm"], subj["log_rmssd"])[0, 1]),
    "R2_logRMSSD_from_HR": round(float(r2_hr), 3),
    "R2_logRMSSD_from_HR_and_agegroup": round(float(r2_hr_age), 3),
    "R2_logRMSSD_from_agegroup_only": round(float(r2_age), 3),
    "R2_logSDNN_from_HR": round(float(r2_hr_sdnn), 3),
    "slope_logRMSSD_per_bpm": round(float(beta[1]), 4),
    "pearson_r_within_young": round(r_young, 3),
    "pearson_r_within_older": round(r_older, 3),
    "partial_r_HR_vs_logRMSSD_controlling_agegroup": round(partial_r, 3),
    "partial_R2_HR_beyond_agegroup": round(float(partial_r2), 3),
}

# 2. The age gap in HRV, raw vs HR-adjusted
young = subj[subj.group == "young"]
older = subj[subj.group == "older"]
raw_gap = float(np.mean(np.log(young["rmssd_ms"])) - np.mean(np.log(older["rmssd_ms"])))
# residualize log RMSSD on HR, then compare group means of residuals
X = np.column_stack([np.ones(len(subj)), subj["mean_hr_bpm"].values])
b, *_ = np.linalg.lstsq(X, subj["log_rmssd"].values, rcond=None)
resid = subj["log_rmssd"].values - X @ b
adj_gap = float(np.mean(resid[subj.group.values == "young"])
                - np.mean(resid[subj.group.values == "older"]))
tt_raw = stats.ttest_ind(np.log(young["rmssd_ms"]), np.log(older["rmssd_ms"]))
tt_adj = stats.ttest_ind(resid[subj.group.values == "young"],
                         resid[subj.group.values == "older"])
# HR-corrected metric gap
tt_corr = stats.ttest_ind(np.log(young["rmssd_per_rr"]), np.log(older["rmssd_per_rr"]))
corr_gap = float(np.mean(np.log(young["rmssd_per_rr"])) - np.mean(np.log(older["rmssd_per_rr"])))
res["age_gap"] = {
    "raw_logRMSSD_gap_young_minus_older": round(raw_gap, 3),
    "raw_gap_ratio": round(float(np.exp(raw_gap)), 2),
    "raw_ttest_p": float(tt_raw.pvalue),
    "HR_adjusted_logRMSSD_gap": round(adj_gap, 3),
    "HR_adjusted_gap_ratio": round(float(np.exp(adj_gap)), 2),
    "HR_adjusted_ttest_p": float(tt_adj.pvalue),
    "pct_of_gap_explained_by_HR": round(100 * (1 - adj_gap / raw_gap), 1) if raw_gap else None,
    "HR_corrected_RMSSD_per_RR_gap_log": round(corr_gap, 3),
    "HR_corrected_gap_ratio": round(float(np.exp(corr_gap)), 2),
    "HR_corrected_ttest_p": float(tt_corr.pvalue),
}

# 3. Within-person: 5-min windows — do HRV wiggles track HR wiggles?
w = wins.copy()
w["log_rmssd"] = np.log(w["rmssd_ms"])
within_rs = []
for s, g in w.groupby("subject"):
    if len(g) >= 8 and g["mean_hr_bpm"].std() > 0.5:
        within_rs.append(np.corrcoef(g["mean_hr_bpm"], g["log_rmssd"])[0, 1])
# pooled within-subject (demeaned) correlation
w["hr_dm"] = w["mean_hr_bpm"] - w.groupby("subject")["mean_hr_bpm"].transform("mean")
w["lrm_dm"] = w["log_rmssd"] - w.groupby("subject")["log_rmssd"].transform("mean")
pooled_r = float(np.corrcoef(w["hr_dm"], w["lrm_dm"])[0, 1])
# pooled within-person slope: regress demeaned log RMSSD on demeaned HR
slope_w = float(np.sum(w["hr_dm"] * w["lrm_dm"]) / np.sum(w["hr_dm"] ** 2))
res["within_person"] = {
    "n_windows": int(len(w)),
    "median_within_subject_r_HR_vs_logRMSSD": round(float(np.median(within_rs)), 3),
    "mean_within_subject_r": round(float(np.mean(within_rs)), 3),
    "n_subjects_with_windows": int(len(within_rs)),
    "pooled_demeaned_r": round(pooled_r, 3),
    "frac_subjects_negative_r": round(float(np.mean(np.array(within_rs) < 0)), 2),
    "pooled_within_person_slope_logRMSSD_per_bpm": round(slope_w, 4),
    "pct_RMSSD_change_per_5bpm_HR_drop": round(100 * (np.exp(-slope_w * 5) - 1), 1),
}

# 4. Naive "recovery score" = z-scored RMSSD. How much of it is just HR?
z = (subj["log_rmssd"] - subj["log_rmssd"].mean()) / subj["log_rmssd"].std()
res["recovery_score"] = {
    "corr_zRMSSD_vs_HR": round(float(np.corrcoef(subj["mean_hr_bpm"], z)[0, 1]), 3),
    "R2_of_recovery_score_from_HR": round(float(np.corrcoef(subj["mean_hr_bpm"], z)[0, 1] ** 2), 3),
    "corr_zRMSSD_vs_age": round(float(np.corrcoef(subj["age"], z)[0, 1]), 3),
}

# 5. Stability: resting HR vs RMSSD day-to-day style — here: coefficient of
#    variation across 5-min windows within a subject (same 2 h, resting).
cv = w.groupby("subject").agg(hr_cv=("mean_hr_bpm", lambda s: s.std() / s.mean()),
                              rmssd_cv=("rmssd_ms", lambda s: s.std() / s.mean()))
res["stability"] = {
    "median_within_subject_CV_resting_HR_pct": round(float(100 * cv["hr_cv"].median()), 1),
    "median_within_subject_CV_RMSSD_pct": round(float(100 * cv["rmssd_cv"].median()), 1),
}

with open(os.path.join(OUT, "regression_results.json"), "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
