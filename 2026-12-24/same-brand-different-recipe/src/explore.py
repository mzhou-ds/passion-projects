"""Exploratory pass: coverage by country, category tag frequencies,
multi-country tagging, nutrient completeness."""
import pandas as pd
from collections import Counter

df = pd.read_csv("data/off_six_countries.csv.gz", low_memory=False, usecols=lambda c: c != "ingredients_text")
print("rows", len(df))
TARGETS = {"en:united-states": "US", "en:canada": "CA", "en:united-kingdom": "UK",
           "en:france": "FR", "en:germany": "DE", "en:australia": "AU"}

def targets_of(s):
    if not isinstance(s, str):
        return []
    return [TARGETS[t] for t in s.split(",") if t in TARGETS]

df["tg"] = df["countries_tags"].map(targets_of)
df["n_tg"] = df["tg"].map(len)
print(df["n_tg"].value_counts().sort_index())
single = df[df["n_tg"] == 1].copy()
single["country"] = single["tg"].map(lambda x: x[0])
print(single["country"].value_counts())
print("\nbrand present share by country")
print(single.groupby("country")["brands_tags"].apply(lambda s: s.notna().mean()).round(3))
for c in ["sugars_100g", "salt_100g", "saturated-fat_100g", "fiber_100g",
          "proteins_100g", "energy-kcal_100g", "additives_n"]:
    print(c, single.groupby("country")[c].apply(lambda s: s.notna().mean()).round(3).to_dict())

cnt = Counter()
for s in single["categories_tags"].dropna():
    for t in set(s.split(",")):
        if t.startswith("en:"):
            cnt[t] += 1
print("\ntop category tags")
for t, n in cnt.most_common(80):
    print(n, t)
