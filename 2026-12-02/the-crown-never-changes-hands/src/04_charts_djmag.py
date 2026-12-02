"""Charts 1-4 (DJ Mag legs). Style: dark, minimal, Musing with Mike."""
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
ACCENT = "#E4572E"   # burnt orange
BLUE = "#2E5EAA"
GREY = "#8A8A8A"

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), dpi=170)
    plt.close(fig)
    print("saved", name)

res = json.load(open(os.path.join(DATA, "djmag_results.json")))
long = pd.read_csv(os.path.join(DATA, "djmag_long.csv"))
df = pd.read_csv(os.path.join(DATA, "raw", "djmag_top5_1997_2025.csv"))
t100 = json.load(open(os.path.join(DATA, "top100_2026_results.json")))

# --- Chart 1: the crown timeline -----------------------------------------
ones = long[long["rank"] == 1].sort_values("year")
artists = ones["artist"].unique()
palette = plt.cm.tab20(np.linspace(0, 1, len(artists)))
cmap = dict(zip(artists, palette))
fig, ax = plt.subplots(figsize=(10.5, 3.0))
for _, r in ones.iterrows():
    ax.barh(0, 1, left=r["year"] - 0.5, height=0.55, color=cmap[r["artist"]],
            edgecolor="white", linewidth=0.5)
ax.set_xlim(1996.5, 2026.5)
ax.set_ylim(-0.6, 0.9)
ax.set_yticks([])
ax.set_xlabel("")
ax.set_title("Eleven DJs have held the #1 crown in 30 years", loc="left", fontsize=13, fontweight="bold")
# legend: artist + count
from collections import Counter
counts = Counter(ones["artist"])
handles = [plt.Rectangle((0, 0), 1, 1, color=cmap[a]) for a in counts]
labels = [f"{a} ({n})" for a, n in counts.most_common()]
ax.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.55),
          ncol=4, frameon=False, fontsize=8.5)
save(fig, "01_crown_timeline.png")

# --- Chart 2: churn per year ----------------------------------------------
churn = pd.DataFrame(res["churn_by_year"])
fig, ax = plt.subplots(figsize=(10.5, 3.6))
colors = [ACCENT if n == 0 else BLUE for n in churn["new"]]
ax.bar(churn["year"], churn["new"], color=colors, width=0.8)
ax.axhline(0.83, color=ACCENT, linestyle="--", linewidth=1.2)
ax.text(2026.4, 0.9, "mean: 0.83 new faces / year", color=ACCENT, fontsize=9, ha="right")
ax.set_ylim(0, 2.7)
ax.set_yticks([0, 1, 2])
ax.set_ylabel("New faces in the top 5")
ax.set_xlabel("Year")
ax.set_title("The top 5 almost never changes: 10 of 29 years had zero new faces",
             loc="left", fontsize=13, fontweight="bold")
save(fig, "02_churn_by_year.png")

# --- Chart 3: years in the top 5 ------------------------------------------
tenure = pd.Series(res["years_in_top5"]).sort_values()
fig, ax = plt.subplots(figsize=(10.5, 5.2))
top = tenure.tail(15)
cols = [ACCENT if a in ("Armin van Buuren", "Tiësto", "David Guetta") else BLUE for a in top.index]
ax.barh(top.index, top.values, color=cols)
for i, v in enumerate(top.values):
    ax.text(v + 0.3, i, str(v), va="center", fontsize=9)
ax.set_xlim(0, 26)
ax.set_xlabel("Years in the DJ Mag top 5, 1997-2026")
ax.set_title("Armin van Buuren has spent 23 of 30 years in the top 5",
             loc="left", fontsize=13, fontweight="bold")
save(fig, "03_years_in_top5.png")

# --- Chart 4: the Dutch takeover + the top-vs-whole gap ---------------------
fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8))
e1 = pd.Series(res["slots_by_country_1997_2009"])
e2 = pd.Series(res["slots_by_country_2010_2026"])
for ax, s, ttl in [(axes[0], e1, "Top-5 slots 1997-2009 (n=65)"),
                   (axes[1], e2, "Top-5 slots 2010-2026 (n=85)")]:
    s = s / s.sum() * 100
    s = s.sort_values()
    cols = [ACCENT if c == "Netherlands" else BLUE if c == "United Kingdom" else GREY for c in s.index]
    ax.barh(s.index, s.values, color=cols)
    ax.set_title(ttl, fontsize=10.5)
    ax.set_xlabel("Share of top-5 slots (%)")
    for i, v in enumerate(s.values):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=9)
fig.suptitle("The Dutch took the poll; the British vanished from it",
             x=0.02, ha="left", fontsize=13, fontweight="bold")
save(fig, "04_dutch_takeover.png")
print("dutch share top100 bands: top10", t100["dutch_in_top10"]/10,
      "top20", t100["dutch_in_top20"]/20, "top50", t100["dutch_in_top50"]/50,
      "full100", t100["dutch_share_top100"])
print("dutch median move:", )
