"""Analysis leg 2a: the full DJ Mag Top 100, 2026.

Questions:
1. How much of the whole top 100 turns over in a year? (vs the top 5's 16.6%)
2. Is the Dutch dominance a top-5 phenomenon or a whole-poll one?
3. How big were the moves inside the top 100? Who climbed, who fell?
Outputs: data/top100_2026_results.json
"""
import json, os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

df = pd.read_csv(os.path.join(DATA, "raw", "djmag_top100_2026.csv"))
# normalise the ellipsis in "Fred again…"
df["artist"] = df["artist"].str.replace("…", "..")
df["change_raw"] = df["change_raw"].astype(str)

def movement(row):
    c = row["change_raw"].strip()
    if c == "no change":
        return 0
    if c in ("new entry", "re-entry"):
        return None
    try:
        return int(c)
    except ValueError:
        return None

df["move"] = df.apply(movement, axis=1)
df["status"] = df["change_raw"].apply(
    lambda c: "new entry" if "new" in c else ("re-entry" if "re-entry" in c else "returning"))
df["rank_2025"] = pd.to_numeric(df["rank_2025_raw"], errors="coerce")

res = {}
res["n"] = len(df)
res["n_new_entries"] = int((df["status"] == "new entry").sum())
res["n_reentries"] = int((df["status"] == "re-entry").sum())
res["retention_rate"] = float((df["status"] == "returning").mean())
res["new_entries"] = df[df["status"] == "new entry"]["artist"].tolist()
res["reentries"] = df[df["status"] == "re-entry"]["artist"].tolist()
movers = df.dropna(subset=["move"])
res["mean_abs_move_returning"] = float(movers["move"].abs().mean())
res["median_abs_move_returning"] = float(movers["move"].abs().median())
res["biggest_climbers"] = df.nlargest(5, "move")[["rank_2026", "artist", "rank_2025", "move"]].to_dict("records")
res["biggest_fallers"] = df.nsmallest(5, "move")[["rank_2026", "artist", "rank_2025", "move"]].to_dict("records")
# top 10 stability: which 2025 top-10 names are still top 10 in 2026
top10_2025 = set(df[df["rank_2025"] <= 10]["artist"])
top10_2026 = set(df[df["rank_2026"] <= 10]["artist"])
res["top10_names_retained"] = int(len(top10_2025 & top10_2026))
res["top10_2026_new_names"] = sorted(top10_2026 - top10_2025)
res["top10_2026_dropped_names"] = sorted(top10_2025 - top10_2026)

# Dutch share of the full 100: curated list of Dutch acts in the 2026 poll.
# (Each is a Dutch national / Dutch-based act per their Wikipedia page.)
DUTCH_2026 = ["Martin Garrix", "Armin Van Buuren", "Don Diablo", "Afrojack", "W&W",
              "Tiësto", "Nicky Romero", "Hardwell", "Oliver Heldens", "R3hab",
              "Maddix", "Bassjackers", "Quintino", "Lucas & Steve", "Ferry Corsten",
              "Nils van Zandt", "DubVision"]
df["dutch"] = df["artist"].isin(DUTCH_2026)
res["dutch_in_top100"] = int(df["dutch"].sum())
res["dutch_share_top100"] = float(df["dutch"].mean())
res["dutch_in_top10"] = int(df[df["rank_2026"] <= 10]["dutch"].sum())
res["dutch_in_top20"] = int(df[df["rank_2026"] <= 20]["dutch"].sum())
res["dutch_in_top50"] = int(df[df["rank_2026"] <= 50]["dutch"].sum())
res["dutch_names"] = DUTCH_2026
# sanity: every flagged name is actually in the list
assert set(DUTCH_2026) <= set(df["artist"]), set(DUTCH_2026) - set(df["artist"])
# movement of the Dutch cohort vs the rest
res["dutch_mean_move"] = float(df[df["dutch"]]["move"].mean())
res["nondutch_mean_move"] = float(df[~df["dutch"]]["move"].mean())

df.to_csv(os.path.join(DATA, "top100_2026_clean.csv"), index=False)
json.dump(res, open(os.path.join(DATA, "top100_2026_results.json"), "w"), indent=2)
print(json.dumps(res, indent=2))
