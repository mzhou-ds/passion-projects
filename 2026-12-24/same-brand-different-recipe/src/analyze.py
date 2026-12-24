"""Same Brand, Different Recipe — core analysis.

Design: single-country products from Open Food Facts (US, CA, UK, FR, DE, AU),
curated shelf categories, first brand tag. The unit of comparison is the
brand x category x country cell (median of >=4 products). Country effects are
brand-matched ratios against the US cell of the same brand and category, so
assortment differences do not drive the result. A split-half placebo inside
the US gives the noise floor for cell medians.
"""
import json, re
import numpy as np
import pandas as pd

rng = np.random.default_rng(20261224)
TARGETS = {"en:united-states": "US", "en:canada": "CA", "en:united-kingdom": "UK",
           "en:france": "FR", "en:germany": "DE", "en:australia": "AU"}
COUNTRIES = ["US", "CA", "UK", "FR", "DE", "AU"]

# priority order: first matching tag wins
CATMAP = [
    ("colas", ["en:colas", "en:cola-sodas"]),
    ("sodas", ["en:sodas", "en:carbonated-drinks"]),
    ("ketchup", ["en:ketchup"]),
    ("mayonnaise", ["en:mayonnaises"]),
    ("mustard", ["en:mustards"]),
    ("peanut butter", ["en:peanut-butters"]),
    ("breakfast cereals", ["en:breakfast-cereals"]),
    ("cereal bars", ["en:cereal-bars", "en:protein-bars"]),
    ("biscuits", ["en:biscuits"]),
    ("chocolates", ["en:chocolates"]),
    ("candies", ["en:candies"]),
    ("ice cream", ["en:ice-creams", "en:ice-creams-and-sorbets"]),
    ("yogurts", ["en:yogurts"]),
    ("cheeses", ["en:cheeses"]),
    ("milks", ["en:milks"]),
    ("breads", ["en:breads"]),
    ("crisps", ["en:crisps", "en:potato-crisps"]),
    ("soups", ["en:soups"]),
    ("pizzas", ["en:pizzas"]),
    ("sausages", ["en:sausages"]),
    ("jams", ["en:jams"]),
    ("sweet spreads", ["en:sweet-spreads"]),
    ("juices", ["en:fruit-juices", "en:juices-and-nectars"]),
    ("pastas", ["en:pastas"]),
    ("honeys", ["en:honeys"]),
    ("sauces", ["en:sauces"]),
]
TAG2CAT = {}
for cat, tags in CATMAP:
    for t in tags:
        TAG2CAT.setdefault(t, cat)
PRIORITY = {cat: i for i, (cat, _) in enumerate(CATMAP)}

NUTRIENTS = {  # column -> (label, cap, min US median for ratio)
    "sugars_100g": ("sugar", 100, 1.0),
    "salt_100g": ("salt", 40, 0.1),
    "saturated-fat_100g": ("saturated fat", 100, 0.5),
    "proteins_100g": ("protein", 100, 1.0),
    "fiber_100g": ("fiber", 60, 0.5),
    "energy-kcal_100g": ("energy", 950, 50),
}

def assign_category(s):
    if not isinstance(s, str):
        return None
    best, best_p = None, 999
    for t in s.split(","):
        c = TAG2CAT.get(t)
        if c and PRIORITY[c] < best_p:
            best, best_p = c, PRIORITY[c]
    return best

