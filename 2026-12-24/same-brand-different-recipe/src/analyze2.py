"""Second pass: identical product names across countries (recipe vs assortment),
and sweetener/oil ingredient mentions by country."""
import json, re, unicodedata
import numpy as np
import pandas as pd

TARGETS = {"en:united-states": "US", "en:canada": "CA", "en:united-kingdom": "UK",
           "en:france": "FR", "en:germany": "DE", "en:australia": "AU"}
COUNTRIES = ["US", "CA", "UK", "FR", "DE", "AU"]
NUT = {"sugars_100g": "sugar", "salt_100g": "salt",
       "saturated-fat_100g": "saturated fat", "energy-kcal_100g": "energy"}

def norm_name(s, brand):
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b\d+(\.\d+)?\s*(g|kg|ml|l|oz|fl oz|pack|ct|count|x)\b", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    words = [w for w in s.split() if w not in brand.split("-") and len(w) > 1]
    return " ".join(words).strip()

def main():
    df = pd.read_csv("data/clean_curated.csv.gz", low_memory=False)
    df["brand"] = df["brand"].fillna("")
    df["name_norm"] = [norm_name(n, b) for n, b in zip(df.product_name, df.brand)]
    df = df[df.name_norm.str.len() >= 4]
    # one record per brand+name+country (median nutrients)
    g = (df.groupby(["brand", "category", "name_norm", "country"])
           .agg(n=("code", "size"), **{c: (c, "median") for c in NUT})
           .reset_index())
    multi = g.groupby(["brand", "category", "name_norm"])["country"].nunique()
    g = g.set_index(["brand", "category", "name_norm"]).loc[multi[multi >= 2].index].reset_index()
    res = {"matched_name_products": int(len(g)),
           "matched_name_groups": int((multi >= 2).sum())}
    print(res)

    # pairwise vs US for identical names
    us = g[g.country == "US"].set_index(["brand", "category", "name_norm"])
    out = {}
    examples = []
    for ctry in COUNTRIES[1:]:
        sub = g[g.country == ctry].set_index(["brand", "category", "name_norm"])
        j = sub.join(us, lsuffix="_x", rsuffix="_us", how="inner")
        out[ctry] = {}
        for col, label in NUT.items():
            m = j[(j[col + "_us"] > 0.5) & j[col + "_x"].notna()]
            if len(m) < 30:
                continue
            r = m[col + "_x"] / m[col + "_us"]
            out[ctry][label] = {
                "n": int(len(r)), "median_ratio": float(r.median()),
                "share_identical_pm2pct": float(((r > 0.98) & (r < 1.02)).mean()),
                "share_diff_gt20pct": float(((r < 0.8) | (r > 1.25)).mean()),
                "median_abs_log_ratio": float(np.abs(np.log(r.replace(0, np.nan))).median()),
            }
            if label in ("sugar", "salt"):
                mm = m.assign(ratio=r).sort_values("ratio")
                for idx, row in pd.concat([mm.head(3), mm.tail(3)]).iterrows():
                    examples.append({"country": ctry, "nutrient": label,
                                     "brand": idx[0], "category": idx[1], "name": idx[2],
                                     "us": float(row[col + "_us"]), "value": float(row[col + "_x"]),
                                     "ratio": float(row["ratio"])})
    res["matched_name_vs_us"] = out
    print(json.dumps(out, indent=1))
    pd.DataFrame(examples).to_csv("output/matched_name_examples.csv", index=False)

    # identical-name dispersion within US (same name, split codes) as placebo:
    # use product-level US duplicates of same brand+name, compare random pairs
    rng = np.random.default_rng(7)
    us_prod = df[df.country == "US"]
    placebo = {}
    for col, label in NUT.items():
        vals = []
        for _, grp in us_prod.groupby(["brand", "category", "name_norm"]):
            v = grp[col].dropna().values
            v = v[v > 0.5]
            if len(v) >= 2:
                a, b = rng.choice(v, 2, replace=False)
                vals.append(abs(np.log(b / a)))
        placebo[label] = {"n_pairs": len(vals),
                          "median_abs_log_ratio": float(np.median(vals)) if vals else None}
    res["matched_name_placebo_us"] = placebo
    print("placebo", placebo)

    # ---- ingredient mentions: chunked scan of the six-country file
    pats = {
        "corn_syrup": r"corn syrup|glucose[- ]fructose|high fructose|sirop de ma[iï]s|glucose-fructose",
        "artificial_sweetener": r"aspartame|sucralose|acesulfame|saccharin|cyclamate",
        "stevia": r"stevia|steviol|stévia",
        "palm_oil": r"palm oil|huile de palme|palmöl|palmfett",
        "sunflower_oil": r"sunflower oil|huile de tournesol|sonnenblumenöl",
        "canola_rapeseed": r"canola|rapeseed|huile de colza|rapsöl",
    }
    cats = {"sodas", "colas", "breakfast cereals", "biscuits", "crisps", "chocolates"}
    keep = df[df.category.isin(cats)][["code", "country", "category"]].drop_duplicates("code")
    code2 = {r.code: (r.country, r.category) for r in keep.itertuples()}
    counts = {}
    for chunk in pd.read_csv("data/off_six_countries.csv.gz",
                             usecols=["code", "ingredients_text"],
                             chunksize=400_000, low_memory=False, dtype=str):
        chunk = chunk[chunk.code.isin(code2)]
        for r in chunk.itertuples():
            if not isinstance(r.ingredients_text, str) or len(r.ingredients_text) < 5:
                continue
            ctry, cat = code2[r.code]
            key = (cat, ctry)
            d = counts.setdefault(key, {"n": 0, **{k: 0 for k in pats}})
            d["n"] += 1
            txt = r.ingredients_text.lower()
            for k, p in pats.items():
                if re.search(p, txt):
                    d[k] += 1
    ing = {}
    for (cat, ctry), d in sorted(counts.items()):
        if d["n"] >= 100:
            ing.setdefault(cat, {})[ctry] = {"n": d["n"],
                                             **{k: round(d[k] / d["n"], 4) for k in pats}}
    res["ingredient_mentions"] = ing
    print(json.dumps(ing, indent=1))

    with open("output/results2.json", "w") as f:
        json.dump(res, f, indent=1)

if __name__ == "__main__":
    main()
