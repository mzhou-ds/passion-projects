"""Analysis leg 1: DJ Mag Top 100 DJs poll, 1997-2026 (top 5 by year).

Questions:
1. How many DJs have held the #1 crown, and how long do reigns last?
2. How fast does the top 5 turn over? (churn, new entrants, tenure)
3. Which countries own the top 5, and has that changed by era?
4. Is the DJ poll stickier than the club and festival polls?
Outputs: data/djmag_results.json, data/djmag_long.csv
"""
import json, os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")
RAW = os.path.join(DATA, "raw")

# Nationality of each top-5 artist, as given on the artist's Wikipedia page.
# (Single nationality listed; duos/groups by the members' shared home country.)
NATIONALITY = {
    "Carl Cox": "United Kingdom", "Paul Oakenfold": "United Kingdom",
    "Sasha": "United Kingdom", "Judge Jules": "United Kingdom",
    "Tony De Vit": "United Kingdom", "Pete Tong": "United Kingdom",
    "John Digweed": "United Kingdom", "Danny Tenaglia": "United States",
    "Paul van Dyk": "Germany", "Tiësto": "Netherlands",
    "Armin van Buuren": "Netherlands", "Ferry Corsten": "Netherlands",
    "Christopher Lawrence": "United States", "DJ Dan": "United States",
    "Above & Beyond": "United Kingdom", "David Guetta": "France",
    "deadmau5": "Canada", "Avicii": "Sweden", "Hardwell": "Netherlands",
    "Dimitri Vegas & Like Mike": "Belgium", "Martin Garrix": "Netherlands",
    "Marshmello": "United States", "Alok": "Brazil",
    "Timmy Trumpet": "Australia", "Anyma": "Italy",
}

df = pd.read_csv(os.path.join(RAW, "djmag_top5_1997_2025.csv"))
long = df.melt(id_vars="year", value_vars=["rank1", "rank2", "rank3", "rank4", "rank5"],
               var_name="rank_col", value_name="artist")
long["rank"] = long["rank_col"].str[-1].astype(int)
long = long.sort_values(["year", "rank"]).reset_index(drop=True)
long["country"] = long["artist"].map(NATIONALITY)
assert long["country"].isna().sum() == 0, long[long["country"].isna()]
long.to_csv(os.path.join(DATA, "djmag_long.csv"), index=False)

res = {}
years = sorted(df["year"].unique())
res["years"] = [int(years[0]), int(years[-1])]  # 1997-2026 (2026 poll published Oct 2026)
res["n_years"] = len(years)
res["n_slots"] = len(long)

# --- 1. The crown ---
ones = long[long["rank"] == 1]
res["n_distinct_no1"] = int(ones["artist"].nunique())
res["no1_counts"] = ones["artist"].value_counts().to_dict()
# consecutive reigns at #1
reigns = []
for artist, g in ones.groupby("artist"):
    ys = sorted(g["year"])
    start = prev = ys[0]
    for y in ys[1:] + [None]:
        if y is None or y != prev + 1:
            reigns.append({"artist": artist, "start": int(start), "end": int(prev),
                           "length": int(prev - start + 1)})
            start = y
        prev = y if y is not None else prev
reigns = sorted(reigns, key=lambda r: -r["length"])
res["no1_reigns"] = reigns
res["longest_no1_reign"] = reigns[0]

# --- 2. Turnover ---
# churn(t) = share of year-t top-5 slots held by artists absent from year t-1 top 5
churn = []
for i, y in enumerate(years[1:], start=1):
    prev_set = set(long[long["year"] == years[i - 1]]["artist"])
    cur = long[long["year"] == y]["artist"]
    churn.append({"year": int(y), "new": int(sum(a not in prev_set for a in cur)),
                  "churn": float(np.mean([a not in prev_set for a in cur]))})
churn_df = pd.DataFrame(churn)
res["churn_by_year"] = churn_df.to_dict("records")
res["mean_churn"] = float(churn_df["churn"].mean())
res["mean_churn_1998_2009"] = float(churn_df[churn_df.year <= 2009]["churn"].mean())
res["mean_churn_2010_2026"] = float(churn_df[churn_df.year >= 2010]["churn"].mean())
res["years_with_zero_churn"] = [int(y) for y in churn_df[churn_df.churn == 0]["year"]]
res["years_with_churn_ge_3"] = [int(y) for y in churn_df[churn_df["new"] >= 3]["year"]]

# tenure: total years in top 5 per artist; spells = consecutive runs
tenure = long.groupby("artist")["year"].agg(["count", "min", "max"]).rename(
    columns={"count": "years_in_top5", "min": "first", "max": "last"}).sort_values(
    "years_in_top5", ascending=False)
