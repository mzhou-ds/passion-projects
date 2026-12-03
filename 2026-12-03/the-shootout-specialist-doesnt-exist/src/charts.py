"""Charts for build #83: The Shootout Specialist Doesn't Exist (Mostly)."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
CH = os.path.join(ROOT, "charts")
os.makedirs(CH, exist_ok=True)
S = json.load(open(os.path.join(ROOT, "output", "summary.json")))
MU = S["league_shooting_pct"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#222222",
                     "figure.facecolor": "white"})
NAVY, TEAL, RED, GREY = "#1f3a5f", "#2a9d8f", "#e4572e", "#999999"

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), dpi=170)
    plt.close(fig)
    print("wrote", name)

# 1. Shooter year-to-year scatter -------------------------------------------
p = pd.read_csv(os.path.join(ROOT, "output", "shooter_yoy_pairs.csv"))
fig, ax = plt.subplots(figsize=(7.2, 6.2))
ax.scatter(p["v_t"] * 100, p["v_t1"] * 100, s=26, alpha=0.55, color=NAVY, edgecolor="white", linewidth=0.4)
ax.plot([0, 100], [0, 100], "--", color=GREY, lw=1)
ax.axhline(MU * 100, color=TEAL, lw=1.2, ls=":")
ax.axvline(MU * 100, color=TEAL, lw=1.2, ls=":")
ax.set_xlabel("Shootout conversion, season t (%)")
ax.set_ylabel("Shootout conversion, season t+1 (%)")
ax.set_title("Last season's shootout percentage predicts nothing\n"
             "NHL shooters, min 3 attempts in each season (n = 492 pairs)", loc="left", fontsize=12)
ax.text(2, 92, f"r = {S['shooter_yoy_min3']['pearson_r']:.2f}  (p = {S['shooter_yoy_min3']['pearson_p']:.2f})",
        fontsize=12, fontweight="bold", color=RED)
ax.set_xlim(0, 100); ax.set_ylim(0, 100)
ax.set_aspect("equal")
save(fig, "yoy_scatter.png")

# 2. Split-half reliability --------------------------------------------------
sh = pd.read_csv(os.path.join(ROOT, "output", "split_half_shooters.csv"))
fig, ax = plt.subplots(figsize=(7.2, 6.2))
ax.scatter(sh["p1"] * 100, sh["p2"] * 100, s=30, alpha=0.6, color=NAVY, edgecolor="white", linewidth=0.4)
ax.plot([0, 100], [0, 100], "--", color=GREY, lw=1)
ax.axhline(MU * 100, color=TEAL, lw=1.2, ls=":")
ax.axvline(MU * 100, color=TEAL, lw=1.2, ls=":")
ax.set_xlabel("Conversion, first half of career (%)")
ax.set_ylabel("Conversion, second half of career (%)")
ax.set_title("Even half a career doesn't predict the other half\n"
             "Shooters with 20+ career attempts (n = 117)", loc="left", fontsize=12)
ax.text(2, 92, f"r = {S['split_half']['pearson_r']:.2f}  (p = {S['split_half']['pearson_p']:.2f})",
        fontsize=12, fontweight="bold", color=RED)
ax.set_xlim(0, 100); ax.set_ylim(0, 100)
ax.set_aspect("equal")
save(fig, "split_half.png")

# 3. Share of variance that is skill -----------------------------------------
labels = ["Shooters\none season\n(min 5 att.)", "Shooters\none season\n(min 8 att.)",
          "Shooters\ncareer\n(min 30 att.)", "Goalies\none season\n(min 15 shots)"]
vals = [S["shooter_var_decomp_season_min5"]["share_of_variance_that_is_skill"] * 100,
        S["shooter_var_decomp_season_min8"]["share_of_variance_that_is_skill"] * 100,
        S["shooter_var_decomp_career_min30"]["share_of_variance_that_is_skill"] * 100,
        S["goalie_var_decomp_season_min15"]["share_of_variance_that_is_skill"] * 100]
fig, ax = plt.subplots(figsize=(7.6, 5.0))
bars = ax.bar(labels, vals, color=[NAVY, NAVY, TEAL, RED], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%", ha="center", fontsize=12, fontweight="bold")
ax.set_ylabel("Share of the spread that is real skill (%)")
ax.set_ylim(0, 100)
ax.set_title("Almost everything you see in shootout percentages is noise\n"
             "Observed variance vs the variance pure binomial luck would produce",
             loc="left", fontsize=12)
save(fig, "variance_skill_share.png")

# 4. Shrinkage dumbbell -------------------------------------------------------
car = pd.read_csv(os.path.join(ROOT, "output", "career_shooters_shrunk.csv"))
top = car.sort_values("raw_pct", ascending=False).head(8)
bot = car.sort_values("raw_pct").head(4)
sel = pd.concat([top, bot]).copy()
sel["label"] = sel["skaterFullName"] + "  (" + sel["careerShootoutShots"].astype(str) + " att.)"
fig, ax = plt.subplots(figsize=(8.0, 6.4))
y = np.arange(len(sel))[::-1]
ax.hlines(y, sel["posterior_pct"] * 100, sel["raw_pct"] * 100, color=GREY, lw=2, zorder=1)
ax.scatter(sel["raw_pct"] * 100, y, s=70, color=RED, zorder=2, label="Raw career %")
ax.scatter(sel["posterior_pct"] * 100, y, s=70, color=TEAL, zorder=2, label="Shrunk (true-skill estimate)")
ax.axvline(MU * 100, color=NAVY, lw=1.2, ls="--")
ax.text(MU * 100 + 0.4, -0.9, f"League avg {MU*100:.1f}%", color=NAVY, fontsize=10)
ax.set_yticks(y); ax.set_yticklabels(sel["label"])
ax.set_xlabel("Career shootout conversion (%)")
ax.set_xlim(8, 60)
ax.set_title("The 57% shooter and the 13% shooter are nearly the same player\n"
             "Raw career % vs empirical-Bayes estimate (min 30 attempts)", loc="left", fontsize=12)
ax.legend(frameon=False, loc="lower right")
save(fig, "shrinkage_dumbbell.png")

# 5. Simulation: what a specialist is worth ----------------------------------
sim = S["sim_specialist_value"]
xs = np.array([float(k) for k in sim]) * 100
ys = np.array([v["extra_points_per_season"] for v in sim.values()])
fig, ax = plt.subplots(figsize=(7.6, 5.2))
ax.plot(xs, ys, "-o", color=NAVY, lw=2, ms=7)
ax.axhline(0, color=GREY, lw=1)
ax.axvline(MU * 100, color=TEAL, lw=1.2, ls="--")
ax.annotate("League-average shooter\n31.4%  ->  0.0 pts", (MU * 100, 0), xytext=(34, -0.35),
            fontsize=10, color=TEAL)
ax.annotate("Best real shooter after shrinkage\n38.6%  ->  ~+0.5 pts / season",
            (38.6, 0.52), xytext=(41, 0.95), fontsize=10,
            arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate("A 55% shooter would be worth\n+1.5 pts / season — nobody is one",
            (55, 1.49), xytext=(40, 1.45), fontsize=10,
            arrowprops=dict(arrowstyle="->", color="#333333"))
ax.set_xlabel("Your three shooters' true conversion rate (%)")
ax.set_ylabel("Extra standings points per season\n(~5 shootout games, vs league-average shooters)")
ax.set_title("Even a true shootout specialist is worth about half a point a season",
             loc="left", fontsize=12)
ax.set_xlim(30, 58); ax.set_ylim(-0.5, 1.9)
save(fig, "specialist_value.png")

# 6. Goalie year-to-year scatter ----------------------------------------------
g = pd.read_csv(os.path.join(ROOT, "output", "goalie_yoy_pairs.csv"))
fig, ax = plt.subplots(figsize=(7.2, 6.2))
ax.scatter(g["v_t"] * 100, g["v_t1"] * 100, s=30, alpha=0.6, color=RED, edgecolor="white", linewidth=0.4)
ax.plot([0, 100], [0, 100], "--", color=GREY, lw=1)
ax.axhline((1 - MU) * 100, color=TEAL, lw=1.2, ls=":")
ax.axvline((1 - MU) * 100, color=TEAL, lw=1.2, ls=":")
ax.set_xlabel("Shootout save %, season t")
ax.set_ylabel("Shootout save %, season t+1")
ax.set_title("Goalies don't repeat either\n"
             "NHL goalies, min 10 shots against in each season (n = 124 pairs)", loc="left", fontsize=12)
ax.text(2, 95, f"r = {S['goalie_yoy_min10']['pearson_r']:.2f}  (p = {S['goalie_yoy_min10']['pearson_p']:.2f})",
        fontsize=12, fontweight="bold", color=RED)
ax.set_xlim(0, 100); ax.set_ylim(0, 100)
ax.set_aspect("equal")
save(fig, "goalie_yoy_scatter.png")
print("done")
