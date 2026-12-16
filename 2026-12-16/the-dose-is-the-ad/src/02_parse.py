"""Parse cached DSLD labels into one row per sampled label.

Canonical dose units: melatonin mg, vitamin D mcg, B12 mcg, magnesium mg,
zinc mg, ashwagandha mg, creatine g, L-theanine mg, berberine mg, NMN mg,
lion's mane mg, tongkat ali mg. Dose is per serving as printed; daily dose
multiplies by the label's maximum daily servings.
"""
import json
import os
import re

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")

# ingredient -> (row matcher on (group, name), canonical unit, hero regex)
MATCH = {
    "melatonin": (lambda g, n: g == "melatonin", "mg", r"melatonin"),
    "vitamin_d": (lambda g, n: g == "vitamin d", "mcg", r"vitamin d|d3|cholecalciferol"),
    "vitamin_b12": (lambda g, n: g == "vitamin b12", "mcg", r"b-?12|cobalamin"),
    "magnesium": (lambda g, n: g == "magnesium", "mg", r"magnesium"),
    "zinc": (lambda g, n: g == "zinc", "mg", r"zinc"),
    "ashwagandha": (lambda g, n: g == "ashwagandha" or n in ("ksm-66", "sensoril")
                    or "withania" in n, "mg", r"ashwagandha|ksm|sensoril|withania"),
    "creatine": (lambda g, n: g == "creatine", "g", r"creatine"),
    "l_theanine": (lambda g, n: g == "theanine", "mg", r"theanine"),
    "berberine": (lambda g, n: g.startswith("berberine"), "mg", r"berberine"),
    "nmn": (lambda g, n: g == "nicotinamide mononucleotide"
            or "nicotinamide mononucleotide" in n or n in ("nmn", "100% pure nmn"),
            "mg", r"nmn|nicotinamide mononucleotide"),
    "lions_mane": (lambda g, n: g == "hericium mushroom", "mg", r"lion"),
    "tongkat_ali": (lambda g, n: g == "eurycoma longifolia", "mg",
                    r"tongkat|eurycoma"),
}

# multiplier to canonical unit, keyed by (canonical, label unit)
CONVERT = {
    ("mg", "mg"): 1, ("mg", "mcg"): 0.001, ("mg", "gram(s)"): 1000,
    ("mg", "g"): 1000,
    ("mcg", "mcg"): 1, ("mcg", "mg"): 1000, ("mcg", "iu"): None,  # D only
    ("g", "gram(s)"): 1, ("g", "g"): 1, ("g", "mg"): 0.001,
}


def walk(rows):
    for r in rows or []:
        yield r
        yield from walk(r.get("nestedRows"))


def entry_year(label):
    years = [e["date"][:4] for e in label.get("events", [])
             if e.get("type") == "Date entered into DSLD" and e.get("date")]
    return int(years[0]) if years else None


def main():
    out = []
    with open(os.path.join(ROOT, "data", "raw", "labels.jsonl")) as f:
        records = [json.loads(line) for line in f]
    for rec in records:
        ing, label = rec["ingredient"], rec["label"]
        if not label:
            continue
        matcher, canonical, hero_re = MATCH[ing]
        rows = list(walk(label.get("ingredientRows")))
        # For nutrients, some labels list both the compound weight and the
        # elemental amount (e.g. magnesium glycinate 2,000 mg + magnesium
        # 300 mg). Summing double-counts; prefer exact-name elemental rows.
        exact = {"magnesium": "magnesium", "zinc": "zinc",
                 "vitamin_b12": "vitamin b12"}.get(ing)
        if exact and any((r.get("name") or "").strip().lower() == exact
                         for r in rows):
            rows = [r for r in rows
                    if (r.get("name") or "").strip().lower() == exact
                    or not matcher((r.get("ingredientGroup") or "").strip().lower(),
                                   (r.get("name") or "").strip().lower())]
        doses, undisclosed, matched = [], 0, 0
        for row in rows:
            g = (row.get("ingredientGroup") or "").strip().lower()
            n = (row.get("name") or "").strip().lower()
            if not matcher(g, n):
                continue
            matched += 1
            for q in row.get("quantity", []):
                if q.get("servingSizeOrder", 1) != 1:
                    continue
                qty, unit = q.get("quantity"), (q.get("unit") or "").lower()
                if not qty or unit in ("np", "not present"):
                    undisclosed += 1
                    continue
                if ing == "vitamin_d" and unit == "iu":
                    doses.append(qty / 40.0)  # IU -> mcg
                    continue
                mult = CONVERT.get((canonical, unit))
                if mult:
                    doses.append(qty * mult)
        serving = (label.get("servingSizes") or [{}])[0]
        max_daily = serving.get("maxDailyServings") or 1
        min_daily = serving.get("minDailyServings") or 1
        dose = sum(doses) if doses else None
        name = label.get("fullName", "")
        out.append({
            "ingredient": ing,
            "dsld_id": rec["dsld_id"],
            "product": name,
            "brand": label.get("brandName", ""),
            "form": (label.get("physicalState") or {}).get(
                "langualCodeDescription", ""),
            "product_type": (label.get("productType") or {}).get(
                "langualCodeDescription", ""),
            "entry_year": entry_year(label),
            "off_market": int(bool(label.get("offMarket"))),
            "hero": bool(re.search(hero_re, name.lower())),
            "matched_rows": matched,
            "dose_per_serving": dose,
            "dose_unit": canonical,
            "dose_daily_max": dose * max_daily if dose else None,
            "dose_daily_min": dose * min_daily if dose else None,
            "max_daily_servings": max_daily,
            "serving_qty": serving.get("maxQuantity"),
            "undisclosed_rows": undisclosed,
            "n_ingredient_rows": len(rows),
            "has_proprietary_blend": any(
                "proprietary blend" in (r.get("name") or "").lower()
                for r in rows),
        })
    df = pd.DataFrame(out)
    df.to_csv(os.path.join(ROOT, "data", "labels.csv"), index=False)
    print(df.groupby("ingredient").agg(
        n=("dsld_id", "count"), hero=("hero", "sum"),
        with_dose=("dose_per_serving", "count"),
        median_dose=("dose_per_serving", "median"),
        off_market=("off_market", "sum")).round(2).to_string())


if __name__ == "__main__":
    main()
