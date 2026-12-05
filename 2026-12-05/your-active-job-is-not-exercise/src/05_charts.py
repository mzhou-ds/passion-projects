"""05_charts.py — figures for 'Your Active Job Is Not Exercise'.

Reads data/results.json, data/checks.json, data/analytic.csv, data/km_groups.csv.
Writes charts/fig1..fig6.png and data/table1.csv.

Palette: leisure = teal, work = amber, transport = grey. All effects are
shown per 500 MET-min/week unless noted.
"""
import json
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

TEAL = "#0F766E"
AMBER = "#D97706"
GREY = "#6B7280"
INK = "#111827"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": "#9CA3AF", "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.titlesize": 13, "axes.titleweight": "bold",
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.dpi": 150, "savefig.bbox": "tight",
})

res = json.load(open(os.path.join(DATA, "results.json")))
df = pd.read_csv(os.path.join(DATA, "analytic.csv"))
A = df[df.sample_A == 1].copy()
C = df[df.sample_C == 1].copy()
CATS = ["0", "1-499", "500-999", "1000+"]
CAT_LABELS = ["0", "1-499", "500-999", "1,000+"]

# ---------------------------------------------------------------- fig 1
w = res["weighted"]
fig, ax = plt.subplots(figsize=(7.5, 3.6))
vals = [w["meet_guideline_total"] * 100, w["meet_guideline_leisure"] * 100]
bars = ax.barh(["All activity\n(work + leisure + transport)",
                "Leisure activity only"],
               vals, color=[GREY, TEAL], height=0.55)
ax.set_xlim(0, 100)
ax.set_xlabel("Employed US adults meeting the 500 MET-min/week guideline (%)")
ax.set_title("Most 'active' Americans are active at work, not at play")
for b, v in zip(bars, vals):
    ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%",
            va="center", fontsize=12, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
plt.savefig(os.path.join(CHARTS, "fig1_guideline_gap.png"))
plt.close()

# ------------------------------------------------------- fig 2: dose-response
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
for ax, outcome, title, unit in [
        (axes[0], "pulse", "Resting pulse (bpm)", "bpm"),
        (axes[1], "hba1c", "HbA1c (%)", "%")]:
    dr = res["dose_response"][outcome]
    x = np.arange(4)
    for key, color, label in [("leisure", TEAL, "Leisure"),
                              ("work", AMBER, "Work")]:
        m = np.array([dr[key]["means"][c] for c in CATS])
        s = np.array([dr[key]["se"][c] for c in CATS])
        ax.errorbar(x, m, yerr=1.96 * s, marker="o", color=color,
                    label=label, capsize=3, linewidth=2)
    ax.set_xticks(x)
    ax.set_xticklabels(CAT_LABELS)
    ax.set_xlabel("MET-min/week in that domain")
    ax.set_title(title)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.7)
    ax.set_axisbelow(True)
axes[0].legend(frameon=False, loc="lower left")
fig.suptitle("Leisure activity shows a dose-response. Work activity is flat.",
             fontsize=13, fontweight="bold", y=1.02)
plt.savefig(os.path.join(CHARTS, "fig2_dose_response.png"))
plt.close()

# ------------------------------------------- fig 3: standardized coefficients
# Benefit orientation: flip sign so right = healthier for every outcome.
ROWS = [
    ("pulse", "Resting pulse", -1),
    ("hdl", "HDL cholesterol", +1),
    ("waist", "Waist", -1),
    ("bmi", "BMI", -1),
    ("sbp", "Systolic BP", -1),
    ("risk_count", "Metabolic risk count", -1),
    ("srh", "Self-rated health", -1),
]
SD = {c: A[c].std() for c in ["pulse", "hdl", "waist", "bmi", "sbp",
                              "risk_count", "srh"]}
fig, ax = plt.subplots(figsize=(8.5, 5.2))
ypos = np.arange(len(ROWS))[::-1]
for yi, (col, label, sign) in zip(ypos, ROWS):
    b = res["biomarkers"][col]["bmi_adj"]
    sd = SD[col]
    for key, color, off in [("leis500", TEAL, 0.18), ("work500", AMBER, -0.18)]:
        beta = sign * b[key]["beta"] / sd
        lo = sign * b[key]["lo"] / sd
        hi = sign * b[key]["hi"] / sd
        lo, hi = min(lo, hi), max(lo, hi)
        ax.errorbar(beta, yi + off, xerr=[[beta - lo], [hi - beta]],
                    marker="o", color=color, capsize=3, linewidth=1.6,
                    markersize=6)
