#!/usr/bin/env python3
"""Merge cached ranking pages into one anonymised athlete-race dataset.

One row per finisher per race: sex, age group, nation, total, run total and
the eight station splits (seconds). Roxzone (transition time) is derived as
total - runs - stations; it therefore also absorbs any time penalty/bonus,
which the analysis flags via implausible values.

Athletes are linked across races by a salted hash of name+nation+sex; names
never leave the local cache.
"""
import glob
import hashlib
import json
import os
import re

import pandas as pd

HERE = os.path.dirname(__file__)
CACHE = os.path.join(HERE, "..", "data", "cache")
OUT = os.path.join(HERE, "..", "data", "hyrox_na_season8_open.csv.gz")

RACE_DATES = {  # first day of each edition, season 8 (2025/26)
    "boston": "2025-09-27",
    "toronto": "2025-10-03",
    "atlanta": "2025-10-31",
    "chicago": "2025-11-14",
    "phoenix": "2026-01-29",
    "washington_dc": "2026-03-07",
    "houston": "2026-03-26",
    "miami": "2026-04-03",
    "ottawa": "2026-05-15",
}
STATIONS = ["ski", "sled_push", "sled_pull", "burpee", "row",
            "farmers", "lunges", "wall_balls"]


def to_sec(t):
    if not t:
        return None
    parts = [float(p) for p in t.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return None


def main():
    entries = {}
    for path in sorted(glob.glob(os.path.join(CACHE, "*.json"))):
        m = re.match(r"(.+?)_(H_[A-Za-z0-9]+)_([MW])_([a-z_]+)_p(\d+)\.json$",
                     os.path.basename(path))
        if not m:
            continue
        race, _event, sex, ranking, _page = m.groups()
        with open(path) as f:
            data = json.load(f)
        for row in data["rows"]:
            key = (race, sex, row["idp"])
            e = entries.setdefault(key, {
                "race": race, "sex": sex, "idp": row["idp"],
                "name": row["name"], "nation": row["nation"],
                "age_group": row["age_group"],
            })
            if row["age_group"]:
                e["age_group"] = row["age_group"]
            if row["nation"]:
                e["nation"] = row["nation"]
            if row["times"]:
                e[ranking] = to_sec(row["times"][0])
            if ranking != "total" and len(row["times"]) > 1:
                e.setdefault("total", to_sec(row["times"][1]))

    df = pd.DataFrame(entries.values())
    df["athlete"] = [
        hashlib.sha256(
            f"hyrox-s8|{n.strip().lower()}|{nat}|{sex}".encode()
        ).hexdigest()[:12]
        for n, nat, sex in zip(df["name"], df["nation"], df["sex"])
    ]
    df["date"] = df["race"].map(RACE_DATES)
    df["stations_total"] = df[STATIONS].sum(axis=1, min_count=8)
    df["roxzone"] = df["total"] - df["run_total"] - df["stations_total"]

    cols = (["athlete", "race", "date", "sex", "age_group", "nation",
             "total", "run_total"] + STATIONS + ["stations_total", "roxzone"])
    out = df[cols].sort_values(["date", "sex", "total"])
    out.to_csv(OUT, index=False)
    print(f"rows {len(out)} -> {OUT}")
    print(out.groupby(["race", "sex"]).size().unstack())
    print("missing splits:\n", out[STATIONS + ["run_total", "total"]].isna().sum())
    print("roxzone describe:\n", out["roxzone"].describe(
        percentiles=[.01, .05, .5, .95, .99]))
    # repeat linkage sanity: same hash, wildly different age groups?
    ages = out.groupby("athlete")["age_group"].nunique()
    reps = out.groupby("athlete").size()
    print(f"unique athletes {out['athlete'].nunique()}, "
          f"with 2+ races {(reps >= 2).sum()}, max races {reps.max()}, "
          f"hashes with 3+ age groups {(ages >= 3).sum()}")


if __name__ == "__main__":
    main()