def main():
    cols = ["code", "product_name", "brands_tags", "categories_tags",
            "countries_tags", "nutriscore_grade", "nova_group", "additives_n",
            "completeness", "last_modified_t"] + list(NUTRIENTS) + ["sodium_100g"]
    df = pd.read_csv("data/off_six_countries.csv.gz", usecols=cols, low_memory=False)
    print("loaded", len(df))
    res = {"n_loaded": int(len(df))}

    def tg(s):
        if not isinstance(s, str):
            return []
        return [TARGETS[t] for t in s.split(",") if t in TARGETS]
    df["tg"] = df["countries_tags"].map(tg)
    df = df[df["tg"].map(len) == 1].copy()
    df["country"] = df["tg"].map(lambda x: x[0])
    res["n_single_country"] = int(len(df))
    res["by_country"] = df["country"].value_counts().to_dict()

    # brands_tags mixes slugs ("en:heinz") and display names ("Heinz");
    # normalize both to the same slug so one brand is one brand
    df["brand"] = (df["brands_tags"].fillna("").str.split(",").str[0]
                   .str.replace(r"^[a-z]{2}:", "", regex=True)
                   .str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
                   .str.lower().str.replace(r"[^a-z0-9]+", "-", regex=True)
                   .str.strip("-"))
    df = df[df["brand"] != ""]
    df["category"] = df["categories_tags"].map(assign_category)
    df = df[df["category"].notna()].copy()
    # dedupe barcode, keep most complete record
    df = df.sort_values("completeness", ascending=False).drop_duplicates("code")
    # clean nutrients: impossible -> missing
    for c, (_, cap, _) in NUTRIENTS.items():
        df.loc[(df[c] < 0) | (df[c] > cap), c] = np.nan
    df["salt_100g"] = df["salt_100g"].fillna(df["sodium_100g"] * 2.5)
    df.loc[(df["salt_100g"] < 0) | (df["salt_100g"] > 40), "salt_100g"] = np.nan
    res["n_curated_branded"] = int(len(df))
    res["curated_by_country"] = df["country"].value_counts().to_dict()
    res["curated_by_category"] = df["category"].value_counts().to_dict()
    df.to_csv("data/clean_curated.csv.gz", index=False)
    print("curated", len(df), res["curated_by_country"])

    # ---- cells: brand x category x country, median of >=4 products
    agg = {c: "median" for c in NUTRIENTS}
    cells = (df.groupby(["brand", "category", "country"])
               .agg(n=("code", "size"), **{c: (c, "median") for c in NUTRIENTS},
                    nova4=("nova_group", lambda s: (s == 4).mean()),
                    additives=("additives_n", "median"))
               .reset_index())
    cells = cells[cells["n"] >= 4]
    # brand-category must appear in >=2 countries
    bc_countries = cells.groupby(["brand", "category"])["country"].nunique()
    keep = bc_countries[bc_countries >= 2].index
    cells = cells.set_index(["brand", "category"]).loc[keep].reset_index()
    res["n_cells"] = int(len(cells))
    res["n_brand_categories"] = int(len(keep))
    res["cells_by_country"] = cells["country"].value_counts().to_dict()
    cells.to_csv("output/cells.csv", index=False)
    print("cells", len(cells), "brand-cats", len(keep))

    # ---- brand-matched ratios vs US
    us = cells[cells.country == "US"].set_index(["brand", "category"])
    ratios = {}
    ratio_rows = []
    for ctry in COUNTRIES[1:]:
        sub = cells[cells.country == ctry].set_index(["brand", "category"])
        j = sub.join(us, lsuffix="_x", rsuffix="_us", how="inner")
        ratios[ctry] = {}
        for col, (label, _, min_us) in NUTRIENTS.items():
            m = j[(j[col + "_us"] >= min_us) & j[col + "_x"].notna() & (j[col + "_x"] >= 0)]
            r = (m[col + "_x"] / m[col + "_us"]).replace([np.inf], np.nan).dropna()
            if len(r) < 20:
                continue
            boot = [np.median(rng.choice(r.values, len(r), replace=True))
                    for _ in range(1000)]
            ratios[ctry][label] = {
                "median_ratio": float(r.median()), "n": int(len(r)),
                "p25": float(r.quantile(.25)), "p75": float(r.quantile(.75)),
                "share_lower": float((r < 1).mean()),
                "ci95": [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))],
            }
            for (brand, cat), rv in r.items():
                ratio_rows.append({"country": ctry, "nutrient": label, "brand": brand,
                                   "category": cat, "ratio": rv,
                                   "us_value": float(m.loc[(brand, cat), col + "_us"]),
                                   "value": float(m.loc[(brand, cat), col + "_x"])})
    res["ratios_vs_us"] = ratios
    pd.DataFrame(ratio_rows).to_csv("output/matched_ratios.csv", index=False)
    for ctry in COUNTRIES[1:]:
        print(ctry, {k: (round(v["median_ratio"], 3), v["n"])
                     for k, v in ratios[ctry].items()})

    # ---- pairwise country distance: mean |log ratio| across nutrients, brand-matched
    dist = {}
    for i, a in enumerate(COUNTRIES):
        for b in COUNTRIES[i + 1:]:
            A = cells[cells.country == a].set_index(["brand", "category"])
            B = cells[cells.country == b].set_index(["brand", "category"])
            j = A.join(B, lsuffix="_a", rsuffix="_b", how="inner")
            vals = []
            for col, (label, _, min_us) in NUTRIENTS.items():
                if label == "fiber":
                    continue  # labeling completeness differs too much
                m = j[(j[col + "_a"] >= min_us) & (j[col + "_b"] >= min_us)]
                if len(m) >= 20:
                    vals.append(np.abs(np.log(m[col + "_b"] / m[col + "_a"])).median())
            if vals:
                dist[f"{a}-{b}"] = {"median_abs_log_ratio_mean": float(np.mean(vals)),
                                    "per_nutrient": [float(v) for v in vals]}
    res["country_distance"] = dist
    print("distance", {k: round(v["median_abs_log_ratio_mean"], 3) for k, v in dist.items()})

    # ---- variance decomposition on cell medians (log1p), weighted by sqrt(n)
    decomp = {}
    for col, (label, _, _) in NUTRIENTS.items():
        d = cells[cells[col].notna()].copy()
        d["y"] = np.log1p(d[col])
        w = np.sqrt(d["n"].values)
        y = d["y"].values
        def r2_of(groups):
            gm = d.groupby(groups)["y"].transform(
                lambda s: np.average(s, weights=np.sqrt(d.loc[s.index, "n"])))
            ss_res = np.sum(w * (y - gm.values) ** 2)
            ss_tot = np.sum(w * (y - np.average(y, weights=w)) ** 2)
            return 1 - ss_res / ss_tot
        r2_cat = r2_of("category")
        d["bc"] = d["brand"] + "|" + d["category"]
        r2_bc = r2_of("bc")
        # country within brand-category: demean by bc, regress on country dummies
        d["y_dm"] = d["y"] - d.groupby("bc")["y"].transform("mean")
        X = pd.get_dummies(d["country"], drop_first=True).astype(float)
        X_dm = X - X.groupby(d["bc"].values).transform("mean")
        beta, *_ = np.linalg.lstsq(X_dm.values * w[:, None], d["y_dm"].values * w,
                                   rcond=None)
        pred = X_dm.values @ beta
        ss_within = np.sum(w * d["y_dm"].values ** 2)
        ss_country = np.sum(w * pred ** 2)
        decomp[label] = {
            "r2_category": float(r2_cat), "r2_brand_category": float(r2_bc),
            "country_share_of_within_brandcat": float(ss_country / ss_within),
            "country_share_of_total": float((1 - r2_bc) * ss_country / ss_within),
            "n_cells": int(len(d)),
        }
    res["variance_decomposition"] = decomp
    print("decomp", json.dumps(decomp, indent=1))

    # ---- placebo: split US products in half, brand-cat medians, ratio dispersion
    us_prod = df[df.country == "US"].copy()
    us_prod["half"] = rng.integers(0, 2, len(us_prod))
    placebo = {}
    for col, (label, _, min_us) in NUTRIENTS.items():
        med = (us_prod.groupby(["brand", "category", "half"])[col]
               .agg(["median", "size"]).reset_index())
        med = med[med["size"] >= 4]
        piv = med.pivot_table(index=["brand", "category"], columns="half",
                              values="median").dropna()
        piv = piv[(piv[0] >= min_us) & (piv[1] >= 0)]
        r = piv[1] / piv[0]
        placebo[label] = {"n": int(len(r)), "median_ratio": float(r.median()),
                          "median_abs_log_ratio": float(np.abs(np.log(r.replace(0, np.nan))).median())}
    res["placebo_us_split_half"] = placebo
    print("placebo", placebo)

    # ---- soda sugar levy thresholds (product level)
    soda = df[df.category.isin(["colas", "sodas"]) & df["sugars_100g"].notna()]
    levy = {}
    for ctry in COUNTRIES:
        s = soda[soda.country == ctry]["sugars_100g"]
        if len(s) < 100:
            continue
        levy[ctry] = {"n": int(len(s)), "median": float(s.median()),
                      "share_le5": float((s <= 5).mean()),
                      "share_5_8": float(((s > 5) & (s <= 8)).mean()),
                      "share_gt8": float((s > 8).mean()),
                      "share_zero": float((s <= 0.5).mean())}
    res["soda_sugar"] = levy
    print("soda", levy)
    bins = np.arange(0, 14.01, 0.5)
    hist = {}
    for ctry in COUNTRIES:
        s = soda[soda.country == ctry]["sugars_100g"]
        h, _ = np.histogram(s, bins=bins)
        hist[ctry] = (h / max(len(s), 1)).tolist()
    res["soda_sugar_hist"] = {"bins": bins.tolist(), "share": hist}

    # ---- bread salt
    bread = df[(df.category == "breads") & df["salt_100g"].notna()]
    res["bread_salt"] = {c: {"n": int((bread.country == c).sum()),
                             "median": float(bread[bread.country == c]["salt_100g"].median()),
                             "share_le_1_1": float((bread[bread.country == c]["salt_100g"] <= 1.1).mean())}
                         for c in COUNTRIES if (bread.country == c).sum() >= 100}
    print("bread salt", res["bread_salt"])

    # ---- category x country medians (product level) for charts/explorer
    med = (df.groupby(["category", "country"])
             .agg(n=("code", "size"),
                  **{c: (c, "median") for c in NUTRIENTS}).reset_index())
    med.to_csv("output/category_country_medians.csv", index=False)

    # ---- famous-brand cells for examples
    famous = ["heinz", "nutella", "coca-cola", "pepsi", "kellogg-s", "nestle",
              "oreo", "jif", "skippy", "kraft", "danone", "unilever", "mars",
              "pringles", "lay-s", "walkers", "barilla", "philadelphia", "fanta",
              "sprite", "red-bull", "monster", "gatorade", "tropicana", "hellmann-s"]
    ex = cells[cells.brand.isin(famous)].sort_values(["brand", "category", "country"])
    ex.to_csv("output/famous_brand_cells.csv", index=False)
    print(ex.to_string())

    with open("output/results.json", "w") as f:
        json.dump(res, f, indent=1)
    print("wrote output/results.json")

if __name__ == "__main__":
    main()
