import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})
COLORS = {"US": "#b03a2e", "CA": "#d64541", "UK": "#2471a3",
          "FR": "#7d3c98", "DE": "#b7950b", "AU": "#229954"}
res = json.load(open("output/results.json"))
res2 = json.load(open("output/results2.json"))

# 1. brand-matched ratios vs US
nuts = ["sugar", "salt", "saturated fat", "protein", "energy"]
ctries = ["CA", "UK", "FR", "DE", "AU"]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for i, nut in enumerate(nuts):
    for j, c in enumerate(ctries):
        v = res["ratios_vs_us"][c].get(nut)
        if not v:
            continue
        y = i + (j - 2) * 0.14
        ax.errorbar(v["median_ratio"], y,
                    xerr=[[v["median_ratio"] - v["ci95"][0]],
                          [v["ci95"][1] - v["median_ratio"]]],
                    fmt="o", color=COLORS[c], ms=5, capsize=2, lw=1,
                    label=c if i == 0 else None)
ax.axvline(1, color="k", lw=1)
ax.set_yticks(range(len(nuts)), nuts)
ax.set_xlabel("median nutrient per 100 g vs same brand + category in the US (=1.00)")
ax.set_title("The recipe barely changes at the border\nbrand-matched ratios vs US, 95% bootstrap CI")
ax.legend(title="country", frameon=False, ncol=5, loc="lower center",
          bbox_to_anchor=(0.5, -0.30))
fig.tight_layout(); fig.savefig("charts/01_ratios_vs_us.png"); plt.close(fig)

# 2. variance decomposition
fig, ax = plt.subplots(figsize=(8.5, 4.2))
labels = list(res["variance_decomposition"].keys())
cat = [res["variance_decomposition"][k]["r2_category"] for k in labels]
brand = [res["variance_decomposition"][k]["r2_brand_category"] -
         res["variance_decomposition"][k]["r2_category"] for k in labels]
rest = [1 - res["variance_decomposition"][k]["r2_brand_category"] for k in labels]
y = np.arange(len(labels))
ax.barh(y, cat, color="#2471a3", label="category")
ax.barh(y, brand, left=cat, color="#f39c12", label="brand within category")
ax.barh(y, rest, left=np.array(cat) + np.array(brand), color="#bdc3c7",
        label="country + assortment mix + noise")
ax.set_yticks(y, labels); ax.set_xlim(0, 1)
ax.set_xlabel("share of variance in log nutrient across brand x category x country cells")
ax.set_title("Category and brand are almost the whole recipe")
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.24), ncol=3)
for i, k in enumerate(labels):
    ax.text(res["variance_decomposition"][k]["r2_brand_category"] + 0.01, i,
            f"{res['variance_decomposition'][k]['r2_brand_category']:.0%}",
            va="center", fontsize=9)
fig.tight_layout(); fig.savefig("charts/02_variance.png"); plt.close(fig)

# 3. soda sugar levy bands
fig, ax = plt.subplots(figsize=(8.5, 4.4))
order = ["US", "CA", "AU", "DE", "FR", "UK"]
le5 = [res["soda_sugar"][c]["share_le5"] * 100 for c in order]
mid = [res["soda_sugar"][c]["share_5_8"] * 100 for c in order]
hi = [res["soda_sugar"][c]["share_gt8"] * 100 for c in order]
x = np.arange(len(order))
ax.bar(x, le5, color="#229954", label="<=5 g/100 g (UK levy-free)")
ax.bar(x, mid, bottom=le5, color="#f39c12", label="5-8 g (UK lower levy band)")
ax.bar(x, hi, bottom=np.array(le5) + np.array(mid), color="#b03a2e",
       label=">8 g (UK higher levy band)")
for i, c in enumerate(order):
    ax.text(i, le5[i] + mid[i] + hi[i] / 2, f"{hi[i]:.0f}%", ha="center",
            va="center", color="white", fontweight="bold")
