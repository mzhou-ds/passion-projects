"""Charts for 'Canada's Netflix twin is Iceland' (reads data/*.csv)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA, CHARTS = BASE / "data", BASE / "charts"
CHARTS.mkdir(exist_ok=True)
RED, BLUE, GREY, DARK = "#d80621", "#3c3b6e", "#b8b8b8", "#222222"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, bbox_inches="tight")
    plt.close(fig)
    print(name)


def nearest_neighbours():
    p = pd.read_csv(DATA / "ca_us_partners.csv")
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharex=True)
    for ax, cut, title in zip(axes, ["overall", "films", "tv"],
                              ["All lists", "Films only", "TV only"]):
        d = p[(p.cut == cut) & (p.base == "CA")].head(8).iloc[::-1]
        colors = [BLUE if x == "US" else RED if x == "IS" else GREY
                  for x in d.partner]
        ax.barh(d.partner_name, d.mean_overlap, color=colors)
        for y, v in enumerate(d.mean_overlap):
            ax.text(v + 0.08, y, f"{v:.2f}", va="center", fontsize=8)
        ax.set_title(title)
        ax.set_xlim(0, 8.4)
    axes[0].set_xlabel("Mean shared titles per Top 10 list, Canada vs partner")
    fig.suptitle("Canada's closest Netflix charts: Iceland first, America third\n"
                 "(Films: America is 32nd)", fontweight="bold")
    save(fig, "canada_nearest_neighbours.png")


def overlap_over_time():
    w = pd.read_csv(DATA / "weekly_ca_us_overlap.csv", parse_dates=["week"])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for cat, color in [("TV", BLUE), ("Films", RED)]:
        d = w[w.category == cat].set_index("week").overlap
        ax.plot(d.index, d.rolling(13, center=True).mean(), color=color,
                lw=2.2, label=f"{cat} (mean {d.mean():.2f} of 10)")
        ax.plot(d.index, d, color=color, alpha=0.12, lw=0.7)
    ax.set_ylim(0, 10)
    ax.set_ylabel("Shared titles in CA and US Top 10")
    ax.set_title("Same TV country, different film country\n"
                 "Canada-US Top 10 overlap, 13-week rolling mean",
                 fontweight="bold")
    ax.legend(frameon=False)
    save(fig, "ca_us_overlap_over_time.png")


def breadth_scatter():
    p = pd.read_csv(DATA / "breadth_profile.csv")
    wide = p.pivot(index=["country_iso2", "country_name"], columns="category",
                   values="median_breadth").reset_index()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.scatter(wide.Films, wide.TV, s=28, color=GREY, alpha=0.8)
    labels = {"US": (BLUE, (7, 5)), "CA": (RED, (-95, 8)),
              "IS": (DARK, (7, 5)), "KR": (DARK, (7, 5)),
              "JP": (DARK, (7, -4)), "GB": (DARK, (7, -13)),
              "AU": (DARK, (7, 6)), "IN": (DARK, (7, 3))}
    for iso, (color, offset) in labels.items():
        r = wide[wide.country_iso2 == iso].iloc[0]
        ax.scatter([r.Films], [r.TV], s=90, color=color, zorder=3)
        ax.annotate(f"{r.country_name} ({r.Films:.0f}, {r.TV:.0f})",
                    (r.Films, r.TV), textcoords="offset points",
                    xytext=offset, fontsize=9,
                    fontweight="bold" if iso in ("US", "CA") else "normal")
    ax.set_xlabel("Median breadth of a Films Top 10 title "
                  "(countries charting it the same week)")
    ax.set_ylabel("Median breadth, TV")
    ax.set_title("America's film chart is the local one\n"
                 "Only South Korea and Japan chart more territorial films",
                 fontweight="bold")
    save(fig, "breadth_scatter.png")


def conditional():
    d = pd.read_csv(DATA / "conditional_overlap.csv")
    order = ["1-2", "3-5", "6-10", "11-20", "21-40", "41+"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, direction, title in zip(axes, ["CA->US", "US->CA"],
                                    ["Canadian chart title also in US Top 10",
                                     "US chart title also in Canadian Top 10"]):
        for cat, color in [("Films", RED), ("TV", BLUE)]:
            t = (d[(d.direction == direction) & (d.category == cat)]
                 .set_index("b_bin").reindex(order))
            ax.plot(order, t["mean"] * 100, marker="o", color=color, lw=2.2,
                    label=cat)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Breadth: countries charting the title that week")
        ax.set_ylim(0, 100)
    axes[0].set_ylabel("% also charting across the border")
    axes[0].legend(frameon=False)
    fig.suptitle("Global titles cross the border. Territorial titles do not.",
                 fontweight="bold")
    save(fig, "conditional_overlap_by_breadth.png")


def skew():
    s = json.load(open(DATA / "summary.json"))
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, rows, title, color in [
            (axes[0], s["ca_skew_top"][:7], "Charts in Canada, not America", RED),
            (axes[1], s["us_skew_top"][:7], "Charts in America, not Canada", BLUE)]:
        titles = [r[1] for r in rows][::-1]
        ca = [r[2] for r in rows][::-1]
        us = [r[3] for r in rows][::-1]
        y = range(len(titles))
        ax.barh([i + 0.2 for i in y], ca, height=0.38, color=RED,
                label="Canada weeks")
        ax.barh([i - 0.2 for i in y], us, height=0.38, color=BLUE,
                label="US weeks")
        ax.set_yticks(list(y), titles, fontsize=8.5)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Weeks in Top 10, 2021-2026")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("The border in title form: rights windows, not taste",
                 fontweight="bold")
    save(fig, "title_skew.png")


if __name__ == "__main__":
    nearest_neighbours()
    overlap_over_time()
    breadth_scatter()
    conditional()
    skew()
