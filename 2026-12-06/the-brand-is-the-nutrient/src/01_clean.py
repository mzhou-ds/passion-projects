"""01_clean.py — load the Open Food Facts US sample (from the 2026-10-01
health-halo build), drop physically impossible nutrient values, assign
each product a narrow shelf category and (where applicable) a curated
single-food category.

Source: Open Food Facts bulk export, US products, uniform reservoir
sample of 57,201 products (see 2026-10-01/health-halo-heist, which
built the sample with src/download_bulk.py + src/01b_sample_bulk.py).
Reused here with its own cleaning rules because the question is new:
not claims, but how much of a product's nutrition is its category
versus its brand.
"""
import json
import pandas as pd
import numpy as np

SRC = "../../2026-10-01/health-halo-heist/data/off_us_sample.tsv"
OUT = "data/clean_products.csv"
SUMMARY = "data/clean_summary.json"

# Curated single-food categories: one nominal food each. Tag -> display name.
# Assignment: a product belongs to the curated category whose tag it carries;
# if it carries two, it goes to the rarer (more specific) one.
CURATED = {
    "en:peanut-butters": "Peanut butter",
    "en:white-breads": "White bread",
    "en:ketchup": "Ketchup",
    "en:mayonnaises": "Mayonnaise",
    "en:potato-crisps": "Potato crisps",
    "en:cheddar-cheese": "Cheddar cheese",
    "en:greek-style-yogurts": "Greek yogurt",
    "en:plain-yogurts": "Plain yogurt",
    "en:whole-milks": "Whole milk",
    "en:orange-juices": "Orange juice",
    "en:salad-dressings": "Salad dressing",
    "en:pasta-sauces": "Pasta sauce",
    "en:tomato-sauces": "Tomato sauce",
    "en:bagel-breads": "Bagels",
    "en:canned-tunas": "Canned tuna",
    "en:hot-sauces": "Hot sauce",
    "en:mustards": "Mustard",
    "en:pickles": "Pickles",
    "en:instant-noodles": "Instant noodles",
    "en:hummus": "Hummus",
    "en:flavoured-milks": "Flavoured milk",
    "en:chocolate-spreads": "Chocolate spread",
    "en:almond-butters": "Almond butter",
    "en:salted-butters": "Salted butter",
    "en:canned-soups": "Canned soup",
    "en:mueslis": "Muesli",
}

# Physical plausibility caps (per 100 g). Values above these are
# transcription errors in the crowdsourced data, not food.
CAPS = {
    "energy-kcal_100g": 900,
    "sugars_100g": 100,
    "sodium_100g": 6,       # soy sauce, the saltiest real food, is ~5.7;
                             # 6.52 for peanut butter is a transcription error
    "saturated-fat_100g": 100,
    "fat_100g": 100,
    "proteins_100g": 100,
    "carbohydrates_100g": 100,
    "fiber_100g": 60,       # wheat bran tops out near 45
}


def main():
    df = pd.read_csv(SRC, sep="\t", low_memory=False)
    n_raw = len(df)
    dropped = {}

    # --- cleaning: impossible values become missing, never guessed ---
    for col, cap in CAPS.items():
        bad = (df[col] < 0) | (df[col] > cap)
        dropped[col] = int(bad.sum())
        df.loc[bad, col] = np.nan

    # --- narrow shelf category: last tag in the list ---
    tags = df["categories_tags"].fillna("").str.split(",")
    df["narrow"] = tags.str[-1].str.strip()
    df.loc[df["narrow"].isin(["", "en:undefined"]), "narrow"] = np.nan

    # --- curated single-food category ---
    tag_sets = tags.apply(lambda t: {x.strip() for x in t if x.strip()})
    counts = {tag: 0 for tag in CURATED}
    for s in tag_sets:
        for tag in CURATED:
            if tag in s:
                counts[tag] += 1
    # rarer tag = more specific; sort curated tags by ascending shelf count
    ordered = sorted(CURATED, key=lambda t: counts[t])
    curated = []
    for s in tag_sets:
        hit = next((t for t in ordered if t in s), None)
        curated.append(CURATED[hit] if hit else np.nan)
    df["curated"] = curated

    # --- brand: first listed brand, normalised for grouping ---
    # (OFF brand strings vary in case: "HEINZ" vs "Heinz" are one brand)
    df["brand"] = df["brands"].fillna("").str.split(",").str[0].str.strip()
    df.loc[df["brand"] == "", "brand"] = np.nan
    df["brand_norm"] = df["brand"].str.lower().str.strip()
    df["brand_display"] = df["brand_norm"].str.title()

    # --- Nutri-Score as a number (A=5 ... E=1) ---
    score_map = {"a": 5, "b": 4, "c": 3, "d": 2, "e": 1}
    df["nutriscore_num"] = (
        df["nutriscore_grade"].fillna("").str.lower().map(score_map)
    )

    # Drop the heavy raw tag columns before saving: the full source TSV
    # lives in the health-halo build, and nothing downstream needs them.
    df = df.drop(columns=["categories_tags", "labels_tags"])
    df.to_csv(OUT, index=False)
    summary = {
        "n_raw": n_raw,
        "n_kept": len(df),
        "impossible_values_dropped": dropped,
        "n_with_narrow": int(df["narrow"].notna().sum()),
        "n_narrow_categories": int(df["narrow"].nunique()),
        "n_with_curated": int(df["curated"].notna().sum()),
        "curated_counts": {
            name: int((df["curated"] == name).sum())
            for name in CURATED.values()
        },
        "n_with_brand": int(df["brand"].notna().sum()),
        "n_brands": int(df["brand"].nunique()),
    }
    with open(SUMMARY, "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
