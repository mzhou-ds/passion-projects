"""03_spread.py — the spread leaderboard: for each curated single food,
how far apart do brands sit? p10 / median / p90 and p90:p10 ratios for
sugar, sodium, saturated fat and fibre, plus named best/worst products
and brand medians (brands with >=5 products in the food).
"""
import json
import numpy as np
import pandas as pd

NUTS = ["sugars_100g", "sodium_100g", "saturated-fat_100g", "fiber_100g"]


def quantiles(s):
    q = s.quantile([0.1, 0.25, 0.5, 0.75, 0.9])
    return {"p10": q[0.1], "p25": q[0.25], "median": q[0.5],
            "p75": q[0.75], "p90": q[0.9], "n": int(len(s))}


def named(d, col, which):
    d = d.dropna(subset=[col]).sort_values(col)
    row = d.iloc[0] if which == "min" else d.iloc[-1]
    return {"product": str(row["product_name"])[:80],
            "brand": (str(row["brand_display"]) if pd.notna(row.get("brand_display")) else None),
            "value": round(float(row[col]), 2)}


def main():
    df = pd.read_csv("data/clean_products.csv", low_memory=False)
    cur = df[df["curated"].notna()].copy()
    rows = []
    for food, d in cur.groupby("curated"):
        entry = {"food": food, "n": int(len(d)), "nutrients": {}}
        for col in NUTS:
            s = d[col].dropna()
            if len(s) < 20:
                continue
            q = quantiles(s)
            # p90:p10 ratio is meaningless when p10 is 0 (many foods have
            # genuinely zero-sugar variants); report both the ratio and the
            # absolute p90-p10 gap, and use p90/p25 as the robust ratio.
            entry["nutrients"][col] = {
                **{k: (round(float(v), 3) if k != "n" else v)
                   for k, v in q.items()},
                "gap_p90_p10": round(float(q["p90"] - q["p10"]), 3),
                "ratio_p90_p10": (round(float(q["p90"] / q["p10"]), 2)
                                  if q["p10"] > 0 else None),
                "ratio_p90_p25": (round(float(q["p90"] / q["p25"]), 2)
                                  if q["p25"] > 0 else None),
                "lowest": named(d, col, "min"),
                "highest": named(d, col, "max"),
            }
        # brand medians within this food (brands with >=5 products)
        brand_meds = {}
        for col in ["sugars_100g", "sodium_100g"]:
            bm = (d.dropna(subset=[col]).groupby("brand_norm")[col]
                  .agg(["median", "count"]))
            bm = bm[bm["count"] >= 5].sort_values("median")
            if len(bm) >= 2:
                brand_meds[col] = {
                    "lowest_brand": {"brand": str(bm.index[0]).title(),
                                     "median": round(float(bm.iloc[0]["median"]), 2),
                                     "n": int(bm.iloc[0]["count"])},
                    "highest_brand": {"brand": str(bm.index[-1]).title(),
                                      "median": round(float(bm.iloc[-1]["median"]), 2),
                                      "n": int(bm.iloc[-1]["count"])},
                    "n_brands": int(len(bm)),
                }
        entry["brand_medians"] = brand_meds
        rows.append(entry)

    rows.sort(key=lambda r: r["nutrients"].get("sugars_100g", {})
              .get("gap_p90_p10", 0), reverse=True)
    with open("data/spread.json", "w") as f:
        json.dump(rows, f, indent=2)
    table = pd.DataFrame([
        {"food": r["food"], "n": r["n"],
         "sugar_p10": r["nutrients"]["sugars_100g"]["p10"],
         "sugar_med": r["nutrients"]["sugars_100g"]["median"],
         "sugar_p90": r["nutrients"]["sugars_100g"]["p90"],
         "sugar_gap": r["nutrients"]["sugars_100g"]["gap_p90_p10"],
         "sugar_ratio_p90_p25": r["nutrients"]["sugars_100g"]["ratio_p90_p25"],
         "sodium_p10": r["nutrients"]["sodium_100g"]["p10"],
         "sodium_med": r["nutrients"]["sodium_100g"]["median"],
         "sodium_p90": r["nutrients"]["sodium_100g"]["p90"],
         "sodium_gap": r["nutrients"]["sodium_100g"]["gap_p90_p10"],
         "sodium_ratio_p90_p25": r["nutrients"]["sodium_100g"]["ratio_p90_p25"]}
        for r in rows])
    table.to_csv("data/spread_table.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
