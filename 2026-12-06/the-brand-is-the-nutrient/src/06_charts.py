"""06_charts.py — figures for the README. Clean, colourblind-safe palette.
"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25,
    "figure.dpi": 150,
})
BETWEEN = "#2a6f97"   # blue: the category
WITHIN = "#e07a5f"    # terracotta: the brand / recipe
GREY = "#6c757d"

LABELS = {
    "sugars_100g": "Sugar",
    "sodium_100g": "Sodium",
    "saturated-fat_100g": "Saturated fat",
    "fiber_100g": "Fibre",
    "nutriscore_num": "Nutri-Score",
}


def chart_decomposition():
    dec = json.load(open("data/decomposition.json"))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, key, title in [
            (axes[0], "shelf_wide", "Whole shelf\n206 categories, ~37k products"),
            (axes[1], "curated_only", "25 single foods\n5,154 products")]:
        rows = [(LABELS[k], v["icc_between"], v["within_share"])
                for k, v in dec[key].items()]
        rows = rows[::-1]
        y = np.arange(len(rows))
        b = [r[1] for r in rows]
        w = [r[2] for r in rows]
        ax.barh(y, b, color=BETWEEN, label="Between categories (the food)")
        ax.barh(y, w, left=b, color=WITHIN, label="Within category (the brand)")
        for i, (lab, bb, ww) in enumerate(rows):
            ax.text(bb / 2, i, f"{bb:.0%}", ha="center", va="center",
                    color="white", fontsize=10, fontweight="bold")
            ax.text(bb + ww / 2, i, f"{ww:.0%}", ha="center", va="center",
                    color="white", fontsize=10, fontweight="bold")
        ax.set_yticks(y, [r[0] for r in rows])
        ax.set_xlim(0, 1)
        ax.set_xticks([0, 0.5, 1.0], ["0%", "50%", "100%"])
        ax.set_title(title, fontsize=12)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.14),
                   frameon=False, fontsize=10, ncol=2)
    fig.suptitle("How much of what's in your food is the food — and how much is the brand?",
                 fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig("charts/01_variance_decomposition.png", bbox_inches="tight")
    plt.close(fig)


def chart_spread():
    spread = json.load(open("data/spread.json"))
    rows = sorted(
        [r for r in spread if "sugars_100g" in r["nutrients"]],
        key=lambda r: r["nutrients"]["sugars_100g"]["gap_p90_p10"],
        reverse=True)[:12]
    rows = rows[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    y = np.arange(len(rows))
    gaps = [r["nutrients"]["sugars_100g"]["gap_p90_p10"] for r in rows]
    ax.barh(y, gaps, color=WITHIN)
    for i, r in enumerate(rows):
        n = r["nutrients"]["sugars_100g"]
        ax.text(gaps[i] + 0.7, i,
                f"p10 {n['p10']:.1f} → p90 {n['p90']:.1f} g/100g",
                va="center", fontsize=10)
    ax.set_yticks(y, [r["food"] for r in rows])
    ax.set_xlabel("Sugar gap between the 10th- and 90th-percentile brand (g per 100 g)")
    ax.set_title("Same food, different sugar: the p90–p10 gap by brand",
                 fontsize=13, fontweight="bold")
    ax.set_xlim(0, max(gaps) * 1.45)
    fig.tight_layout()
    fig.savefig("charts/02_spread_leaderboard.png", bbox_inches="tight")
    plt.close(fig)


def chart_peanut_butter():
    df = pd.read_csv("data/clean_products.csv", low_memory=False)
    pb = df[(df["curated"] == "Peanut butter") & df["sugars_100g"].notna()]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.hist(pb["sugars_100g"], bins=25, color=BETWEEN, alpha=0.85)
    for p, lab, col in [(0.1, "p10: 3.1 g", GREY), (0.5, "median: 9.1 g", "#222222"),
                        (0.9, "p90: 15.6 g", GREY)]:
        v = pb["sugars_100g"].quantile(p)
        ax.axvline(v, color=col, linestyle="--", linewidth=1.5)
        ax.text(v, ax.get_ylim()[1] * 0.92, lab, rotation=0, ha="center",
                fontsize=10, color=col)
    ax.annotate("Natural peanut butter:\n0 g sugar", xy=(0.5, 18), xytext=(8, 24),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("Goober grape stripes:\n39.6 g sugar", xy=(39.6, 2), xytext=(26, 14),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set_xlabel("Sugar (g per 100 g)")
    ax.set_ylabel("Products")
    ax.set_title("Peanut butter is not one food: sugar per 100 g across 326 products",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("charts/03_peanut_butter.png", bbox_inches="tight")
    plt.close(fig)


def chart_day():
    day = json.load(open("data/day_scenario.json"))
    t = day["totals"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    labels = ["Best brand\n(p10)", "Median brand", "Worst brand\n(p90)"]
    sugar = [t["sugar_p10_g"], t["sugar_med_g"], t["sugar_p90_g"]]
    ax = axes[0]
    ax.bar(labels, sugar, color=[BETWEEN, GREY, WITHIN])
    ax.axhline(25, color="#b5838d", linestyle="--", linewidth=1.5)
    ax.text(-0.45, 27.5, "WHO free-sugar limit: 25 g/day*", fontsize=9, ha="left")
    for i, v in enumerate(sugar):
        ax.text(i, v + 2, f"{v:.1f} g", ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("Sugar in the day (g)")
    ax.set_title("Same day, same foods — sugar", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 95)
    sodium = [t["sodium_p10_mg"], t["sodium_med_mg"], t["sodium_p90_mg"]]
    ax = axes[1]
    ax.bar(labels, sodium, color=[BETWEEN, GREY, WITHIN])
    ax.axhline(2300, color="#b5838d", linestyle="--", linewidth=1.5)
    ax.text(-0.45, 2480, "Daily sodium limit: 2,300 mg", fontsize=9, ha="left")
    for i, v in enumerate(sodium):
        ax.text(i, v + 120, f"{v:,} mg", ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("Sodium in the day (mg)")
    ax.set_title("Same day, same foods — sodium", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 4800)
    fig.suptitle("One ordinary day, ten foods, three brands",
                 fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig("charts/04_day.png", bbox_inches="tight")
    plt.close(fig)


def chart_brand_icc():
    dec = json.load(open("data/decomposition.json"))
    per = dec["brand_within_food"][0]["per_food"]  # sugars
    per = sorted(per, key=lambda r: r["icc_brand"], reverse=True)
    fig, ax = plt.subplots(figsize=(10, 5.4))
    y = np.arange(len(per))
    vals = [r["icc_brand"] for r in per]
    ax.barh(y, vals, color=BETWEEN)
    ax.set_yticks(y, [f"{r['food']} (n={r['n']})" for r in per])
    ax.set_xlabel("Share of within-food sugar variance that sits between brands")
    ax.set_xlim(0, max(vals) * 1.2)
    for i, v in enumerate(vals):
        ax.text(v + 0.01, i, f"{v:.0%}", va="center", fontsize=10)
    ax.set_title("Within one food, how much is the brand? Sugar, by food",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("charts/05_brand_icc.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    chart_decomposition()
    chart_spread()
    chart_peanut_butter()
    chart_day()
    chart_brand_icc()
    print("charts done")
