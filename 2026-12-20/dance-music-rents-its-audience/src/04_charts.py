"""Charts for build #102. Reads data/analysis_frame.csv + output/results.json."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CH = os.path.join(BASE, "charts")
GENRES = ["dance", "latin", "hip-hop", "pop", "country", "rock"]
LABELS = {"dance": "Dance", "latin": "Latin", "hip-hop": "Hip-hop",
          "pop": "Pop", "country": "Country", "rock": "Rock"}
COLORS = {"dance": "#7c3aed", "latin": "#db2777", "hip-hop": "#ea580c",
          "pop": "#2563eb", "country": "#65a30d", "rock": "#57534e"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), dpi=200)
    plt.close(fig)
    print(name)


def main():
    os.makedirs(CH, exist_ok=True)
    df = pd.read_csv(os.path.join(BASE, "data", "analysis_frame.csv"))
    res = json.load(open(os.path.join(BASE, "output", "results.json")))

    # 1. ownership stacked bars (median artist)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    solo = [res["genres"][g]["aggregate"]["solo_share"] * 100 for g in GENRES]
    colead = [res["genres"][g]["aggregate"]["colead_share"] * 100
              for g in GENRES]
    feat = [res["genres"][g]["aggregate"]["feature_share"] * 100
            for g in GENRES]
    y = np.arange(len(GENRES))
    ax.barh(y, solo, color="#7c3aed", label="Solo (only name on track)")
    ax.barh(y, colead, left=solo, color="#c4b5fd",
            label="Co-lead (shared billing)")
    ax.barh(y, feat, left=np.array(solo) + np.array(colead),
            color="#f59e0b", label="As feature (someone else leads)")
    for i, g in enumerate(GENRES):
        ax.text(solo[i] / 2, i, f"{solo[i]:.0f}%", ha="center",
                va="center", color="white", fontsize=9, fontweight="bold")
    ax.set_yticks(y, [f"{LABELS[g]} (n={res['genres'][g]['n']})"
                      for g in GENRES])
    ax.invert_yaxis()
    ax.set_xlabel("Share of lifetime Spotify streams, all roster streams pooled (%)")
    ax.set_title("Who owns the streams under the artist's name?")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    ax.set_xlim(0, 100)
    save(fig, "01_stream_ownership.png")

    # 2. depth strip + median
    fig, ax = plt.subplots(figsize=(8, 4.4))
    rng = np.random.default_rng(7)
    for i, g in enumerate(GENRES):
        sub = df[df.genre == g].depth.dropna()
        ax.scatter(sub, i + rng.normal(0, 0.09, len(sub)), s=16,
                   color=COLORS[g], alpha=0.55, edgecolors="none")
        med = sub.median()
        ax.plot([med, med], [i - 0.32, i + 0.32], color="black", lw=2)
        ax.text(med, i - 0.45, f"{med:.3f}", ha="center", fontsize=9,
                fontweight="bold")
    ax.set_yticks(range(len(GENRES)), [LABELS[g] for g in GENRES])
    ax.invert_yaxis()
    ax.set_xlabel("Daily streams per monthly listener (audience depth)")
    ax.set_title("Dance audiences are wide and shallow")
    ax.set_xlim(0, 0.42)
    save(fig, "02_audience_depth.png")

    # 3. solo share vs depth scatter, dance labeled extremes
    fig, ax = plt.subplots(figsize=(8, 5))
    for g in GENRES:
        sub = df[df.genre == g]
        ax.scatter(sub.solo_share * 100, sub.depth, s=28, alpha=0.6,
                   color=COLORS[g], label=LABELS[g], edgecolors="none")
    dance = df[df.genre == "dance"]
    for _, r in pd.concat([dance.nlargest(3, "depth"),
                           dance.nsmallest(3, "depth")]).iterrows():
        ax.annotate(r.artist, (r.solo_share * 100, r.depth), fontsize=7.5,
                    xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel("Solo share of lifetime streams (%)")
    ax.set_ylabel("Daily streams per monthly listener")
    ax.set_title("Dance is alone in the corner: low ownership, low depth")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    save(fig, "03_solo_vs_depth.png")

    # 4. solo tracks vs solo streams (the gap)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.arange(len(GENRES))
    tracks = [res["genres"][g]["solo_track_share"]["median"] * 100
              for g in GENRES]
    streams = [res["genres"][g]["solo_share"]["median"] * 100 for g in GENRES]
    ax.bar(x - 0.2, tracks, 0.4, color="#a8a29e",
           label="Solo share of tracks in catalog")
    ax.bar(x + 0.2, streams, 0.4, color="#7c3aed",
           label="Solo share of streams")
    for i in range(len(GENRES)):
        ax.text(x[i] - 0.2, tracks[i] + 1.5, f"{tracks[i]:.0f}%",
                ha="center", fontsize=9)
        ax.text(x[i] + 0.2, streams[i] + 1.5, f"{streams[i]:.0f}%",
                ha="center", fontsize=9, fontweight="bold")
    ax.set_xticks(x, [LABELS[g] for g in GENRES])
    ax.set_ylabel("Median artist (%)")
    ax.set_title("The solo catalog exists. It just does not collect.")
    ax.legend(frameon=False, fontsize=8)
    ax.set_ylim(0, 112)
    save(fig, "04_solo_tracks_vs_streams.png")

    # 5. dance cohorts
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
    cohorts = ["pioneer", "peak-edm", "new-wave"]
    clabels = ["Pioneer\n(pre-2013)", "Peak EDM\n(2013-18)",
               "New wave\n(post-2018)"]
    for ax, col, title, fmt in [
            (axes[0], "solo_share", "Solo share of streams", "{:.0f}%"),
            (axes[1], "depth", "Streams / listener / day", "{:.3f}")]:
        vals = [res["dance_cohorts"][c][col]["median"] for c in cohorts]
        lo = [res["dance_cohorts"][c][col]["ci_lo"] for c in cohorts]
        hi = [res["dance_cohorts"][c][col]["ci_hi"] for c in cohorts]
        if col == "solo_share":
            vals = [v * 100 for v in vals]
            lo = [v * 100 for v in lo]
            hi = [v * 100 for v in hi]
        ax.bar(clabels, vals, color=["#4c1d95", "#7c3aed", "#c4b5fd"])
        ax.errorbar(clabels, vals,
                    yerr=[np.array(vals) - np.array(lo),
                          np.array(hi) - np.array(vals)],
                    fmt="none", ecolor="black", capsize=4, lw=1)
        for i, v in enumerate(vals):
            ax.text(i, v + max(vals) * 0.03, fmt.format(v), ha="center",
                    fontsize=9, fontweight="bold")
        ax.set_title(title, fontsize=10)
    fig.suptitle("Three generations of dance, same rented audience",
                 fontweight="bold")
    save(fig, "05_dance_cohorts.png")

    # 6. tier-matched solo share
    tier = pd.read_csv(os.path.join(BASE, "output", "tier_matched.csv"))
    fig, ax = plt.subplots(figsize=(8, 4.4))
    tiers = ["Q1 smallest", "Q2", "Q3", "Q4", "Q5 biggest"]
    for g in GENRES:
        sub = tier[tier.genre == g].set_index("tier").reindex(tiers)
        vals = (sub.solo_share * 100).where(sub.n >= 5)
        ax.plot(tiers, vals, marker="o", lw=2,
                color=COLORS[g], label=LABELS[g])
    ax.set_ylabel("Median solo share of streams (%)")
    ax.set_xlabel("Lifetime-streams quintile (pooled roster)")
    ax.set_title("It is not a size effect: dance is last at every tier")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    save(fig, "06_tier_matched.png")


if __name__ == "__main__":
    main()