ax.set_xticks(x, order); ax.set_ylabel("% of soda products")
ax.set_title("Where a tax prices sugar, the shelf moves\nsoda sugar distribution by country")
ax.legend(frameon=False, fontsize=8.5)
fig.tight_layout(); fig.savefig("charts/03_soda_levy.png"); plt.close(fig)

# 4. ingredient mentions
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
ing = res2["ingredient_mentions"]
for ax, (cat, keys, title) in zip(axes, [
        ("sodas", ["corn_syrup", "artificial_sweetener"], "sodas: sweetener system"),
        ("biscuits", ["corn_syrup", "palm_oil"], "biscuits: syrup and palm oil")]):
    order = ["US", "CA", "UK", "FR", "DE", "AU"]
    x = np.arange(len(order)); w = 0.38
    for k, key in enumerate(keys):
        vals = [ing[cat].get(c, {}).get(key, np.nan) * 100 for c in order]
        ax.bar(x + (k - 0.5) * w, vals, w, label=key.replace("_", " "),
               color=["#b03a2e", "#2471a3"][k])
    ax.set_xticks(x, order); ax.set_title(title, fontsize=10)
    ax.legend(frameon=False, fontsize=8.5)
axes[0].set_ylabel("% of products listing the ingredient")
fig.suptitle("The ingredient list has a passport even when the calories do not")
fig.tight_layout(); fig.savefig("charts/04_ingredients.png"); plt.close(fig)

# 5. category cliffs vs US (brand-matched)
picks = [("sugar", "sodas", "UK"), ("sugar", "breakfast cereals", "UK"),
         ("salt", "breakfast cereals", "UK"), ("salt", "breads", "UK"),
         ("saturated fat", "crisps", "UK"), ("saturated fat", "crisps", "CA"),
         ("sugar", "sodas", "CA"), ("sugar", "biscuits", "CA"),
         ("saturated fat", "yogurts", "FR"), ("saturated fat", "yogurts", "UK")]
r = pd.read_csv("output/matched_ratios.csv")
fig, ax = plt.subplots(figsize=(8.5, 4.8))
for i, (nut, cat, c) in enumerate(picks):
    g = r[(r.nutrient == nut) & (r.category == cat) & (r.country == c)]
    ax.barh(i, g.ratio.median(), color=COLORS[c])
    ax.text(g.ratio.median() + 0.03, i, f"{g.ratio.median():.2f} (n={len(g)})",
            va="center", fontsize=9)
ax.axvline(1, color="k", lw=1)
ax.set_yticks(range(len(picks)),
              [f"{c} {cat} {nut}" for nut, cat, c in picks])
ax.set_xlabel("brand-matched median ratio vs US")
ax.set_title("Country effects are cliffs in regulated categories, flat elsewhere")
fig.tight_layout(); fig.savefig("charts/05_category_cliffs.png"); plt.close(fig)

# 6. assortment vs recipe
d = pd.read_csv("output/assortment_vs_recipe.csv")
fig, ax = plt.subplots(figsize=(7.5, 5.5))
for c in ctries:
    g = d[d.country == c]
    ax.scatter(g.brand_matched_ratio, g.product_median_ratio, s=45,
               color=COLORS[c], label=c, alpha=0.85)
lims = [0.1, 1.45]
ax.plot(lims, lims, color="k", lw=1, ls="--")
ax.axhline(1, color="grey", lw=0.7); ax.axvline(1, color="grey", lw=0.7)
for _, row in d.sort_values("gap", ascending=False).head(5).iterrows():
    ax.annotate(f"{row.country} {row.category} {row.nutrient}",
                (row.brand_matched_ratio, row.product_median_ratio),
                fontsize=8, xytext=(4, 4), textcoords="offset points")
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_xlabel("recipe effect: brand-matched ratio vs US")
ax.set_ylabel("shelf effect: product-median ratio vs US")
ax.set_title("Countries differ more in what they stock than in how they formulate")
ax.legend(title="country", frameon=False)
fig.tight_layout(); fig.savefig("charts/06_assortment_vs_recipe.png"); plt.close(fig)
print("charts done")