res["years_in_top5"] = {a: int(r.years_in_top5) for a, r in tenure.iterrows()}
res["median_years_in_top5"] = float(tenure["years_in_top5"].median())
spells = []
for artist, g in long.groupby("artist"):
    ys = sorted(g["year"])
    start = prev = ys[0]
    for y in ys[1:] + [None]:
        if y is None or y != prev + 1:
            spells.append({"artist": artist, "start": int(start), "end": int(prev),
                           "length": int(prev - start + 1)})
            start = y
        prev = y if y is not None else prev
spells_df = pd.DataFrame(spells)
res["n_spells"] = len(spells_df)
res["median_spell"] = float(spells_df["length"].median())
res["mean_spell"] = float(spells_df["length"].mean())
res["longest_spells"] = spells_df.sort_values("length", ascending=False).head(8).to_dict("records")
res["one_year_spells"] = int((spells_df["length"] == 1).sum())
res["spells_ge_10y"] = int((spells_df["length"] >= 10).sum())
res["distinct_artists_top5"] = int(long["artist"].nunique())
# slot concentration: top-3 artists' share of all 150 slots
vc = long["artist"].value_counts()
res["top3_artists_slot_share"] = float(vc.head(3).sum() / len(long))
res["top5_artists_slot_share"] = float(vc.head(5).sum() / len(long))
res["artist_slot_counts"] = vc.to_dict()

# --- 3. Nationality ---
nat = long.groupby("country").size().sort_values(ascending=False)
res["slots_by_country"] = {c: int(v) for c, v in nat.items()}
for era, mask in [("1997_2009", long["year"] <= 2009), ("2010_2026", long["year"] >= 2010)]:
    sub = long[mask].groupby("country").size()
    res[f"slots_by_country_{era}"] = {c: int(v) for c, v in sub.sort_values(ascending=False).items()}
    res[f"n_countries_{era}"] = int(long[mask]["country"].nunique())
dutch = long[long["country"] == "Netherlands"].groupby("year").size()
res["dutch_slots_by_year"] = {int(y): int(v) for y, v in dutch.items()}
res["dutch_share_all"] = float((long["country"] == "Netherlands").mean())
res["dutch_share_1997_2009"] = float((long[long.year <= 2009]["country"] == "Netherlands").mean())
res["dutch_share_2010_2026"] = float((long[long.year >= 2010]["country"] == "Netherlands").mean())
# years with no Dutch artist in top 5? years with no UK artist?
for c in ["Netherlands", "United Kingdom"]:
    res[f"years_without_{c.replace(' ', '_')}"] = [int(y) for y in years
        if c not in set(long[long.year == y]["country"])]
# 2026 top 5 composition
res["top5_2026"] = df[df.year == 2026].iloc[0, 1:].tolist()
res["top5_1997"] = df[df.year == 1997].iloc[0, 1:].tolist()

# --- 4. Poll stickiness comparison: clubs + festivals ---
def poll_stats(path, label):
    d = pd.read_csv(path)
    l = d.melt(id_vars="year", value_vars=["rank1", "rank2", "rank3", "rank4", "rank5"],
               var_name="rank_col", value_name="name")
    l["rank"] = l["rank_col"].str[-1].astype(int)
    ys = sorted(d["year"].unique())
    ch = []
    for i, y in enumerate(ys[1:], start=1):
        prev = set(l[l["year"] == ys[i - 1]]["name"])
        cur = l[l["year"] == y]["name"]
        ch.append(float(np.mean([a not in prev for a in cur])))
    return {"label": label, "years": [int(ys[0]), int(ys[-1])], "n_years": len(ys),
            "distinct_no1": int(l[l["rank"] == 1]["name"].nunique()),
            "no1_counts": l[l["rank"] == 1]["name"].value_counts().to_dict(),
            "distinct_top5": int(l["name"].nunique()),
            "mean_churn": float(np.mean(ch)) if ch else None,
            "churn_by_year": [round(c, 2) for c in ch]}
res["clubs"] = poll_stats(os.path.join(RAW, "djmag_clubs_top5.csv"), "clubs")
res["festivals"] = poll_stats(os.path.join(RAW, "djmag_festivals_top5.csv"), "festivals")

json.dump(res, open(os.path.join(DATA, "djmag_results.json"), "w"), indent=2)
print(json.dumps({k: v for k, v in res.items()
                  if k not in ("churn_by_year", "artist_slot_counts", "dutch_slots_by_year")}, indent=2))
print("churn by year:", {c["year"]: c["new"] for c in res["churn_by_year"]})
