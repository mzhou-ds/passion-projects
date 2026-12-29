"""Charts for build #111. Reads output/*.csv + output/findings.json."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CH = os.path.join(BASE, "charts")
os.makedirs(CH, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})
F = json.load(open(os.path.join(BASE, "output/findings.json")))
# rock excluded from solo-act charts: only 4 solo acts in its roster
GENRE_ORDER = ["dance", "country", "pop", "hip-hop", "latin"]
COLORS = {"dance": "#7c3aed", "country": "#b45309", "rock": "#374151",
          "pop": "#db2777", "latin": "#059669", "hip-hop": "#2563eb"}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), bbox_inches="tight")
    plt.close(fig)
    print(name)


# 1. Top-5 median age by year
y = pd.read_csv(os.path.join(BASE, "output/top5_age_by_year.csv"))
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.fill_between(y.year, y["min"], y["max"], alpha=0.15, color="#7c3aed",
                label="youngest–oldest in top 5")
ax.plot(y.year, y["median"], color="#7c3aed", lw=2.5, marker="o", ms=3,
        label="median age")
ax.plot(y.year, y["mean"], color="#111827", lw=1.2, ls="--", label="mean age")
for yr in [1997, 2026]:
    r = y[y.year == yr].iloc[0]
    ax.annotate(f"{yr}: {r['median']:.0f}", (yr, r["median"]),
                textcoords="offset points",
                xytext=(-18 if yr == 2026 else 18, 10), ha="center",
                fontweight="bold")
ax.axhline(40, color="#9ca3af", lw=0.8, ls=":")
ax.set_ylabel("age at poll (October)")
ax.set_title("DJ Mag top 5: median age, 1997–2026")
ax.legend(frameon=False, fontsize=8)
save(fig, "01_top5_median_age.png")

# 2. Solo median age by genre with CI
fig, ax = plt.subplots(figsize=(8, 4.2))
genres = [g for g in GENRE_ORDER if g in F["genres"]]
med = [F["genres"][g]["solo_median_age"] for g in genres]
lo = [F["genres"][g]["solo_median_age"] - F["genres"][g]["solo_median_age_ci"][0]
      for g in genres]
hi = [F["genres"][g]["solo_median_age_ci"][1] - F["genres"][g]["solo_median_age"]
      for g in genres]
ax.barh(genres[::-1], med[::-1], color=[COLORS[g] for g in genres[::-1]],
        xerr=[lo[::-1], hi[::-1]], error_kw={"capsize": 3})
for i, g in enumerate(genres[::-1]):
    ax.text(F["genres"][g]["solo_median_age"] + 0.6, i,
            f"{F['genres'][g]['solo_median_age']:.0f}  (n={F['genres'][g]['solo_n']})",
            va="center", fontsize=9)
ax.set_xlabel("median age of solo acts, Dec 2026 (bootstrap 95% CI)")
ax.set_title("How old is a headline solo act, by genre?")
ax.set_xlim(0, max(med) * 1.25)
save(fig, "02_solo_median_age_by_genre.png")

# 3. Stream-weighted age + 50+ stream share
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
sw = [F["genres"][g]["stream_weighted_median_age_solo"] for g in genres]
dw = [F["genres"][g]["daily_weighted_median_age_solo"] for g in genres]
x = np.arange(len(genres))
axes[0].bar(x - 0.2, sw, 0.4, label="lifetime streams", color="#7c3aed")
axes[0].bar(x + 0.2, dw, 0.4, label="daily streams (now)", color="#f59e0b")
axes[0].set_xticks(x, genres, rotation=30, ha="right")
axes[0].set_ylabel("stream-weighted median age")
axes[0].set_title("Age of the act behind the stream")
axes[0].legend(frameon=False, fontsize=8)
s50 = [100 * F["genres"][g]["streams_share_50plus_solo"] for g in genres]
s40 = [100 * F["genres"][g]["streams_share_40plus_solo"] for g in genres]
u30 = [100 * F["genres"][g]["streams_share_under30_solo"] for g in genres]
axes[1].bar(x - 0.2, s50, 0.4, label="50+", color="#111827")
axes[1].bar(x + 0.2, u30, 0.4, label="under 30", color="#34d399")
axes[1].set_xticks(x, genres, rotation=30, ha="right")
axes[1].set_ylabel("% of solo lifetime streams")
axes[1].set_title("Who holds the catalog?")
axes[1].legend(frameon=False, fontsize=8)
save(fig, "03_stream_weighted_age.png")

# 4. Top 100 age by rank band + distribution
t = pd.read_csv(os.path.join(BASE, "output/top100_2026_ages.csv")).dropna(
    subset=["person_age"])
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
axes[0].hist(t.person_age, bins=np.arange(20, 66, 5), color="#7c3aed",
             edgecolor="white")
axes[0].axvline(t.person_age.median(), color="#111827", ls="--",
                label=f"median {t.person_age.median():.0f}")
axes[0].set_xlabel("age (mean member age for groups)")
axes[0].set_ylabel("DJs")
axes[0].set_title("DJ Mag Top 100 2026: age distribution")
axes[0].legend(frameon=False, fontsize=8)
bands = F["top100"]["bands"]
labels = list(bands.keys())
axes[1].bar(labels, [bands[b]["median_age"] for b in labels], color="#7c3aed")
for i, b in enumerate(labels):
    axes[1].text(i, bands[b]["median_age"] + 0.7,
                 f"{bands[b]['median_age']:.0f}", ha="center", fontweight="bold")
axes[1].set_xlabel("rank band")
axes[1].set_ylabel("median age")
axes[1].set_title("The pipeline is not younger at the bottom")
save(fig, "04_top100_age.png")

# 5. Dance birth cohorts: streams vs daily
c = pd.read_csv(os.path.join(BASE, "output/dance_birth_cohorts.csv"))
fig, ax = plt.subplots(figsize=(8, 4.2))
labels = [f"{int(d)}s" for d in c.birth_decade]
x = np.arange(len(c))
ax.bar(x - 0.2, 100 * c.streams_share, 0.4, label="lifetime streams",
       color="#7c3aed")
ax.bar(x + 0.2, 100 * c.daily_share, 0.4, label="daily streams (now)",
       color="#f59e0b")
ax.set_xticks(x, labels)
ax.set_xlabel("birth decade (solo + group mean member)")
ax.set_ylabel("% of dance roster streams")
ax.set_title("Dance streams by birth cohort")
ax.legend(frameon=False, fontsize=8)
save(fig, "05_dance_birth_cohorts.png")

# 6. Career clocks by genre
fig, ax = plt.subplots(figsize=(8, 4.2))
cy = [F["genres"][g]["median_career_years"] for g in genres]
aas = [F["genres"][g]["median_age_at_start"] for g in genres]
x = np.arange(len(genres))
ax.bar(x - 0.2, cy, 0.4, label="median years active", color="#374151")
ax.bar(x + 0.2, aas, 0.4, label="median age at career start", color="#f59e0b")
ax.set_xticks(x, genres, rotation=30, ha="right")
ax.set_ylabel("years")
ax.set_title("Career clocks: start age vs years in")
ax.legend(frameon=False, fontsize=8)
save(fig, "06_career_clocks.png")
