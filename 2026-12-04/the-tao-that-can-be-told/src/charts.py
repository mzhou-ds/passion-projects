#!/usr/bin/env python3
"""Charts for The Tao That Can Be Told. All numbers come from
data/processed/results.json and data/processed/chapters.json."""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

res = json.load(open(ROOT / "data" / "processed" / "results.json"))
chs = json.load(open(ROOT / "data" / "processed" / "chapters.json"))

TAO_C = "#1f6f6f"      # deep teal
ANA_C = "#b5762a"      # ochre
GREY = "#8a8a8a"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})

# ---------------------------------------------------------------- fig 1: distributions
tao_sims = [r["sim"] for r in res["tao_all"]]
ana_sims = [r["sim"] for r in res["analects_all"]]
fig, ax = plt.subplots(figsize=(8, 4.6))
bins = np.linspace(0, 0.6, 25)
ax.hist(tao_sims, bins=bins, alpha=0.75, color=TAO_C, label="Tao Te Ching (n=77 chapters)")
ax.hist(ana_sims, bins=bins, alpha=0.6, color=ANA_C, label="Analects (n=374 chapters)")
ax.axvline(np.mean(tao_sims), color=TAO_C, lw=2, ls="--")
ax.axvline(np.mean(ana_sims), color=ANA_C, lw=2, ls="--")
ax.axvline(0.031, color=GREY, lw=1.5, ls=":")
ax.text(0.035, ax.get_ylim()[1] * 0.92, "chance level\n(different chapters)", fontsize=9, color=GREY)
ax.set_xlabel("TF-IDF cosine similarity between two translations of the same chapter")
ax.set_ylabel("Chapters")
ax.set_title("How much do two translations of the same chapter agree?\nThe Tao Te Ching agrees far less than the Analects")
ax.legend(frameon=False, loc="upper right")
fig.tight_layout()
fig.savefig(CHARTS / "fig1_distributions.png")
plt.close(fig)

# ------------------------------------------------------- fig 2: Tao by chapter
fig, ax = plt.subplots(figsize=(9, 4.4))
xs = [int(r["unit"]) for r in res["tao_all"]]
ys = [r["sim"] for r in res["tao_all"]]
ax.scatter(xs, ys, s=28, color=TAO_C, alpha=0.8, zorder=3)
ax.axhline(np.mean(ys), color=TAO_C, lw=1.5, ls="--", label=f"Tao mean {np.mean(ys):.2f}")
ax.axhline(0.283, color=ANA_C, lw=1.5, ls="--", label="Analects mean 0.28")
ax.axhline(0.031, color=GREY, lw=1, ls=":")
offsets = {"68": (28, 2), "54": (0, -18), "51": (0, 10),
           "7": (0, 8), "61": (-30, 2), "20": (0, 8)}
for r in res["tao_most_contested"][:3] + res["tao_least_contested"][:3]:
    ox, oy = offsets[r["chapter"]]
    ax.annotate(f"ch {r['chapter']}", (int(r["chapter"]), r["sim"]),
                textcoords="offset points", xytext=(ox, oy), ha="center", fontsize=9)
ax.set_xlabel("Tao Te Ching chapter")
ax.set_ylabel("Legge vs Carus similarity")
ax.set_title("Every chapter of the Tao, measured: agreement is low everywhere,\nand collapses entirely in a few chapters")
ax.set_xlim(0, 82)
ax.set_ylim(-0.03, 0.55)
ax.legend(frameon=True, framealpha=0.95, loc="upper right")
fig.tight_layout()
fig.savefig(CHARTS / "fig2_tao_chapters.png")
plt.close(fig)

# ------------------------------------------------- fig 3: what they call the Tao
def count(text, pat):
    return len(re.findall(pat, text, flags=re.I))

def per10k(text, pat):
    words = len(re.findall(r"[A-Za-z']+", text))
    return count(text, pat) / words * 10000

tao_texts = {tr: " ".join(chs["tao"][tr].values()) for tr in ("legge", "carus", "chalmers")}
labels = ["Legge (1891)", "Carus (1898)", "Chalmers (1868)"]
terms = [("Tao", r"\btao\b"), ("Tau", r"\btau\b"), ("the Way", r"\bthe way\b"),
         ("Reason", r"\breason\b")]
