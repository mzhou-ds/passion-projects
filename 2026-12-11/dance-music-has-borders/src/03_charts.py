"""Charts for Dance Music Has Borders. Reads data/findings.json + CSVs."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import COUNTRIES

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)
F = json.load(open(os.path.join(DATA, "findings.json")))

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})
ACCENT, GREY, DARK = "#e4572e", "#9aa3ab", "#1c2733"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, name), bbox_inches="tight")
    plt.close(fig)
    print(name)


# 1. mean pairwise overlap by genre
order = ["itunes_hiphop_own_set", "itunes_dance", "itunes_pop",
         "itunes_all", "itunes_country", "applemusic_all"]
labels = {"itunes_country": "Country\n(iTunes)", "itunes_hiphop_own_set": "Hip-hop/Rap\n(iTunes)",
          "itunes_pop": "Pop\n(iTunes)", "itunes_dance": "Dance\n(iTunes)",
          "itunes_all": "All genres\n(iTunes downloads)",
          "applemusic_all": "All genres\n(Apple Music streams)"}
vals = [F["genre_overlap_common_set"][c]["mean"] * 100 for c in order]
fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.bar([labels[c] for c in order], vals,
              color=[ACCENT if c == "itunes_dance" else GREY for c in order])
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}",
            ha="center", fontweight="bold")
ax.set_ylabel("Mean shared tracks per 100\nbetween two countries' top 100s")
ax.set_title("How borderless is each genre? Mean cross-country chart overlap",
             loc="left", fontweight="bold")
save(fig, "01_overlap_by_genre.png")

# 2. distribution of dance pair overlaps
pairs = pd.read_csv(os.path.join(DATA, "pairs_itunes_dance.csv"))
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.hist(pairs.overlap * 100, bins=30, color=DARK)
ax.axvline(pairs.overlap.mean() * 100, color=ACCENT, lw=2,
           label=f"mean {pairs.overlap.mean()*100:.1f}")
ax.set_xlabel("Shared tracks between two countries' dance top 100s")
ax.set_ylabel("Country pairs")
ax.set_title("Most country pairs share almost no dance music", loc="left",
             fontweight="bold")
ax.legend(frameon=False)
save(fig, "02_dance_pair_distribution.png")

# 3. local-only share by country (dance)
cdf = pd.read_csv(os.path.join(DATA, "dance_country_stats.csv"))
cdf = cdf.sort_values("local_only_share")
fig, ax = plt.subplots(figsize=(8, 10))
ax.barh(cdf.name, cdf.local_only_share * 100,
        color=[ACCENT if n in ("Canada", "United States") else DARK
               for n in cdf.name])
ax.set_xlabel("Share of dance top 100 found in no other country (%)")
ax.set_title("Every country's dance chart is mostly its own", loc="left",
             fontweight="bold")
save(fig, "03_local_only_by_country.png")

# 4. dendrogram of taste blocs
Z = np.load(os.path.join(DATA, "dance_linkage.npy"))
countries = json.load(open(os.path.join(DATA, "dance_countries_order.json")))
fig, ax = plt.subplots(figsize=(11, 5))
dendrogram(Z, labels=[COUNTRIES[c][0] for c in countries], ax=ax,
           color_threshold=0.82, above_threshold_color=GREY)
ax.set_ylabel("Distance (1 - overlap)")
ax.set_title("Dance taste blocs: countries clustered by shared top-100 tracks",
             loc="left", fontweight="bold")
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=8)
save(fig, "04_taste_blocs_dendrogram.png")

# 5. overlap heatmap, ordered by cluster
mat = pd.read_csv(os.path.join(DATA, "dance_overlap_matrix.csv"), index_col=0)
from scipy.cluster.hierarchy import leaves_list
order_idx = leaves_list(Z)
ordered = [countries[i] for i in order_idx]
m = mat.loc[ordered, ordered].values * 100
fig, ax = plt.subplots(figsize=(10, 8.5))
im = ax.imshow(m, cmap="magma", vmin=0, vmax=max(40, np.percentile(m, 99)))
ax.set_xticks(range(len(ordered)))
ax.set_yticks(range(len(ordered)))
ax.set_xticklabels([COUNTRIES[c][0] for c in ordered], rotation=90, fontsize=7)
ax.set_yticklabels([COUNTRIES[c][0] for c in ordered], fontsize=7)
fig.colorbar(im, ax=ax, label="Shared tracks per 100")
ax.set_title("Dance chart overlap between every pair of countries",
             loc="left", fontweight="bold")
save(fig, "05_overlap_heatmap.png")

# 6. track reach: how many countries does a dance track chart in?
reach = pd.read_csv(os.path.join(DATA, "dance_track_reach.csv"))
fig, ax = plt.subplots(figsize=(8, 4.2))
counts = reach.n_countries.value_counts().sort_index()
ax.bar(counts.index, counts.values, color=DARK)
ax.set_yscale("log")
ax.set_xlabel("Countries whose dance top 100 the track appears in")
ax.set_ylabel("Tracks (log scale)")
ax.set_title("The global dance hit is a rounding error", loc="left",
             fontweight="bold")
save(fig, "06_track_reach.png")

# 7. median track age by country (dance)
ages = pd.Series(F["dance_median_age_by_country"]).sort_values()
fig, ax = plt.subplots(figsize=(8, 9))
ax.barh(ages.index, ages.values / 365, color=DARK)
ax.set_xlabel("Median age of dance top-100 tracks (years)")
ax.set_title("Some countries dance to this month, some to last decade",
             loc="left", fontweight="bold")
save(fig, "07_median_age_by_country.png")
