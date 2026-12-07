#!/usr/bin/env python3
"""Charts for The HRV Illusion (build #87). Reads output/*.csv/json from analyze.py."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "output")
CH = os.path.join(ROOT, "charts")
os.makedirs(CH, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": "#555555", "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": "#e0e0e0", "grid.linewidth": 0.7,
    "figure.dpi": 150,
})
YOUNG, OLDER = "#2a7f62", "#c25e3a"

subj = pd.read_csv(os.path.join(OUT, "subject_metrics.csv"))
wins = pd.read_csv(os.path.join(OUT, "window_metrics.csv"))
with open(os.path.join(OUT, "regression_results.json")) as f:
    res = json.load(f)

# -- Chart 1: log RMSSD vs resting HR, per-group regression lines --------------
# The pooled correlation is misleading (r = -0.26): age confounds it, because
# older adults have LOWER heart rate and much LOWER HRV. Within each age
# group the link is r ~ -0.59. So draw one line per group, not one pooled line.
fig, ax = plt.subplots(figsize=(8.2, 5.6))
for g, c, m in (("young", YOUNG, "o"), ("older", OLDER, "s")):
    d = subj[subj.group == g]
    ax.scatter(d["mean_hr_bpm"], np.log(d["rmssd_ms"]), c=c, marker=m, s=64,
               edgecolor="white", linewidth=0.7,
               label=f"{g} (n={len(d)})", zorder=3)
    b_, a_ = np.polyfit(d["mean_hr_bpm"], np.log(d["rmssd_ms"]), 1)
    xs = np.linspace(d["mean_hr_bpm"].min() - 2, d["mean_hr_bpm"].max() + 2, 50)
    ax.plot(xs, a_ + b_ * xs, color=c, lw=1.8, ls="--", zorder=2)
ax.text(0.03, 0.97,
        "Within your age group, resting heart rate is a strong predictor of HRV\n"
        f"(r = {res['between_person']['pearson_r_within_young']:.2f} young, "
        f"{res['between_person']['pearson_r_within_older']:.2f} older;\n"
        f"partial r = {res['between_person']['partial_r_HR_vs_logRMSSD_controlling_agegroup']:.2f} controlling for age).\n"
        "The pooled r of -0.26 is an artifact: older adults have lower HR\nand much lower HRV, so age hides the link.",
        transform=ax.transAxes, va="top", ha="left", fontsize=10.5,
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#bbbbbb", alpha=0.95))
ax.set_xlabel("Resting heart rate (bpm, whole 2-h recording)")
ax.set_ylabel("log RMSSD (ms) — the standard HRV metric")
ax.set_title("Between people, HRV is not just heart rate — but it is not independent of it either",
             fontsize=12, fontweight="bold", pad=12)
ax.legend(frameon=False, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(CH, "01_rmssd_vs_hr.png"), bbox_inches="tight")
plt.close(fig)

# -- Chart 2: the age gap in HRV, raw vs heart-rate-adjusted ------------------
gap = res["age_gap"]
fig, ax = plt.subplots(figsize=(8.2, 4.6))
labels = ["Raw gap\n(young vs older)", "After adjusting\nfor heart rate", "HR-corrected metric\n(RMSSD / mean RR)"]
vals = [gap["raw_gap_ratio"], gap["HR_adjusted_gap_ratio"], gap["HR_corrected_gap_ratio"]]
colors = [OLDER, "#7a7a7a", YOUNG]
bars = ax.bar(labels, vals, color=colors, width=0.55, edgecolor="white")
ax.axhline(1.0, color="#222222", lw=1.2, ls="--")
for b_, v in zip(bars, vals):
    ax.text(b_.get_x() + b_.get_width() / 2, v + 0.06, f"{v:.2f}x",
            ha="center", fontsize=12, fontweight="bold")
ax.set_ylabel("Young / older RMSSD ratio")
ax.set_ylim(0, max(vals) * 1.25)
ax.set_title("The age gap in HRV is real — heart rate was hiding part of it, not causing it",
             fontsize=12, fontweight="bold", pad=12)
ax.text(0.99, 0.96, "Older adults have slightly LOWER heart rate,\nso adjusting for HR makes the gap BIGGER (2.14x to 2.32x)",
        transform=ax.transAxes, va="top", ha="right", fontsize=11,
        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#bbbbbb", alpha=0.95))
fig.tight_layout()
fig.savefig(os.path.join(CH, "02_age_gap.png"), bbox_inches="tight")
plt.close(fig)

# -- Chart 3: within-person — two example subjects, 5-min windows ------------
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.4), sharey=True)
examples = []
for g in ("young", "older"):
    cand = wins[wins.group == g].groupby("subject").size()
    # pick the subject with the most windows and widest HR range
    best, best_range = None, -1
    for s in cand.index:
        d = wins[wins.subject == s]
        rng = d["mean_hr_bpm"].max() - d["mean_hr_bpm"].min()
        if rng > best_range:
            best, best_range = s, rng
    examples.append((best, g))
for ax, (s, g) in zip(axes, examples):
    d = wins[wins.subject == s].sort_values("window_start_min")
    r = np.corrcoef(d["mean_hr_bpm"], np.log(d["rmssd_ms"]))[0, 1]
    ax.scatter(d["mean_hr_bpm"], np.log(d["rmssd_ms"]), c=(YOUNG if g == "young" else OLDER),
               s=42, edgecolor="white", linewidth=0.6, zorder=3)
    b_, a_ = np.polyfit(d["mean_hr_bpm"], np.log(d["rmssd_ms"]), 1)
    xs = np.linspace(d["mean_hr_bpm"].min(), d["mean_hr_bpm"].max(), 50)
    ax.plot(xs, a_ + b_ * xs, color="#222222", lw=1.5, ls="--")
    ax.set_xlabel("Heart rate in 5-min window (bpm)")
    ax.set_title(f"{s} ({g}), r = {r:.2f}", fontsize=11, fontweight="bold")
axes[0].set_ylabel("log RMSSD in 5-min window")
fig.suptitle("Inside one person, minute to minute: when heart rate dips, HRV rises",
             fontsize=12, fontweight="bold", y=1.02)
fig.tight_layout()
fig.savefig(os.path.join(CH, "03_within_person.png"), bbox_inches="tight")
plt.close(fig)

# -- Chart 4: variance decomposition of log RMSSD ------------------------------
# Age alone 42%, HR alone 7%, together 62%: more than the sum, because age
# and HR suppress each other (older = lower HR but much lower HRV).
fig, ax = plt.subplots(figsize=(8.2, 4.4))
cats = ["Age group alone", "Heart rate alone", "Age group +\nheart rate together"]
vals = [100 * res["between_person"]["R2_logRMSSD_from_agegroup_only"],
        100 * res["between_person"]["R2_logRMSSD_from_HR"],
        100 * res["between_person"]["R2_logRMSSD_from_HR_and_agegroup"]]
bars = ax.barh(cats, vals, color=["#7a7a7a", OLDER, YOUNG], height=0.55, edgecolor="white")
ax.set_xlim(0, 100)
ax.set_xlabel("% of between-person variance in log RMSSD explained")
for b_, v in zip(bars, vals):
    ax.text(v + 1.5, b_.get_y() + b_.get_height() / 2, f"{v:.0f}%",
            va="center", fontsize=12, fontweight="bold")
ax.set_title("What actually explains why one person's HRV differs from another's",
             fontsize=12, fontweight="bold", pad=12)
ax.text(0.98, 0.06, "Together they explain more than the sum (42 + 7 < 62):\nage and heart rate suppress each other.",
        transform=ax.transAxes, va="bottom", ha="right", fontsize=10.5,
        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#bbbbbb", alpha=0.95))
fig.tight_layout()
fig.savefig(os.path.join(CH, "04_variance_decomposition.png"), bbox_inches="tight")
plt.close(fig)

print("charts written:", sorted(os.listdir(CH)))
