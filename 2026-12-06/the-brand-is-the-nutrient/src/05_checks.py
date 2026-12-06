"""05_checks.py — robustness. Does the within-category story survive:
  1. log scale (kills the skew / high-value categories),
  2. equal category weights (downsample every category to n=50),
  3. dropping the biggest brand in each curated food,
  4. dropping the top 3 brands in each curated food,
  5. median-based dispersion instead of variance,
  6. categories with >=50 products only,
and how much of the within-category spread is just transcription noise?
Noise floor: identical products listed twice (same normalised brand +
product name) — their spread is noise + reformulation, not recipe.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

import sys
sys.path.insert(0, "src")
from importlib import import_module
dec = import_module("02_decomposition")
var_components = dec.var_components

rng = np.random.default_rng(7)
NUTS = ["sugars_100g", "sodium_100g", "saturated-fat_100g", "fiber_100g",
        "nutriscore_num"]


def curated_icc(cur, col, min_cat=30):
    d = cur[["curated", col]].dropna()
    cnt = d["curated"].value_counts()
    d = d[d["curated"].isin(cnt[cnt >= min_cat].index)]
    vc = var_components(d, col, "curated")
    return vc["within_share"] if vc else np.nan


def main():
    df = pd.read_csv("data/clean_products.csv", low_memory=False)
    cur = df[df["curated"].notna()].copy()
    checks = {}

    # 1. log scale
    log_rows = {}
    for col in NUTS:
        d = cur[["curated", col]].dropna()
        d = d.assign(v=np.log1p(d[col]))
        cnt = d["curated"].value_counts()
        d = d[d["curated"].isin(cnt[cnt >= 30].index)]
        vc = var_components(d, "v", "curated")
        log_rows[col] = round(vc["within_share"], 3) if vc else None
    checks["log_scale_within_share"] = log_rows
    print("LOG-SCALE within shares:", log_rows)

    # 2. equal category weights: subsample each curated food to <=50
    eq_rows = {}
    for col in NUTS:
        d = cur[["curated", col]].dropna()
        parts = []
        for _, g in d.groupby("curated"):
            if len(g) > 50:
                g = g.sample(50, random_state=7)
            parts.append(g)
        dd = pd.concat(parts)
        vc = var_components(dd, col, "curated")
        eq_rows[col] = round(vc["within_share"], 3) if vc else None
    checks["equal_weights_within_share"] = eq_rows
    print("EQUAL-WEIGHT within shares:", eq_rows)

    # 3/4. drop biggest brand(s) per food
    for drop_k, key in [(1, "drop_top_brand"), (3, "drop_top3_brands")]:
        rows = {}
        for col in NUTS:
            d = cur[["curated", "brand_norm", col]].dropna()
            keep = []
            for _, g in d.groupby("curated"):
                top = g["brand_norm"].value_counts().head(drop_k).index
                keep.append(g[~g["brand_norm"].isin(top)])
            dd = pd.concat(keep)
            vc = var_components(dd, col, "curated")
            rows[col] = round(vc["within_share"], 3) if vc else None
        checks[key + "_within_share"] = rows
        print(key.upper(), "within shares:", rows)

    # 5. median-based dispersion: mean IQR / median ratio within foods
    #    vs the same ratio computed on category medians (between foods)
    disp = {}
    for col in ["sugars_100g", "sodium_100g"]:
        within_ratios = []
        meds = []
        all_meds = [g[col].dropna().median() for _, g in cur.groupby("curated")
                    if len(g[col].dropna()) >= 30]
        thr = 0.1 * float(np.median(all_meds))  # drop near-zero-median foods:
        # IQR/median is meaningless when the median is ~0 (e.g. cheddar sugar)
        for _, g in cur.groupby("curated"):
            s = g[col].dropna()
            if len(s) < 30 or s.median() <= thr:
                continue
            within_ratios.append((s.quantile(0.75) - s.quantile(0.25)) / s.median())
            meds.append(s.median())
        meds = np.array(meds)
        between_ratio = (np.quantile(meds, 0.75) - np.quantile(meds, 0.25)) / np.median(meds)
        disp[col] = {"mean_within_iqr_over_median": round(float(np.mean(within_ratios)), 2),
                     "between_foods_iqr_over_median": round(float(between_ratio), 2)}
    checks["median_dispersion"] = disp
    print("MEDIAN DISPERSION:", disp)

    # 6. categories >= 50 only (curated foods with >=50 products)
    rows = {}
    for col in NUTS:
        rows[col] = round(curated_icc(cur, col, min_cat=50), 3)
    checks["min50_within_share"] = rows
    print("MIN-50 within shares:", rows)

    # --- noise floor: duplicate listings of the same product ---
    d = df.dropna(subset=["brand_norm", "product_name"]).copy()
    d["pname"] = d["product_name"].str.lower().str.strip()
    dup = d.groupby(["brand_norm", "pname"]).filter(lambda g: len(g) >= 2)
    n_dup_products = dup.groupby(["brand_norm", "pname"]).ngroups
    noise = {}
    for col in ["sugars_100g", "sodium_100g"]:
        sds = (dup.dropna(subset=[col])
               .groupby(["brand_norm", "pname"])[col].std(ddof=1))
        sds = sds.dropna()
        # overall within-food SD for comparison (curated foods)
        within_sd = []
        for _, g in cur.groupby("curated"):
            s = g[col].dropna()
            if len(s) >= 30:
                within_sd.append(s.std())
        noise[col] = {
            "n_duplicate_products": int(n_dup_products),
            "median_within_duplicate_sd": round(float(sds.median()), 3),
            "median_within_food_sd": round(float(np.median(within_sd)), 3),
            "noise_share_of_variance": round(
                float(sds.median() ** 2 / np.median(within_sd) ** 2), 3),
        }
    checks["noise_floor"] = noise
    print("NOISE FLOOR:", json.dumps(noise, indent=2))

    with open("data/checks.json", "w") as f:
        json.dump(checks, f, indent=2)


if __name__ == "__main__":
    main()
