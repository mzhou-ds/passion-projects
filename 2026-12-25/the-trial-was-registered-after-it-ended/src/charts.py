"""Charts for the registry audit. Reads output/analysis_set.csv.gz."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
})
COLORS = {
    ("supplement", "Industry"): "#c0392b",
    ("supplement", "Academic/other"): "#e67e22",
    ("pharma", "Industry"): "#2471a3",
    ("pharma", "Academic/other"): "#7fb3d5",
}
LABELS = {
    ("supplement", "Industry"): "Supplement, industry",
    ("supplement", "Academic/other"): "Supplement, academic",
    ("pharma", "Industry"): "Pharma, industry",
    ("pharma", "Academic/other"): "Pharma, academic",
}
GROUPS = list(COLORS)


def wilson(k, n):
    p, z = k / n, 1.96
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)
    print(name)


def main():
    df = pd.read_csv(ROOT / "output" / "analysis_set.csv.gz", low_memory=False)
    for c in ["start_date", "primary_completion_date", "first_post_date"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")

    # 1. Results posting, due >= 2 years
    due2 = df[(df["status"] == "COMPLETED")
              & (df["primary_completion_date"] <= "2024-12-25")]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for i, gkey in enumerate(GROUPS):
        g = due2[(due2.cohort == gkey[0]) & (due2.sponsor_group == gkey[1])]
        k, n = int(g["has_results"].sum()), len(g)
        lo, hi = wilson(k, n)
        ax.bar(i, k / n, color=COLORS[gkey], width=0.62)
        ax.errorbar(i, k / n, yerr=[[k / n - lo], [hi - k / n]], color="black", capsize=4, lw=1)
        ax.text(i, hi + 0.02, f"{k}/{n}\n{k/n:.0%}", ha="center", fontsize=9)
    ax.set_xticks(range(len(GROUPS)), [LABELS[g] for g in GROUPS], rotation=12, ha="right")
    ax.set_ylabel("Share with results posted on ClinicalTrials.gov")
    ax.set_ylim(0, 0.62)
    ax.set_title("Finished at least 2 years ago. Results posted?\n"
                 "Completed trials, primary completion on/before 2024-12-25", loc="left")
    save(fig, "01_results_posted.png")

    # 2. Registration lag ECDF, clipped
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for gkey in GROUPS:
        g = df[(df.cohort == gkey[0]) & (df.sponsor_group == gkey[1])]
        x = np.sort(g["reg_lag_days"].clip(-730, 1095).dropna())
        y = np.arange(1, len(x) + 1) / len(x)
        ax.plot(x, y, color=COLORS[gkey], lw=2, label=LABELS[gkey])
    ax.axvline(0, color="black", lw=1, ls="--")
    ax.annotate("trial start", xy=(8, 0.06), fontsize=9)
    ax.set_xlabel("Days from trial start to first registration post (clipped)")
    ax.set_ylabel("Cumulative share of trials")
    ax.set_title("Registration is supposed to happen before enrollment starts", loc="left")
    ax.legend(frameon=False, fontsize=9)
    save(fig, "02_registration_lag.png")

    # 3. FDA flag mechanism, two panels
    due = df[(df["status"] == "COMPLETED")
             & (df["primary_completion_date"] <= "2025-12-25")]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    for ax, cohort in zip(axes, ["supplement", "pharma"]):
        for i, flag in enumerate([False, True]):
            g = due[(due.cohort == cohort) & (due.fda_regulated_drug == flag)]
            k, n = int(g["has_results"].sum()), len(g)
            lo, hi = wilson(k, n)
            ax.bar(i, k / n, color="#c0392b" if cohort == "supplement" else "#2471a3",
                   alpha=0.45 if not flag else 1.0, width=0.6)
            ax.errorbar(i, k / n, yerr=[[k / n - lo], [hi - k / n]], color="black", capsize=4, lw=1)
            ax.text(i, hi + 0.02, f"{k}/{n}\n{k/n:.0%}", ha="center", fontsize=9)
        ax.set_xticks([0, 1], ["Not FDA-\nregulated drug", "FDA-regulated\ndrug"])
        ax.set_title(cohort.capitalize() + " cohort")
        ax.set_ylim(0, 0.8)
    axes[0].set_ylabel("Results posted (due >= 12 months)")
    fig.suptitle("One checkbox predicts whether you ever see the results", x=0.02, ha="left", fontsize=12)
    save(fig, "03_fda_flag.png")

    # 4. Detectable effect size distribution
    fig, ax = plt.subplots(figsize=(8, 4.4))
    bins = np.linspace(0, 1.6, 33)
    for gkey in GROUPS:
        g = df[(df.cohort == gkey[0]) & (df.sponsor_group == gkey[1])]
        ax.hist(g["mde_d"].clip(upper=1.6), bins=bins, histtype="step", lw=2,
                density=True, color=COLORS[gkey], label=LABELS[gkey])
        ax.axvline(g["mde_d"].median(), color=COLORS[gkey], lw=1, ls=":")
    ax.axvline(0.5, color="grey", lw=1, ls="--")
    ax.annotate("Cohen's d = 0.5\n(a medium effect)", xy=(0.53, ax.get_ylim()[1] * 0.82), fontsize=9)
    ax.set_xlabel("Smallest effect the trial can detect at 80% power (Cohen's d, two equal arms)")
    ax.set_ylabel("Density")
    ax.set_title("The median supplement trial can only see a large effect", loc="left")
    ax.legend(frameon=False, fontsize=9)
    save(fig, "04_detectable_effect.png")

    # 5. Per-molecule scatter
    mol = pd.read_csv(ROOT / "output" / "per_molecule.csv")
    mol = mol[mol["due_n"] >= 10]
    fig, ax = plt.subplots(figsize=(8.6, 5))
    for cohort, color in [("supplement", "#c0392b"), ("pharma", "#2471a3")]:
        g = mol[mol.cohort == cohort]
        ax.scatter(g["reg_after_pc"] * 100, g["results_rate"] * 100,
                   s=g["n"] * 1.6, color=color, alpha=0.65, label=cohort.capitalize())
        for _, r in g.iterrows():
            ax.annotate(r["molecule"], (r["reg_after_pc"] * 100, r["results_rate"] * 100),
                        fontsize=8, xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel("Registered after primary completion (%)")
    ax.set_ylabel("Due trials with results posted (%)")
    ax.set_title("Every molecule on the shelf, same registry\n(bubble size = trials since 2018)", loc="left")
    ax.legend(frameon=False)
    save(fig, "05_per_molecule.png")

    # 6. Era trends
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
    trend = df[df["start_year"].between(2018, 2025)].groupby(
        ["start_year", "cohort"])["registered_after_start"].mean().unstack()
    for cohort, color in [("supplement", "#c0392b"), ("pharma", "#2471a3")]:
        axes[0].plot(trend.index, trend[cohort] * 100, marker="o", color=color, label=cohort.capitalize())
    axes[0].set_title("Registered after start, by start year")
    axes[0].set_ylabel("% of trials")
    axes[0].legend(frameon=False)
    res = due[due["pc_year"].between(2018, 2024)].groupby(
        ["pc_year", "cohort"])["has_results"].mean().unstack()
    for cohort, color in [("supplement", "#c0392b"), ("pharma", "#2471a3")]:
        axes[1].plot(res.index, res[cohort] * 100, marker="o", color=color, label=cohort.capitalize())
    axes[1].set_title("Results posted, by primary-completion year")
    axes[1].set_ylabel("% of due trials")
    save(fig, "06_era_trends.png")


if __name__ == "__main__":
    main()