ax.set_yticks(ypos)
ax.set_yticklabels([r[1] for r in ROWS])
ax.axvline(0, color=INK, linewidth=1)
ax.set_xlabel("Health benefit per 500 MET-min/week (outcome SDs) — right is better")
ax.set_title("Same 500 MET-minutes. Different body.")
from matplotlib.lines import Line2D
ax.legend([Line2D([0], [0], marker="o", color=TEAL, linestyle=""),
           Line2D([0], [0], marker="o", color=AMBER, linestyle="")],
          ["Leisure activity", "Work activity"], frameon=False, loc="upper left")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", color="#E5E7EB", linewidth=0.7)
ax.set_axisbelow(True)
plt.savefig(os.path.join(CHARTS, "fig3_coefficients.png"))
plt.close()

# ---------------------------------------------- fig 4: equal-total comparison
et = res["equal_total"]
fig, ax = plt.subplots(figsize=(8.5, 5.6))
fig.subplots_adjust(bottom=0.30)
rows4 = [("pulse", "Resting pulse", -1), ("hdl", "HDL cholesterol", +1),
         ("waist", "Waist", -1), ("bmi", "BMI", -1),
         ("risk_count", "Metabolic risk count", -1),
         ("srh", "Self-rated health", -1)]
ypos = np.arange(len(rows4))[::-1]
for yi, (col, label, sign) in zip(ypos, rows4):
    v = et[col]
    sd = SD[col]
    beta = sign * v["beta_work_dom"] / sd
    lo = sign * v["lo"] / sd
    hi = sign * v["hi"] / sd
    lo, hi = min(lo, hi), max(lo, hi)
    sig = "  *" if (lo > 0 or hi < 0) else ""
    ax.errorbar(beta, yi, xerr=[[beta - lo], [hi - beta]], marker="o",
                color=AMBER, capsize=3, linewidth=1.6, markersize=7)
    ax.text(0.62, yi, label + sig, va="center", fontsize=11)
ax.set_yticks([])
ax.axvline(0, color=INK, linewidth=1)
ax.set_xlim(-0.65, 0.65)
ax.set_xlabel("Work-dominant minus leisure-dominant health (outcome SDs) — right = work group healthier")
ax.set_title("Same top-third activity volume — and the work group is still not healthier")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", color="#E5E7EB", linewidth=0.7)
ax.set_axisbelow(True)
fig.text(0.08, 0.02,
         "Work-dominant median total: 9,420 MET-min/wk. Leisure-dominant median total: 5,040 MET-min/wk.\n"
         "* = 95% CI excludes zero. All models adjust for age, sex, race, education, income, smoking,\n"
         "alcohol, baseline CVD/cancer, and BMI (except BMI/waist models).",
         fontsize=9.5, color=GREY, va="bottom")
plt.savefig(os.path.join(CHARTS, "fig4_equal_total.png"))
plt.close()

# ------------------------------------------------------- fig 5: Kaplan-Meier
km = pd.read_csv(os.path.join(DATA, "km_groups.csv"))
B = df[df.sample_B == 1].merge(km, on="SEQN")
B["fu_years"] = B.fu_months / 12
order = ["leisure only", "both", "neither", "work only"]
colors = {"leisure only": TEAL, "both": "#059669", "neither": GREY,
          "work only": AMBER}
labels = {"leisure only": "Leisure only (n=1,294)",
          "both": "Both (n=810)",
          "neither": "Neither (n=1,987)",
          "work only": "Work only (n=1,204)"}
fig, ax = plt.subplots(figsize=(8.5, 5.4))
fig.subplots_adjust(bottom=0.26)
for g in order:
    sub = B[B.group == g]
    kmf = KaplanMeierFitter()
    kmf.fit(sub.fu_years, sub.died)
    ax.step(kmf.survival_function_.index, kmf.survival_function_.values[:, 0],
            where="post", color=colors[g], label=labels[g], linewidth=2)
