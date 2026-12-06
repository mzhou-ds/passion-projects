"""02_decomposition.py — variance components: how much of a nutrient's
variation across the shelf sits BETWEEN categories vs WITHIN them.

Method: one-way random-effects ANOVA, method-of-moments variance
components (unbalanced). ICC = between / (between + within).
Cluster bootstrap (resample categories) for 95% CIs on the shelf-wide
ICCs. Also: per-category brand ICCs (brand as group, pooled across
curated foods) and an OLS R^2 check for how much brand dummies add
on top of category dummies.
"""
import json
import numpy as np
import pandas as pd

rng = np.random.default_rng(20261206)

NUTRIENTS = {
    "sugars_100g": "Sugar (g/100g)",
    "sodium_100g": "Sodium (g/100g)",
    "saturated-fat_100g": "Saturated fat (g/100g)",
    "fiber_100g": "Fibre (g/100g)",
    "nutriscore_num": "Nutri-Score (A=5..E=1)",
}
MIN_CAT = 30


def var_components(d, col, group):
    """Method-of-moments variance components for one-way random effects."""
    g = d.groupby(group)[col]
    n_i = g.count().values.astype(float)
    sums = g.sum().values
    sumsq = g.apply(lambda s: (s ** 2).sum()).values
    N = n_i.sum()
    k = len(n_i)
    if k < 2 or N - k < 1:
        return None
    ss_b = (sums ** 2 / n_i).sum() - sums.sum() ** 2 / N
    ss_w = sumsq.sum() - (sums ** 2 / n_i).sum()
    ms_b = ss_b / (k - 1)
    ms_w = ss_w / (N - k)
    n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
    var_b = max(0.0, (ms_b - ms_w) / n0)
    var_w = ms_w
    icc = var_b / (var_b + var_w) if (var_b + var_w) > 0 else np.nan
    return {"k": int(k), "N": int(N), "var_between": var_b,
            "var_within": var_w, "icc_between": icc,
            "within_share": 1 - icc}


def bootstrap_icc(groups, reps=200):
    """Cluster bootstrap: resample categories with replacement.
    groups: list of np arrays (one per category), precomputed."""
    k = len(groups)
    ests = []
    for _ in range(reps):
        idx = rng.integers(0, k, size=k)
        # concatenate resampled groups, tracking group sizes
        n_i = np.array([len(groups[i]) for i in idx], dtype=float)
        sums = np.array([groups[i].sum() for i in idx])
        sumsq = np.array([(groups[i] ** 2).sum() for i in idx])
        N = n_i.sum()
        ss_b = (sums ** 2 / n_i).sum() - sums.sum() ** 2 / N
        ss_w = sumsq.sum() - (sums ** 2 / n_i).sum()
        ms_b = ss_b / (k - 1)
        ms_w = ss_w / (N - k)
        n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
        var_b = max(0.0, (ms_b - ms_w) / n0)
        icc = var_b / (var_b + ms_w) if (var_b + ms_w) > 0 else np.nan
        ests.append(icc)
    ests = np.array(ests)
    return [float(np.percentile(ests, 2.5)), float(np.percentile(ests, 97.5))]


def ols_r2(y, dummies_list):
    """OLS R^2 of y on a list of dummy DataFrames (with intercept)."""
    X = np.hstack([np.ones((len(y), 1))] + [d.values for d in dummies_list])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    ss_res = (resid ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    return 1 - ss_res / ss_tot


def main():
    df = pd.read_csv("data/clean_products.csv", low_memory=False)
    out = {}

    # ---- 1. Shelf-wide: narrow categories with >= MIN_CAT products ----
    shelf = {}
    for col, label in NUTRIENTS.items():
        d = df[["narrow", col]].dropna()
        cnt = d["narrow"].value_counts()
        d = d[d["narrow"].isin(cnt[cnt >= MIN_CAT].index)]
        vc = var_components(d, col, "narrow")
        groups = [g.values for _, g in d.groupby("narrow")[col]]
        vc["ci95"] = bootstrap_icc(groups)
        vc["label"] = label
        shelf[col] = vc
        print(f"SHELF {label}: ICC between={vc['icc_between']:.3f} "
              f"[{vc['ci95'][0]:.3f}, {vc['ci95'][1]:.3f}] "
              f"within share={vc['within_share']:.3f} (k={vc['k']}, N={vc['N']})")
    out["shelf_wide"] = shelf

    # ---- 2. Curated single foods only ----
    cur = df[df["curated"].notna()].copy()
    curated = {}
    for col, label in NUTRIENTS.items():
        d = cur[["curated", col]].dropna()
        cnt = d["curated"].value_counts()
        d = d[d["curated"].isin(cnt[cnt >= MIN_CAT].index)]
        vc = var_components(d, col, "curated")
        vc["label"] = label
        curated[col] = vc
        print(f"CURATED {label}: ICC between={vc['icc_between']:.3f} "
              f"within share={vc['within_share']:.3f} (k={vc['k']}, N={vc['N']})")
    out["curated_only"] = curated

    # ---- 3. Brand ICC within each curated food (brand as group) ----
    brand_rows = []
    for col in ["sugars_100g", "sodium_100g", "saturated-fat_100g", "fiber_100g"]:
        per_cat = []
        for food, d in cur.groupby("curated"):
            d = d[["brand_norm", col]].dropna()
            cnt = d["brand_norm"].value_counts()
            d = d[d["brand_norm"].isin(cnt[cnt >= 5].index)]
            if d["brand_norm"].nunique() < 2 or len(d) < 20:
                continue
            vc = var_components(d, col, "brand_norm")
            if vc and np.isfinite(vc["icc_between"]):
                per_cat.append({"food": food, "icc_brand": vc["icc_between"],
                                "n": vc["N"], "n_brands": vc["k"]})
        w = np.array([r["n"] for r in per_cat], dtype=float)
        pooled = float(np.average([r["icc_brand"] for r in per_cat], weights=w))
        brand_rows.append({"nutrient": col, "pooled_brand_icc": pooled,
                           "per_food": per_cat})
        print(f"BRAND {col}: pooled within-food brand ICC={pooled:.3f} "
              f"over {len(per_cat)} foods")
    out["brand_within_food"] = brand_rows

    # ---- 4. OLS R^2: category dummies vs category + brand dummies ----
    r2_rows = []
    for col in ["sugars_100g", "sodium_100g"]:
        d = cur[["curated", "brand_norm", col]].dropna()
        cnt = d["brand_norm"].value_counts()
        d = d[d["brand_norm"].isin(cnt[cnt >= 5].index)].copy()
        y = np.log1p(d[col].values)
        cat_d = pd.get_dummies(d["curated"], drop_first=True, dtype=float)
        brand_d = pd.get_dummies(d["brand_norm"], drop_first=True, dtype=float)
        r2_cat = ols_r2(y, [cat_d])
        r2_both = ols_r2(y, [cat_d, brand_d])
        r2_rows.append({"nutrient": col, "n": len(d),
                        "r2_category_only": round(r2_cat, 3),
                        "r2_category_plus_brand": round(r2_both, 3),
                        "brand_added_r2": round(r2_both - r2_cat, 3)})
        print(f"R2 {col}: category={r2_cat:.3f} +brand={r2_both:.3f} "
              f"(brand adds {r2_both - r2_cat:.3f})")
    out["ols_r2"] = r2_rows

    with open("data/decomposition.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
