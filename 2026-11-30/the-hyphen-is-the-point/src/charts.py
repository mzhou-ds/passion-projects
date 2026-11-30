"""Charts for The Hyphen Is the Point.

Style: plain matplotlib, muted palette, titles written as findings,
values labelled directly so each chart survives without the README.
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update({
    "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#888888", "axes.labelcolor": "#222222",
    "xtick.color": "#333333", "ytick.color": "#333333",
    "figure.facecolor": "white", "axes.facecolor": "white",
})
C = {"vm": "#8c8c8c", "origin": "#b03030", "mt": "#2e6f8e",
     "single": "#b03030", "multi": "#e8a838", "accent": "#2e6f8e"}

with open("output/findings.json") as f:
    F = json.load(f)

# ---- 1. Identity vs language vs visibility, by generation ----------------
ivl = pd.DataFrame(F["identity_vs_language"])
gens = ["1st gen", "2nd gen", "3rd+ gen"]
x = np.arange(3)
w = 0.26
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.bar(x - w, ivl["visible_minority_chinese"], w, label="Identify as visibly Chinese", color=C["vm"])
ax.bar(x, ivl["report_chinese_origin"], w, label="Report Chinese origin", color=C["origin"])
ax.bar(x + w, ivl["chinese_mother_tongue"], w, label="Chinese mother tongue", color=C["mt"])
for i, row in ivl.iterrows():
    for j, col in enumerate(["visible_minority_chinese", "report_chinese_origin", "chinese_mother_tongue"]):
        v = row[col]
        ax.text(i + (j - 1) * w, v + 30000, f"{v:,}", ha="center", fontsize=9, color="#333333")
ax.set_xticks(x, ["First generation\n(born abroad)", "Second generation\n(born in Canada)", "Third generation or more"])
ax.set_ylabel("People")
ax.set_title("By the third generation, the language is gone but the identity is not", fontsize=13, pad=12)
ax.legend(frameon=False, loc="upper right")
ax.set_ylim(0, 1_380_000)
ax.yaxis.set_major_formatter(lambda v, p: f"{v/1e6:.1f}M" if v >= 1e6 else f"{v/1e3:.0f}k")
fig.tight_layout()
fig.savefig("charts/identity_vs_language.png", dpi=150)
plt.close(fig)

# ---- 2. Chinese-only collapses, Chinese-plus holds ------------------------
fig, ax = plt.subplots(figsize=(10, 5.6))
single = ivl["chinese_only_origin"].values
multi = ivl["chinese_plus_other_origin"].values
ax.bar(gens, single, label="Chinese only", color=C["single"])
ax.bar(gens, multi, bottom=single, label="Chinese + another origin", color=C["multi"])
for i in range(3):
    ax.text(i, single[i] / 2, f"{single[i]:,}", ha="center", color="white", fontsize=10, fontweight="bold")
    ax.text(i, single[i] + multi[i] / 2, f"{multi[i]:,}", ha="center", color="#333333", fontsize=10, fontweight="bold")
ax.set_ylabel("People reporting Chinese origin")
ax.set_title("“Chinese only” collapses 98% across generations. “Chinese plus” does not.",
             fontsize=13, pad=12)
ax.legend(frameon=False, loc="upper right")
ax.set_ylim(0, 1_350_000)
ax.yaxis.set_major_formatter(lambda v, p: f"{v/1e6:.1f}M" if v >= 1e6 else f"{v/1e3:.0f}k")
fig.tight_layout()
fig.savefig("charts/chinese_only_vs_plus.png", dpi=150)
plt.close(fig)

# ---- 3. Hyphenation league table ------------------------------------------
league = pd.read_csv("output/league_table.csv", index_col=0)
order = league.sort_values("1st gen").index.tolist()
y = np.arange(len(order))
fig, ax = plt.subplots(figsize=(10, 6.4))
ax.barh(y - 0.28, league.loc[order, "1st gen"], 0.26, label="1st generation", color="#c9c9c9")
ax.barh(y, league.loc[order, "2nd gen"], 0.26, label="2nd generation", color="#e8a838")
ax.barh(y + 0.28, league.loc[order, "3rd+ gen"], 0.26, label="3rd+ generation", color="#b03030")
ax.set_yticks(y, order)
ax.invert_yaxis()
ax.set_xlabel("% reporting that origin plus at least one other origin")
ax.set_title("Every group hyphenates by the third generation — but the starting points differ wildly",
             fontsize=13, pad=12)
ax.legend(frameon=False, loc="lower right")
ax.set_xlim(0, 100)
for i, o in enumerate(order):
    ax.text(league.loc[o, "3rd+ gen"] + 1.5, i + 0.28, f"{league.loc[o, '3rd+ gen']:.0f}%", va="center", fontsize=9)
fig.tight_layout()
fig.savefig("charts/hyphenation_league.png", dpi=150)
plt.close(fig)

# ---- 4. Partner-market size vs gen-2 hyphenation ---------------------------
city = pd.read_csv("output/chinese_hyphenation_by_city.csv", index_col=0)
share = {"Toronto": 11.1, "Vancouver": 19.6, "Montreal": 2.5,
         "Calgary": 6.4, "Edmonton": 4.5, "Ottawa-Gatineau": 3.4}
xs = [share[g] for g in city.index if g in share]
ys = [city.loc[g, "2nd gen"] for g in city.index if g in share]
labels = [g for g in city.index if g in share]
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.scatter(xs, ys, s=110, color=C["origin"], zorder=3)
m, b = np.polyfit(xs, ys, 1)
xx = np.linspace(0, 21, 50)
ax.plot(xx, m * xx + b, color="#999999", linestyle="--", linewidth=1.2, zorder=2)
for xi, yi, lab in zip(xs, ys, labels):
    ax.annotate(lab, (xi, yi), textcoords="offset points", xytext=(8, 6), fontsize=10)
ax.set_xlabel("Chinese share of the metro population (%)")
ax.set_ylabel("2nd-generation hyphenation (%)")
ax.set_title("Bigger co-ethnic partner market, less hyphenation (r = −0.89, 6 metros)",
             fontsize=13, pad=12)
ax.set_xlim(0, 22)
ax.set_ylim(20, 45)
fig.tight_layout()
fig.savefig("charts/partner_market.png", dpi=150)
plt.close(fig)

# ---- 5. Age gradient: hyphenation is a cohort story -----------------------
age = pd.read_csv("output/chinese_hyphenation_by_age.csv", index_col=0)
ages = ["0–14", "15–24", "25–34", "35–44", "45–54", "55–64", "65–74", "75+"]
fig, ax = plt.subplots(figsize=(10, 5.6))
for gen, color, ls in [("1st gen", "#c9c9c9", "-"), ("2nd gen", "#e8a838", "-"), ("3rd+ gen", "#b03030", "-")]:
    ax.plot(ages, age[gen], marker="o", color=color, linewidth=2.2, label=gen)
ax.set_xlabel("Age in 2021")
ax.set_ylabel("Hyphenation (%)")
ax.set_title("Hyphenation is a cohort story, not an age story: the young are mixed in every generation",
             fontsize=12, pad=12)
ax.legend(frameon=False, loc="upper right")
ax.set_ylim(0, 90)
ax.grid(axis="y", color="#eeeeee")
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("charts/age_gradient.png", dpi=150)
plt.close(fig)

print("charts written")
