"""Charts for the scoring-rule build."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "charts"; CH.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})
t = pd.read_csv(ROOT/"data/titles_rescored.csv")
summary = json.loads((ROOT/"data/summary.json").read_text())

# 1. flip counts by alternative system
labels = {"rank_sum": "Rank sum (Borda)", "geometric_mean_rank": "Geometric mean rank",
          "flat_curve_k02": "Flat points curve", "steep_curve_k12": "Steep points curve",
          "drop_worst_event": "Drop worst event", "drop_best_and_worst": "Drop best + worst",
          "top5_finishes": "Most top-5s", "winner_take_most_k25": "Winner-take-most curve",
          "median_rank": "Median rank", "event_wins": "Most event wins"}
flips = pd.Series(summary["flip_counts"]).reindex(labels.keys())
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh([labels[k] for k in flips.index], flips.values, color="#c0392b")
for i, v in enumerate(flips.values):
    ax.text(v + 0.2, i, f"{v}/32", va="center")
ax.set_xlim(0, 13); ax.set_xlabel("Titles (of 32, 2011-2026) whose champion changes")
ax.set_title("The champion survives almost any points curve.\nThey do not survive being judged on winning.")
fig.tight_layout(); fig.savefig(CH/"01_flip_counts.png"); plt.close(fig)

# 2. bootstrap robustness by title
t = t.sort_values("bootstrap_win_share")
fig, ax = plt.subplots(figsize=(8, 7))
colors = ["#c0392b" if v < 0.5 else "#2471a3" if v < 0.9 else "#1e8449"
          for v in t.bootstrap_win_share]
ax.barh([f"{r.year} {r.division[0]} {r.champion}" for r in t.itertuples()],
        t.bootstrap_win_share * 100, color=colors)
ax.axvline(50, color="grey", ls="--", lw=1)
ax.set_xlabel("Share of resampled workout slates the champion still wins (%)")
ax.set_title("Slate robustness: median champion wins 66% of resampled slates")
fig.tight_layout(); fig.savefig(CH/"02_bootstrap.png"); plt.close(fig)

# 3. canonical points table + exchange rate
canon = pd.read_csv(ROOT/"data/points_table_2022.csv")
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(canon["rank"], canon.points, marker="o", ms=3, color="#2471a3")
for r in [1, 5, 10, 20, 30, 40]:
    p = canon.loc[canon["rank"] == r, "points"].iloc[0]
    ax.annotate(f"{r}: {int(p)}", (r, p), textcoords="offset points", xytext=(4, 6))
ax.set_xlabel("Event rank (40-athlete field, 2022 table)")
ax.set_ylabel("Points")
ax.set_title("Winning beats 5th by 12 points. Finishing 15th beats 30th by 36.")
fig.tight_layout(); fig.savefig(CH/"03_points_table.png"); plt.close(fig)

# 4. margin decomposition
m = pd.read_csv(ROOT/"data/margin_by_event.csv")
m["bucket"] = pd.cut(m.champ_rank, [0, 1, 5, 10, 20, 100],
                     labels=["Win", "2-5", "6-10", "11-20", "21+"])
g = m.groupby("bucket", observed=True)["points_diff"].sum()
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.bar(g.index.astype(str), g.values,
       color=["#1e8449" if v > 0 else "#c0392b" for v in g.values])
ax.axhline(0, color="grey", lw=1)
ax.set_ylabel("Total points vs runner-up, all 32 titles")
ax.set_xlabel("Champion's rank in the event")
ax.set_title("Where the winning margin is earned, and where it is given back")
fig.tight_layout(); fig.savefig(CH/"04_margin_decomposition.png"); plt.close(fig)
print("charts done")
