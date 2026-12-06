"""04_day.py — the same day, two brands. One ordinary day of food,
same foods, same portions; only the brand changes (p10 vs p90 within
each food). Plus the category-switch benchmark: how much sugar does
switching food categories save, versus switching brands inside one food?
"""
import json
import pandas as pd
import numpy as np

# food, realistic portion in grams
DAY = [
    ("White bread", 60, "breakfast, 2 slices"),
    ("Peanut butter", 32, "breakfast, 2 tbsp"),
    ("Orange juice", 240, "breakfast, 1 glass"),
    ("Plain yogurt", 170, "breakfast, 1 pot"),
    ("Canned soup", 240, "lunch, 1 bowl"),
    ("Salad dressing", 30, "lunch, 2 tbsp"),
    ("White bread", 30, "lunch, 1 slice"),
    ("Pasta sauce", 125, "dinner, 1/2 cup"),
    ("Potato crisps", 30, "snack, small bag"),
    ("Ketchup", 15, "dinner, 1 tbsp"),
]


def q(s, p):
    return float(s.quantile(p))


def main():
    df = pd.read_csv("data/clean_products.csv", low_memory=False)
    cur = df[df["curated"].notna()].copy()
    spread = {r["food"]: r for r in json.load(open("data/spread.json"))}

    rows = []
    for food, grams, note in DAY:
        d = cur[cur["curated"] == food]
        r = {}
        for nut in ["sugars_100g", "sodium_100g"]:
            s = d[nut].dropna()
            r[nut] = {"p10": q(s, 0.1) * grams / 100,
                      "median": q(s, 0.5) * grams / 100,
                      "p90": q(s, 0.9) * grams / 100}
        rows.append({"food": food, "grams": grams, "note": note,
                     "sugar_p10_g": round(r["sugars_100g"]["p10"], 2),
                     "sugar_med_g": round(r["sugars_100g"]["median"], 2),
                     "sugar_p90_g": round(r["sugars_100g"]["p90"], 2),
                     "sodium_p10_mg": round(r["sodium_100g"]["p10"] * 1000, 0),
                     "sodium_med_mg": round(r["sodium_100g"]["median"] * 1000, 0),
                     "sodium_p90_mg": round(r["sodium_100g"]["p90"] * 1000, 0)})
    totals = {
        "sugar_p10_g": round(sum(r["sugar_p10_g"] for r in rows), 1),
        "sugar_med_g": round(sum(r["sugar_med_g"] for r in rows), 1),
        "sugar_p90_g": round(sum(r["sugar_p90_g"] for r in rows), 1),
        "sodium_p10_mg": int(sum(r["sodium_p10_mg"] for r in rows)),
        "sodium_med_mg": int(sum(r["sodium_med_mg"] for r in rows)),
        "sodium_p90_mg": int(sum(r["sodium_p90_mg"] for r in rows)),
    }
    print(f"DAY sugar: p10 {totals['sugar_p10_g']}g / median "
          f"{totals['sugar_med_g']}g / p90 {totals['sugar_p90_g']}g")
    print(f"DAY sodium: p10 {totals['sodium_p10_mg']}mg / median "
          f"{totals['sodium_med_mg']}mg / p90 {totals['sodium_p90_mg']}mg "
          f"(limit 2,300mg)")

    # ---- category-switch benchmark ----
    # Median biscuit vs median white bread, same 60 g; median sweetened
    # beverage vs median orange juice, same 240 g.
    bench = {}
    for cat, label in [("en:biscuits", "Biscuits"),
                       ("en:sweetened-beverages", "Sweetened beverages")]:
        d = df[df["narrow"] == cat]["sugars_100g"].dropna()
        bench[label] = {"n": int(len(d)), "median_sugar_100g": round(float(d.median()), 2)}
    wb = cur[cur["curated"] == "White bread"]["sugars_100g"].dropna()
    oj = cur[cur["curated"] == "Orange juice"]["sugars_100g"].dropna()
    bench["White bread (median)"] = {"median_sugar_100g": round(float(wb.median()), 2)}
    bench["Orange juice (median)"] = {"median_sugar_100g": round(float(oj.median()), 2)}
    bench["White bread p90->p10 saving per 60g"] = round(
        (wb.quantile(0.9) - wb.quantile(0.1)) * 0.6, 2)
    bench["Biscuit->white-bread saving per 60g"] = round(
        (bench["Biscuits"]["median_sugar_100g"]
         - bench["White bread (median)"]["median_sugar_100g"]) * 0.6, 2)
    print(json.dumps(bench, indent=2))

    # ---- per-food swap value (p90 -> p10) at a realistic portion ----
    portions = {"Peanut butter": 32, "White bread": 60, "Ketchup": 15,
                "Salad dressing": 30, "Pasta sauce": 125, "Muesli": 40,
                "Greek yogurt": 170, "Plain yogurt": 170, "Hot sauce": 5,
                "Mustard": 10, "Mayonnaise": 15, "Potato crisps": 30,
                "Canned soup": 240, "Pickles": 30, "Hummus": 60,
                "Instant noodles": 85, "Chocolate spread": 15,
                "Bagels": 90, "Flavoured milk": 240, "Almond butter": 32}
    swaps = []
    for food, grams in portions.items():
        d = cur[cur["curated"] == food]
        for nut, unit in [("sugars_100g", "g sugar"), ("sodium_100g", "mg sodium")]:
            s = d[nut].dropna()
            if len(s) < 20:
                continue
            delta = (s.quantile(0.9) - s.quantile(0.1)) * grams / 100
            if nut == "sodium_100g":
                delta *= 1000
            swaps.append({"food": food, "grams": grams, "nutrient": unit,
                          "p90_minus_p10": round(float(delta), 1)})
    swaps.sort(key=lambda r: r["p90_minus_p10"], reverse=True)

    with open("data/day_scenario.json", "w") as f:
        json.dump({"day": rows, "totals": totals, "benchmark": bench,
                   "swaps": swaps}, f, indent=2)
    pd.DataFrame(swaps).to_csv("data/swap_table.csv", index=False)
    print(pd.DataFrame(swaps).head(12).to_string(index=False))


if __name__ == "__main__":
    main()