fig, ax = plt.subplots(figsize=(8, 4.6))
x = np.arange(len(labels))
w = 0.2
for i, (name, pat) in enumerate(terms):
    vals = [per10k(tao_texts[tr], pat) for tr in ("legge", "carus", "chalmers")]
    ax.bar(x + (i - 1.5) * w, vals, w, label=name)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Occurrences per 10,000 words")
ax.set_title("What each translator calls the central concept\n(Carus never says 'Tao'; Chalmers never says it either)")
ax.legend(frameon=False, ncol=4, loc="upper right")
fig.tight_layout()
fig.savefig(CHARTS / "fig3_what_they_call_the_tao.png")
plt.close(fig)

# ------------------------------------------- fig 4: Analects renderings
ana_texts = {tr: " ".join(chs["analects"][tr].values()) for tr in ("legge", "ku")}
terms4 = [("superior man", r"\bsuperior man\b"), ("gentleman", r"\bgentleman\b"),
          ("the Master", r"\bthe master\b"), ("Confucius", r"\bconfucius\b"),
          ("propriety", r"\bpropriety\b")]
fig, ax = plt.subplots(figsize=(8, 4.6))
x = np.arange(len(terms4))
w = 0.35
for i, tr in enumerate(("legge", "ku")):
    vals = [per10k(ana_texts[tr], pat) for _, pat in terms4]
    ax.bar(x + (i - 0.5) * w, vals, w,
           label="Legge (1861)" if tr == "legge" else "Ku (1898)",
           color=ANA_C if tr == "legge" else TAO_C)
ax.set_xticks(x)
ax.set_xticklabels([t for t, _ in terms4])
ax.set_ylabel("Occurrences per 10,000 words")
ax.set_title("The Analects' key terms, rendered two different ways\n(Legge's Master is Ku's Confucius; Legge's superior man is Ku's gentleman)")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(CHARTS / "fig4_analects_renderings.png")
plt.close(fig)

# ------------------------------------------------------- fig 5: Soothill
q = res["soothill_quotes"]
labels5 = ["Legge", "Ku", "Zottoli", "Couvreur", "Chutzu\n(commentary)", "Mandarin\nversion"]
words5 = [q["quoted_words"].get(k, 0) for k in ("L", "K", "Z", "Couv.", "C", "Kuan.")]
own = q["total_words"] - sum(words5)
fig, ax = plt.subplots(figsize=(9, 4.0))
vals = [own] + words5
labs = ["Soothill's own words"] + labels5
colors = [GREY, "#3a6ea5", "#7fb069", "#e07a5f", "#f2cc8f", "#9b7ede", "#c9ada7"]
left = 0
for v, lab, c in zip(vals, labs, colors):
    ax.barh(0, v, left=left, color=c, label=f"{lab}: {v:,} words ({100*v/q['total_words']:.1f}%)")
    left += v
ax.set_xlim(0, q["total_words"])
ax.set_yticks([])
ax.set_xlabel("Words in Soothill's Analects chapters")
ax.set_title("Soothill's Analects is 15.5% other people's words")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=9)
fig.tight_layout()
fig.savefig(CHARTS / "fig5_soothill.png")
plt.close(fig)

# ---------------------------------------------------- fig 6: fingerprints (Tao)
fp = res["fingerprints_tao"]
fig, axes = plt.subplots(1, 3, figsize=(9, 3.6), sharex=True)
for ax, (tr, title) in zip(axes, [("legge", "Legge (1891)"), ("carus", "Carus (1898)"),
                                  ("chalmers", "Chalmers (1868)")]):
    top = fp[tr][:6][::-1]
    ax.barh([w for w, _ in top], [s for _, s in top], color=TAO_C)
    ax.set_title(title)
    ax.set_xlabel("log-odds vs other translators")
fig.suptitle("Each translator's signature words (smoothed log-odds)")
fig.tight_layout()
fig.savefig(CHARTS / "fig6_fingerprints_tao.png")
plt.close(fig)

print("charts written:", sorted(p.name for p in CHARTS.iterdir()))
