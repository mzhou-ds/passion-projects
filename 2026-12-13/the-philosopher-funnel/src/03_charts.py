"""Charts for The Philosopher Funnel."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS = ROOT / "data", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
df = pd.read_csv(DATA / "funnel.csv")

COLORS = {"Stoic": "#c0392b", "Taoist": "#16a085", "Confucian": "#1abc9c",
          "Buddhist": "#27ae60", "Transcendentalist": "#2980b9",
          "Greek": "#8e44ad", "Enlightenment": "#d4a017",
          "Modern": "#2c3e50", "Strategist": "#e67e22"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, bbox_inches="tight")
    plt.close(fig)
    print(name)


# 1. Funnel scatter: fame vs reading
sub = df[df.downloads_30d > 0]
fig, ax = plt.subplots(figsize=(9, 6))
for trad, g in sub.groupby("tradition"):
    ax.scatter(g.pageviews_mo, g.downloads_30d, s=70, alpha=.85,
               color=COLORS[trad], label=trad, edgecolor="white")
OFFSETS = {"Ralph Waldo Emerson": (-72, 6), "Henry David Thoreau": (5, -11),
           "Jean-Jacques Rousseau": (-108, -4), "Immanuel Kant": (-58, 7),
           "Niccolò Machiavelli": (5, 5), "John Locke": (-52, -12),
           "Arthur Schopenhauer": (-88, -13), "René Descartes": (-80, 5),
           "Confucius": (5, -3)}
for _, r in sub.iterrows():
    ax.annotate(r.philosopher.split(" (")[0], (r.pageviews_mo, r.downloads_30d),
                fontsize=7.5, xytext=OFFSETS.get(r.philosopher, (4, 4)),
                textcoords="offset points")
x = np.logspace(4.3, 5.5, 50)
# log-log fit line
lx, ly = np.log10(sub.pageviews_mo), np.log10(sub.downloads_30d)
b, a = np.polyfit(lx, ly, 1)
ax.plot(x, 10 ** (a + b * np.log10(x)), "--", color="grey", lw=1,
        label="log-log fit (r=0.34)")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Wikipedia pageviews / month (human, Dec 2024–Nov 2025)")
ax.set_ylabel("Project Gutenberg downloads / 30 days (all English editions)")
ax.set_title("Fame barely predicts reading\nSpearman ρ = 0.23 (n.s.) across 26 philosophers")
ax.legend(fontsize=8, ncol=2, frameon=False)
save(fig, "01_fame_vs_reading.png")

# 2. Conversion bars
d = sub.sort_values("conv_per_1k")
fig, ax = plt.subplots(figsize=(9, 7))
ax.barh(d.philosopher, d.conv_per_1k,
        color=[COLORS[t] for t in d.tradition])
ax.set_xlabel("Gutenberg downloads per 1,000 Wikipedia pageviews")
ax.set_title("Who converts lookups into downloads?\nThe assigned (Mill, James, Plato) crush the merely famous (Buddha, Marx)")
save(fig, "02_conversion.png")

# 3. Share-of-Wikipedia trends by tradition
sdf = pd.read_csv(DATA / "share_yearly.csv", index_col=0)
years = ["2016", "2018", "2020", "2022", "2024", "2025"]
tg = sdf.groupby("tradition")[years].sum()
fig, ax = plt.subplots(figsize=(9, 5.5))
for trad in tg.index:
    lw = 3 if trad == "Stoic" else 1.6
    ax.plot([int(y) for y in years], tg.loc[trad] / tg.loc[trad, "2016"],
            marker="o", lw=lw, color=COLORS[trad], label=trad)
ax.axhline(1, color="grey", lw=.8, ls="--")
ax.set_ylabel("Share of Wikipedia views (2016 = 1.0)")
ax.set_title("Only the Stoics are gaining share\n(everyone else is flat or fading since 2016)")
ax.legend(fontsize=8, ncol=3, frameon=False)
save(fig, "03_share_trends.png")

# 4. Marcus Aurelius monthly + Gladiator II spike
pv = json.loads((DATA / "raw_pageviews.json").read_text())["Marcus_Aurelius"]
months = sorted(pv)
vals = [pv[m] / 1000 for m in months]
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(range(len(months)), vals, color=COLORS["Stoic"], lw=1.6)
ticks = [i for i, m in enumerate(months) if m.endswith("01")]
ax.set_xticks(ticks)
ax.set_xticklabels([months[i][:4] for i in ticks])
i = months.index("202411")
ax.annotate("Gladiator II\n(Nov 2024)", (i, vals[i]), xytext=(i - 38, vals[i] + 40),
            arrowprops=dict(arrowstyle="->", color="grey"), fontsize=9)
ax.set_ylabel("Human pageviews / month (thousands)")
ax.set_title("Marcus Aurelius: a decade of Stoic self-help, then a movie sequel\n"
             "(~814k excess views, Nov 2024–Feb 2025)")
save(fig, "04_marcus_spike.png")

# 5. Work/person ratio
d = df[df.work_person_ratio.notna()].sort_values("work_person_ratio")
fig, ax = plt.subplots(figsize=(9, 7))
ax.barh(d.philosopher, d.work_person_ratio,
        color=[COLORS[t] for t in d.tradition])
ax.axvline(1, color="grey", lw=.8, ls="--")
ax.set_xscale("log")
ax.set_xlabel("Flagship-work article views ÷ philosopher article views (log scale)")
ax.set_title("In the East the book is famous; in the West the man is\n"
             "Zhuangzi and Sun Tzu's books outdraw them; Emerson's Essays get 1% of Emerson")
save(fig, "05_work_vs_person.png")

# 6. Supply: editions vs downloads + per-edition
fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
for trad, g in sub.groupby("tradition"):
    axes[0].scatter(g.editions, g.downloads_30d, s=70, alpha=.85,
                    color=COLORS[trad], edgecolor="white")
for _, r in sub.iterrows():
    if r.downloads_30d > 55000 or r.editions > 19:
        axes[0].annotate(r.philosopher.split(" (")[0],
                         (r.editions, r.downloads_30d), fontsize=7.5,
                         xytext=(4, 4), textcoords="offset points")
axes[0].set_xlabel("English editions on Project Gutenberg")
axes[0].set_ylabel("Downloads / 30 days")
axes[0].set_title("Supply predicts reading (ρ = 0.72)")
d = sub.nlargest(12, "per_edition_mean").sort_values("per_edition_mean")
axes[1].barh(d.philosopher, d.per_edition_mean,
             color=[COLORS[t] for t in d.tradition])
axes[1].set_xlabel("Downloads per edition / 30 days")
axes[1].set_title("Per edition, Marcus laps the field;\nLaozi beats Plato")
save(fig, "06_supply.png")

# 7. Laozi bot audit
la = json.loads((DATA / "raw_laozi_allagents.json").read_text())
lh = json.loads((DATA / "raw_pageviews.json").read_text())["Laozi"]
months = sorted(la)
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.plot(range(len(months)), [la[m] / 1000 for m in months],
        color="grey", lw=1.6, label="All agents (incl. bots)")
ax.plot(range(len(months)), [lh[m] / 1000 for m in months],
        color=COLORS["Taoist"], lw=2, label="Human only")
ticks = [i for i, m in enumerate(months) if m.endswith("01")]
ax.set_xticks(ticks)
ax.set_xticklabels([months[i][:4] for i in ticks])
ax.set_ylabel("Laozi article views / month (thousands)")
ax.set_title("Audit: since Mar 2023, ~85% of 'Laozi' views are bots\n"
             "Naive pageviews would crown him the #1 philosopher")
ax.legend(frameon=False)
save(fig, "07_laozi_bots.png")
