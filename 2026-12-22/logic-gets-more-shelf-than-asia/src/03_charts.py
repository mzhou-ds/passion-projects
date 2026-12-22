"""Charts for the SEP census."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA, CHARTS = os.path.join(ROOT, "data"), os.path.join(ROOT, "charts")
os.makedirs(CHARTS, exist_ok=True)
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 160,
})
INK, ACCENT, EAST, GREY = "#1a1a2e", "#c0392b", "#e67e22", "#7f8c8d"

df = pd.read_csv(os.path.join(DATA, "entries_classified.csv"),
                 parse_dates=["orig_date", "last_touch"])
cat = pd.read_csv(os.path.join(DATA, "category_summary.csv"))
flag = pd.read_csv(os.path.join(DATA, "flagship.csv"), parse_dates=["orig_date"])
dem = pd.read_csv(os.path.join(DATA, "demand_joined.csv"))

# 1. Growth: new entries per year + East share of new entries.
years = df.orig_date.dt.year
per_year = years.value_counts().sort_index()
east_year = df[df.is_east].orig_date.dt.year.value_counts().sort_index()
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar(per_year.index, per_year.values, color=INK, alpha=0.85, label="All new entries")
ax.bar(east_year.index, east_year.values, color=EAST, label="East (Chinese/Indian/Japanese/Korean)")
ax.set_title("The encyclopedia was built in one decade, then slowed to a trickle")
ax.set_xlabel("Year entry first appeared"); ax.set_ylabel("New entries")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(f"{CHARTS}/growth.png"); plt.close(fig)

# 2. Shelf share by category.
plot = cat[~cat.category.str.startswith("East (")].sort_values("word_share_pct")
fig, ax = plt.subplots(figsize=(9, 6))
colors = [EAST if c in ("Chinese", "Indian / Buddhist / Hindu / Jain",
                       "Japanese / Korean") else
          ACCENT if c == "Logic / formal" else INK for c in plot.category]
ax.barh(plot.category, plot.word_share_pct, color=colors)
for i, (v, n) in enumerate(zip(plot.word_share_pct, plot.entries)):
    ax.text(v + 0.08, i, f"{v:.1f}%  (n={n})", va="center", fontsize=8.5)
ax.set_xlim(0, plot.word_share_pct.max() * 1.25)
ax.set_xlabel("Share of all encyclopedia words (%)")
ax.set_title("Shelf space: logic alone outweighs Chinese, Indian,\nJapanese and Korean philosophy combined")
fig.tight_layout(); fig.savefig(f"{CHARTS}/shelf_share.png"); plt.close(fig)

# 3. Flagship arrival timeline.
flag = flag.sort_values("arrival_years")
fig, ax = plt.subplots(figsize=(9, 8))
color_map = {"West": INK, "East": EAST, "Islamic/Jewish": ACCENT}
for i, r in flag.reset_index(drop=True).iterrows():
    ax.scatter(r.arrival_years, i, color=color_map[r.group], s=42, zorder=3)
    ax.plot([0, r.arrival_years], [i, i], color=GREY, alpha=0.35, lw=1)
ax.set_yticks(range(len(flag)))
ax.set_yticklabels([t.split(" [")[0] for t in flag.title], fontsize=8.5)
ax.set_xlabel("Years after SEP founding (Sep 1995) until first entry")
ax.set_title("How long the canon waited for an entry")
for g, c in color_map.items():
    ax.scatter([], [], color=c, label=g)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout(); fig.savefig(f"{CHARTS}/flagship_arrival.png"); plt.close(fig)

# 4. Demand vs shelf.
d = dem.dropna(subset=["words"]).copy()
d["words_capped"] = d.words.clip(upper=45000)
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(d.pageviews_mo, d.words_capped, color=INK, s=46, alpha=0.85)
for _, r in d.iterrows():
    if r.article in ("Marcus Aurelius", "The Buddha", "Confucius", "Laozi",
                     "Rudolf Carnap", "Gottlob Frege", "Game theory",
                     "Evolution", "Karl Marx", "Plato", "Immanuel Kant"):
        ax.annotate(r.article, (r.pageviews_mo, r.words_capped),
                    fontsize=8, xytext=(4, 4), textcoords="offset points")
ax.set_xscale("log")
ax.set_xlabel("Wikipedia human pageviews per month (Dec 2025 to Nov 2026, log scale)")
ax.set_ylabel("SEP entry words (capped at 45k)")
ax.set_title("Public demand does not predict shelf space (Spearman rho = -0.08)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/demand_vs_shelf.png"); plt.close(fig)

# 5. Staleness histogram.
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.hist(df.stale_years.dropna(), bins=np.arange(0, 25, 1), color=INK, alpha=0.85)
ax.axvline(df.stale_years.median(), color=ACCENT, lw=2,
           label=f"Median {df.stale_years.median():.1f} years")
ax.axvline(10, color=EAST, lw=2, ls="--", label="10 years untouched")
ax.set_xlabel("Years since last substantive revision (or first publication)")
ax.set_ylabel("Entries")
ax.set_title("Maintenance debt: 6.9% of entries untouched for over a decade")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(f"{CHARTS}/staleness.png"); plt.close(fig)

# 6. Median arrival by category.
plot = cat.sort_values("median_arrival_year")
fig, ax = plt.subplots(figsize=(9, 6))
colors = [EAST if "East" in c or c in ("Chinese", "Indian / Buddhist / Hindu / Jain",
          "Japanese / Korean") else INK for c in plot.category]
ax.barh(plot.category, plot.median_arrival_year - 1995, color=colors)
for i, y in enumerate(plot.median_arrival_year):
    ax.text(y - 1995 + 0.2, i, str(int(y)), va="center", fontsize=8.5)
ax.set_xlabel("Median arrival, years after 1995 founding")
ax.set_title("Half of Chinese philosophy arrived after 2015.\nHalf of everything arrived by 2007.")
fig.tight_layout(); fig.savefig(f"{CHARTS}/median_arrival.png"); plt.close(fig)
print("charts done")
