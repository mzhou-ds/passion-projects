"""Charts 5-7 (Beatport legs)."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")
CH = os.path.join(BASE, "..", "charts")
os.makedirs(CH, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#222222",
                     "text.color": "#222222", "xtick.color": "#444444",
                     "ytick.color": "#444444", "figure.facecolor": "white"})
ACCENT = "#E4572E"
BLUE = "#2E5EAA"
GREY = "#8A8A8A"
TEAL = "#1B7F6E"

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), dpi=170)
    plt.close(fig)
    print("saved", name)

bp = json.load(open(os.path.join(DATA, "beatport_results.json")))
main = pd.read_csv(os.path.join(DATA, "beatport_top100_2026-12-02.csv"))
tech = pd.read_csv(os.path.join(DATA, "beatport_techno_top100_2026-12-02.csv"))
house = pd.read_csv(os.path.join(DATA, "beatport_house_top100_2026-12-02.csv"))

# --- Chart 5: label concentration by chart ---------------------------------
fig, ax = plt.subplots(figsize=(10.5, 4.2))
charts = ["main", "techno", "house"]
labels = ["Main Top 100", "Techno Top 100", "House Top 100"]
x = np.arange(3)
top1 = [bp[c]["top_labels"][list(bp[c]["top_labels"])[0]] for c in charts]
top3 = [bp[c]["top3_label_share"] * 100 for c in charts]
rest = [100 - t for t in top3]
b1 = ax.bar(x, top1, 0.55, color=ACCENT, label="Top label's share")
b2 = ax.bar(x, [t - o for t, o in zip(top3, top1)], 0.55, bottom=top1, color=BLUE, label="Labels #2-3")
b3 = ax.bar(x, rest, 0.55, bottom=top3, color="#DDDDDD", label="All other labels")
for i, c in enumerate(charts):
    ax.text(i, top1[i] / 2, f"{bp[c]['top_label'][0]}\n{top1[i]}%", ha="center", va="center",
            fontsize=9, fontweight="bold", color="white")
    ax.text(i, top3[i] + 2, f"top 3: {top3[i]:.0f}%", ha="center", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Share of the Top 100 (%)")
ax.set_ylim(0, 112)
ax.set_title("One label owns techno's chart; the main chart has no owner",
             loc="left", fontsize=13, fontweight="bold")
ax.legend(frameon=False, fontsize=9, loc="upper right")
save(fig, "05_label_concentration.png")

# --- Chart 6: the two games -------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9))
ax = axes[0]
vals = [85, 65]
bars = ax.bar(["DJ Mag poll\n(retained year to year)", "Beatport Top 100\n(retained over 11 days)"],
              vals, color=[BLUE, ACCENT], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v}%", ha="center", fontsize=12, fontweight="bold")
ax.set_ylim(0, 100)
ax.set_ylabel("Share retained (%)")
ax.set_title("The poll remembers;\nthe chart forgets", fontsize=11, fontweight="bold")
ax = axes[1]
vals2 = [6 / 25 * 100, 23 / 354 * 100]
bars = ax.bar(["All-time top-5 DJs\nwho chart on Beatport", "Beatport artists\nin the DJ Mag Top 100"],
              vals2, color=[BLUE, ACCENT], width=0.55)
ax.text(0, vals2[0] + 1.5, "6 of 25", ha="center", fontsize=11, fontweight="bold")
ax.text(1, vals2[1] + 1.5, "23 of 354", ha="center", fontsize=11, fontweight="bold")
ax.set_ylim(0, 30)
ax.set_ylabel("Share (%)")
ax.set_title("The poll and the chart\nbarely share names", fontsize=11, fontweight="bold")
fig.suptitle("Two games: the vote and the download", x=0.01, ha="left", fontsize=13, fontweight="bold")
save(fig, "06_two_games.png")

# --- Chart 7: track age by chart --------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 3.9))
from datetime import date
SNAP = date(2026, 12, 2)
data = []
for d, lbl in [(main, "Main Top 100"), (tech, "Techno Top 100"), (house, "House Top 100")]:
    ages = [(SNAP - pd.to_datetime(r).date()).days for r in d["release_date"]]
    data.append((lbl, ages))
parts = ax.violinplot([a for _, a in data], showmedians=True, widths=0.6)
for pc in parts["bodies"]:
    pc.set_facecolor(BLUE)
    pc.set_alpha(0.45)
parts["cmedians"].set_color(ACCENT)
parts["cmedians"].set_linewidth(2)
ax.set_xticks([1, 2, 3])
ax.set_xticklabels([l for l, _ in data])
ax.set_ylabel("Days since release")
ax.set_ylim(0, 400)
ax.set_title("House keeps old records alive; the main chart runs on this month's releases",
             loc="left", fontsize=12, fontweight="bold")
for i, (lbl, ages) in enumerate(data, start=1):
    ax.text(i, 380, f"median {int(np.median(ages))}d  |  >1y: {np.mean([a > 365 for a in ages]):.0%}",
            ha="center", fontsize=9)
save(fig, "07_track_age.png")