ax.set_ylim(0.94, 1.0)
ax.set_xlim(0, 9.5)
ax.set_xlabel("Years since NHANES interview")
ax.set_ylabel("Survival (all-cause)")
ax.set_title("Raw survival favors leisure-only — but read the fine print")
ax.legend(frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E5E7EB", linewidth=0.7)
ax.set_axisbelow(True)
fig.text(0.08, 0.02,
        "Unadjusted. The work-only group is poorer (median income-to-poverty 1.8 vs 3.8)\n"
        "and sicker at baseline (4.6% vs 1.9% with CVD). Adjusted Cox models find\n"
        "no significant mortality association for either domain (see fig 6).",
        fontsize=9.5, color=GREY, va="bottom")
plt.savefig(os.path.join(CHARTS, "fig5_km.png"))
plt.close()

# ------------------------------------------------- fig 6: mortality HR forest
fig, ax = plt.subplots(figsize=(8.5, 4.4))
models = [("all_cause", "All-cause (main)"),
          ("no_baseline_disease", "All-cause, no baseline CVD/cancer"),
          ("age40_69", "All-cause, age 40-69"),
          ("cvd", "CVD death")]
ypos = np.arange(len(models))[::-1]
for yi, (key, label) in zip(ypos, models):
    m = res["mortality"][key]
    if "error" in m:
        ax.text(1.0, yi, label + " — did not converge", va="center")
        continue
    for k, color, off in [("leis500", TEAL, 0.18), ("work500", AMBER, -0.18)]:
        v = m[k]
        ax.errorbar(v["hr"], yi + off,
                    xerr=[[v["hr"] - v["lo"]], [v["hi"] - v["hr"]]],
                    marker="o", color=color, capsize=3, linewidth=1.6,
                    markersize=6)
    ax.text(0.955, yi, label, va="center", ha="right", fontsize=11)
ax.set_yticks([])
ax.axvline(1.0, color=INK, linewidth=1)
ax.set_xscale("log")
ax.set_xlim(0.94, 1.07)
ax.set_xlabel("Hazard ratio per 500 MET-min/week (log scale) — left is better")
ax.set_title("Mortality: underpowered and inconclusive for both domains")
from matplotlib.lines import Line2D
ax.legend([Line2D([0], [0], marker="o", color=TEAL, linestyle=""),
           Line2D([0], [0], marker="o", color=AMBER, linestyle="")],
          ["Leisure activity", "Work activity"], frameon=False, loc="lower right")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.grid(axis="x", color="#E5E7EB", linewidth=0.7)
ax.set_axisbelow(True)
plt.savefig(os.path.join(CHARTS, "fig6_mortality_hr.png"))
plt.close()

# ------------------------------------------------------------- table 1
t1 = A.copy()
t1["leis_group"] = pd.cut(t1.leis_met, [-1, 0, 500, np.inf],
                          labels=["No leisure", "Some leisure (<500)", "Leisure 500+"])
t1["work_group"] = pd.cut(t1.work_met, [-1, 0, 500, np.inf],
                          labels=["No work activity", "Some work (<500)", "Work 500+"])
rows = []
for col, name in [("leis_group", "Leisure activity"), ("work_group", "Work activity")]:
    for g, sub in t1.groupby(col, observed=True):
        rows.append({
            "grouping": name, "group": str(g), "n": len(sub),
            "age_median": round(sub.age.median(), 1),
            "pct_male": round(100 * sub.male.mean(), 1),
            "income_pir_median": round(sub.income_pir.median(), 2),
            "pulse_mean": round(sub.pulse.mean(), 1),
            "sbp_mean": round(sub.sbp.mean(), 1),
            "bmi_mean": round(sub.bmi.mean(), 1),
            "waist_mean": round(sub.waist.mean(), 1),
            "hdl_mean": round(sub.hdl.mean(), 1),
            "hba1c_mean": round(sub.hba1c.mean(), 2),
            "total_met_median": round(sub.total_met.median()),
        })
pd.DataFrame(rows).to_csv(os.path.join(DATA, "table1.csv"), index=False)
print("charts done:", sorted(os.listdir(CHARTS)))
print("table1 rows:", len(rows))
