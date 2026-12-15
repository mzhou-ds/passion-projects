"""Charts for build #97. Reads data/ tables written by 02_analysis.py."""
import ast
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CHARTS = os.path.join(HERE, "..", "charts")
os.makedirs(CHARTS, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})
TEAL, RUST, GREY = "#1b7f79", "#c7512c", "#8a8a8a"
LABELS = {"protein": "Protein", "sugar": "Sugar", "fiber": "Fiber",
          "satfat": "Saturated fat", "sodium": "Sodium",
          "potassium": "Potassium", "alcohol": "Alcohol",
          "caffeine": "Caffeine", "calcium": "Calcium", "folate": "Folate"}


def parse_ci(s):
    try:
        v = ast.literal_eval(s)
        return v if v[0] is not None else [np.nan, np.nan]
    except Exception:
        return [np.nan, np.nan]


def main():
    clock = pd.read_csv(os.path.join(DATA, "assimilation_clock.csv"))
    summary = json.load(open(os.path.join(DATA, "summary.json")))

    # 1. % of arrival gap closed: 30 years vs one generation
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharex=True)
    for ax, eth, title in zip(axes, ["Asian", "Hisp"],
                              ["Asian immigrants", "Hispanic immigrants"]):
        keep = summary["main"][eth]["nutrients_kept"]
        d = clock[(clock.ethnicity == eth) & clock.nutrient.isin(keep)].copy()
        d = d.sort_values("pct_closed_gen2")
        y = np.arange(len(d))
        for col, color, off, lab in [
                ("pct_closed_30y", TEAL, -0.2, "After 30 years in the US"),
                ("pct_closed_gen2", RUST, 0.2, "US-born generation")]:
            vals = d[col].clip(-20, 130)
            cis = np.array([parse_ci(s) for s in d[col + "_ci"]])
            err = np.vstack([np.clip(vals - cis[:, 0], 0, 60),
                             np.clip(cis[:, 1] - vals, 0, 60)])
            ax.barh(y + off, vals, height=0.38, color=color, label=lab)
            ax.errorbar(vals, y + off, xerr=err, fmt="none",
                        ecolor="black", elinewidth=0.7, capsize=2)
        ax.set_yticks(y, [LABELS[n] for n in d.nutrient])
        ax.axvline(100, color=GREY, ls="--", lw=1)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_title(title)
        ax.set_xlabel("% of arrival gap vs US-born White adults closed")
        ax.set_xlim(-25, 145)
    axes[0].legend(frameon=False, loc="lower right", fontsize=8.5)
    fig.suptitle("30 years closes a third of the gap. One generation "
                 "closes most of it.", fontsize=13, y=1.0)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "01_thirty_years_vs_generation.png"),
                bbox_inches="tight")
    plt.close(fig)

    # 2. Years-to-close clock (log scale)
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    rows = []
    for eth, color, marker in [("Asian", TEAL, "o"), ("Hisp", RUST, "s")]:
        keep = summary["main"][eth]["nutrients_kept"]
        d = clock[(clock.ethnicity == eth) & clock.nutrient.isin(keep)]
        rows.append(d.assign(color=color, marker=marker, eth=eth))
    alln = ["fiber", "folate", "sugar", "satfat", "sodium", "potassium",
            "alcohol", "calcium", "caffeine", "protein"]
    ypos = {n: i for i, n in enumerate(alln)}
    for d in rows:
        for _, r in d.iterrows():
            lo, hi = parse_ci(r.years_to_close_ci)
            x = min(r.years_to_close, 400)
            ax.errorbar(x, ypos[r.nutrient] + (0.16 if r.eth == "Asian"
                                               else -0.16),
                        xerr=[[max(x - lo, 0)], [min(hi, 400) - x]],
                        fmt=r.marker, color=r.color, ecolor=r.color,
                        elinewidth=0.8, capsize=2, ms=5)
    ax.set_yticks(range(len(alln)), [LABELS[n] for n in alln])
    ax.set_xscale("log")
    ax.set_xticks([25, 50, 100, 200, 400], ["25", "50", "100", "200", "400+"])
    ax.axvline(30, color=GREY, ls="--", lw=1)
    ax.text(30.7, len(alln) - 0.4, "30 years", color=GREY, fontsize=9)
    ax.axvline(80, color=GREY, ls=":", lw=1)
    ax.text(82, len(alln) - 0.4, "a lifetime", color=GREY, fontsize=9)
    ax.set_xlabel("Years of US residence to fully close the arrival gap "
                  "(linear clock, log scale; whiskers = PSU-bootstrap 95% CI)")
    ax.set_title("The assimilation clock runs past a lifetime\n"
                 "teal = Asian, rust = Hispanic", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "02_assimilation_clock.png"),
                bbox_inches="tight")
    plt.close(fig)

    # 3. Median gap-remaining trajectory + generation marker
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    years = np.array([0, 10, 20, 30, 40])
    for eth, color, lab in [("Asian", TEAL, "Asian"), ("Hisp", RUST,
                                                     "Hispanic")]:
        keep = summary["main"][eth]["nutrients_kept"]
        d = clock[(clock.ethnicity == eth) & clock.nutrient.isin(keep)]
        rem = np.array([[100 * (r.gap0 + r.slope_per_decade * t / 10)
                         / r.gap0 for t in years] for _, r in d.iterrows()])
        med = np.median(rem, axis=0)
        q1, q3 = np.percentile(rem, [25, 75], axis=0)
        ax.plot(years, med, color=color, lw=2.5, marker="o",
                label=f"{lab}: median nutrient")
        ax.fill_between(years, q1, q3, color=color, alpha=0.15)
        gen2 = 100 - summary["main"][eth]["median_pct_closed_gen2"]
        ax.scatter([47], [gen2], color=color, s=110, marker="*",
                   edgecolor="black", zorder=5)
        ax.annotate(f"{lab} US-born\n{gen2:.0f}% remains", (47, gen2),
                    textcoords="offset points", xytext=(8, -4), fontsize=9)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks([0, 10, 20, 30, 40, 47],
                  ["arrival", "10y", "20y", "30y", "40y", "generation"])
    ax.set_ylabel("% of arrival diet gap remaining (median nutrient)")
    ax.set_title("Residence erodes the gap slowly.\nBirthplace jumps it.",
                 fontsize=12)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "03_gap_trajectory.png"),
                bbox_inches="tight")
    plt.close(fig)

    # 4. Food markers (age/sex-standardized, per person-day)
    kcal = pd.read_csv(os.path.join(DATA, "food_groups_kcal.csv")).set_index(
        "subgroup")
    sod = pd.read_csv(os.path.join(DATA, "food_groups_sodium.csv")).set_index(
        "subgroup")
    fib = pd.read_csv(os.path.join(DATA, "food_groups_fiber.csv")).set_index(
        "subgroup")
    panels = [
        ("Pasta, rice, cooked cereals\n(kcal/day)", kcal,
         "Pasta, rice, cooked cereals"),
        ("Cured-meat sodium\n(mg/day)", sod, "Cured meats"),
        ("Cheese sodium\n(mg/day)", sod, "Cheese"),
        ("Legume fiber\n(g/day)", fib, "Legumes"),
    ]
    order = ["Asian_FB<10y", "Asian_FB20y+", "Asian_US", "White_US"]
    xlab = ["Asian FB\n<10y", "Asian FB\n20y+", "Asian\nUS-born",
            "White\nUS-born"]
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.2))
    for ax, (title, tab, col) in zip(axes, panels):
        vals = [tab.loc[o, col] for o in order]
        ax.bar(range(4), vals, color=[TEAL, "#5aa9a3", RUST, GREY])
        for i, v in enumerate(vals):
            ax.text(i, v, f"{v:.0f}" if v >= 10 else f"{v:.1f}",
                    ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(4), xlab, fontsize=8.5)
        ax.set_title(title, fontsize=10.5)
        ax.set_ylim(0, max(vals) * 1.18)
    fig.suptitle("The foods tell the same story: rice fades slowly, "
                 "cured meat and cheese arrive with the second generation",
                 fontsize=12, y=1.04)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "04_food_markers.png"),
                bbox_inches="tight")
    plt.close(fig)

    # 5. BMI by duration bin (standardized) + generation
    dur = pd.read_csv(os.path.join(DATA, "duration_bins.csv")).set_index(
        "subgroup")
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    bins = ["<5y", "5-10y", "10-20y", "20-30y", "30y+"]
    for eth, color, lab in [("Asian", TEAL, "Asian"), ("Hisp", RUST,
                                                     "Hispanic")]:
        vals = [dur.loc[f"{eth}_FB_{b}", "bmi"] for b in bins]
        ax.plot(range(5), vals, color=color, lw=2.5, marker="o",
                label=f"{lab} foreign-born")
        ax.scatter([5.6], [dur.loc[eth + "_US", "bmi"]], color=color, s=130,
                   marker="*", edgecolor="black", zorder=5)
        ax.annotate(f"{lab} US-born {dur.loc[eth + '_US', 'bmi']:.1f}",
                    (5.6, dur.loc[eth + "_US", "bmi"]),
                    textcoords="offset points", xytext=(8, -4), fontsize=9)
    ax.axhline(dur.loc["White_US", "bmi"], color=GREY, ls="--", lw=1)
    ax.text(0, dur.loc["White_US", "bmi"] + 0.12,
            f"White US-born {dur.loc['White_US', 'bmi']:.1f}", color=GREY)
    ax.set_xticks(list(range(5)) + [5.6], bins + ["generation"])
    ax.set_ylabel("BMI (age/sex-standardized)")
    ax.set_title("Asian BMI barely moves across 30 years of residence.\n"
                 "The jump is generational. Hispanic BMI climbs both ways.",
                 fontsize=12)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "05_bmi_by_duration.png"),
                bbox_inches="tight")
    plt.close(fig)
    print("charts written")


if __name__ == "__main__":
    main()
