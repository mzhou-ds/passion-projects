"""Analysis leg 2b: Beatport charts, snapshot 2026-12-02 (via live browser read).

Charts: main Top 100, Techno (Peak Time/Driving) Top 100, House Top 100.
Questions:
1. How concentrated is each chart - artists, labels? (HHI, top shares)
2. Who are the gatekeepers inside each genre chart? (Drumcode in techno, LTF in house)
3. How much do the poll (DJ Mag) and the chart (Beatport) overlap? The two games.
4. How fast does the Beatport Top 100 turn over? (vs the 2026-11-21 snapshot)
Outputs: data/beatport_*.csv, data/beatport_results.json
"""
import json, os, re, unicodedata
from datetime import date
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")
RAW = os.path.join(DATA, "raw")
SNAP = date(2026, 12, 2)

def parse_chart(fname, chart):
    rows = []
    for line in open(os.path.join(RAW, fname)):
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(" | ")]
        assert len(parts) == 9, (fname, line)
        rank, artists, title, label, genre, bpm, key, length, rel = parts
        m, s = length.split(":")
        rows.append({"chart": chart, "rank": int(rank), "artists": artists, "title": title,
                     "label": label, "genre": genre, "bpm": int(bpm), "key": key,
                     "length_sec": int(m) * 60 + int(s),
                     "release_date": pd.to_datetime(rel).date()})
    return pd.DataFrame(rows)

main = parse_chart("beatport_top100_2026-12-02.txt", "main")
tech = parse_chart("beatport_techno_top100_2026-12-02.txt", "techno")
house = parse_chart("beatport_house_top100_2026-12-02.txt", "house")
for d, n in [(main, "beatport_top100_2026-12-02.csv"),
             (tech, "beatport_techno_top100_2026-12-02.csv"),
             (house, "beatport_house_top100_2026-12-02.csv")]:
    assert len(d) == 100 and d["rank"].min() == 1 and d["rank"].max() == 100
    d.to_csv(os.path.join(DATA, n), index=False)
allb = pd.concat([main, tech, house], ignore_index=True)

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def split_artists(cell):
    # Beatport separates artists with ", "; strip disambiguators like (US), (FR), (NL)
    out = []
    for a in cell.split(","):
        a = re.sub(r"\s*\([^)]*\)\s*$", "", a.strip())
        if a:
            out.append(a)
    return out

def hhi(counts):
    shares = np.array(counts, dtype=float) / float(np.sum(counts))
    return float((shares ** 2).sum() * 10000)

res = {}
for name, d in [("main", main), ("techno", tech), ("house", house)]:
    artists = [a for cell in d["artists"] for a in split_artists(cell)]
    acounts = pd.Series(artists).value_counts()
    lcounts = d["label"].value_counts()
    age_days = [(SNAP - r).days for r in d["release_date"]]
    res[name] = {
        "n_tracks": len(d),
        "n_distinct_artists": int(len(acounts)),
        "artist_slots": int(len(artists)),
        "top_artist": [acounts.index[0], int(acounts.iloc[0])],
        "top3_artist_slots_share": float(acounts.head(3).sum() / len(artists)),
        "artist_hhi": round(hhi(acounts.values), 0),
        "n_distinct_labels": int(len(lcounts)),
        "top_label": [lcounts.index[0], int(lcounts.iloc[0])],
        "top3_label_share": float(lcounts.head(3).sum() / len(d)),
        "label_hhi": round(hhi(lcounts.values), 0),
        "top_labels": {k: int(v) for k, v in lcounts.head(5).items()},
        "median_bpm": float(d["bpm"].median()),
        "bpm_124_136_share": float(((d["bpm"] >= 124) & (d["bpm"] <= 136)).mean()),
        "minor_key_share": float(d["key"].str.endswith("Min").mean()),
        "median_length_sec": float(d["length_sec"].median()),
        "median_age_days": float(np.median(age_days)),
        "share_lt_30d": float(np.mean([a < 30 for a in age_days])),
        "share_gt_1y": float(np.mean([a > 365 for a in age_days])),
        "oldest": [d.loc[int(np.argmax(age_days)), "title"],
                   str(d.loc[int(np.argmax(age_days)), "release_date"])],
        "genre_mix": ({k: int(v) for k, v in d["genre"].value_counts().items()}
                      if name == "main" else None),
        "top_artists": {k: int(v) for k, v in acounts.head(8).items()},
    }

# --- the two games: poll vs chart overlap ---
djmag100 = pd.read_csv(os.path.join(DATA, "top100_2026_clean.csv"))
djmag_names = set(norm(a) for a in djmag100["artist"])
roster = pd.read_csv(os.path.join(DATA, "djmag_long.csv"))["artist"].unique()
roster_norm = set(norm(a) for a in roster)
# also split duos into members ("Dimitri Vegas & Like Mike" -> both members)
for a in roster:
    for m in re.split(r"\s*&\s*", a):
        roster_norm.add(norm(m))

def beatport_artists(d):
    return set(norm(a) for cell in d["artists"] for a in split_artists(cell))

for name, d in [("main", main), ("techno", tech), ("house", house)]:
    arts = beatport_artists(d)
    res[f"{name}_overlap_djmag2026"] = {
        "n_beatport_artists": len(arts),
        "in_djmag_top100_2026": sorted(arts & djmag_names),
        "n_in_djmag_top100_2026": len(arts & djmag_names),
    }
    res[f"{name}_overlap_roster_alltime"] = {
        "in_alltime_top5_roster": sorted(arts & roster_norm),
        "n_in_alltime_top5_roster": len(arts & roster_norm),
    }
all_arts = beatport_artists(allb)
res["all_charts_overlap"] = {
    "n_distinct_artists_all_charts": len(all_arts),
    "in_djmag_top100_2026": sorted(all_arts & djmag_names),
    "n_in_djmag_top100_2026": len(all_arts & djmag_names),
    "in_alltime_top5_roster": sorted(all_arts & roster_norm),
    "n_in_alltime_top5_roster": len(all_arts & roster_norm),
    "n_alltime_roster_total": len(roster),
}
# artists appearing in 2+ of the three charts
from collections import Counter
chart_sets = {c: beatport_artists(d) for c, d in [("main", main), ("techno", tech), ("house", house)]}
cnt = Counter()
for s in chart_sets.values():
    cnt.update(s)
res["artists_in_multiple_charts"] = {a: int(n) for a, n in cnt.items() if n >= 2}

# --- Beatport Top 100 turnover: 21 Nov -> 2 Dec (11 days) ---
old = pd.read_csv(os.path.join(os.path.dirname(BASE), "..", "..", "2026-11-21",
                               "the-release-glut", "data", "raw",
                               "beatport_top100_2026-11-21.csv"))
def norm_title(t):
    t = norm(t)
    t = re.sub(r"\([^)]*\)", "", t)          # drop parentheticals incl. (feat. X)
    t = re.sub(r"\[[^]]*\]", "", t)
    t = re.sub(r"\bfeat\b.*$", "", t)         # drop feat. clauses
    t = re.sub(r"\b(extended mix|extended|original mix|remix|radio edit|club mix|2026 mix|rework)\b", "", t)
    return re.sub(r"\s+", " ", t).strip()

def titles_match(a, b):
    """Equal cores, or one core is a token-prefix of the other (a remixer
    name wedged before 'Remix', e.g. 'Street Player ESSED Remix'). The
    shorter core must have >= 2 tokens to avoid 1-word false positives."""
    if a == b:
        return True
    ta, tb = a.split(), b.split()
    if len(ta) >= 2 and tb[:len(ta)] == ta and len(tb) - len(ta) <= 2:
        return True
    if len(tb) >= 2 and ta[:len(tb)] == tb and len(ta) - len(tb) <= 2:
        return True
    return False
old["key_title"] = old["title"].apply(norm_title)
new = main.copy()
new["key_title"] = new["title"].apply(norm_title)
old_titles = set(old["key_title"])
new_titles = set(new["key_title"])
# match Nov-21 titles to Dec-02 titles (exact core, else token-prefix rule)
pairs = []
for _, orow in old.drop_duplicates("key_title").iterrows():
    for _, nrow in new.iterrows():
        if titles_match(orow["key_title"], nrow["key_title"]):
            pairs.append({"rank_nov21": int(orow["rank"]), "rank_dec02": int(nrow["rank"]),
                          "title": orow["title"], "key_title": orow["key_title"]})
            break
merged = pd.DataFrame(pairs)
matched_old = set(m["key_title"] for m in pairs)
res["turnover_11d"] = {
    "n_nov21_titles": len(old_titles),
    "still_in_top100_dec02": len(matched_old),
    "retention": float(len(matched_old) / len(old_titles)),
    "dropped_titles": sorted(old_titles - matched_old),
}
res["turnover_11d"]["median_abs_rank_move_survivors"] = float(
    (merged["rank_dec02"] - merged["rank_nov21"]).abs().median())
res["turnover_11d"]["survivors"] = merged.sort_values("rank_dec02")[
    ["rank_nov21", "rank_dec02", "title"]].to_dict("records")
# cross-check the Nov-21 summary stats against Dec-2 (BPM corridor, age)
res["nov21_vs_dec02"] = {
    "nov21_median_bpm": float(old["bpm"].median()),
    "dec02_median_bpm": float(main["bpm"].median()),
    "nov21_bpm_124_136": float(((old["bpm"] >= 124) & (old["bpm"] <= 136)).mean()),
    "dec02_bpm_124_136": float(((main["bpm"] >= 124) & (main["bpm"] <= 136)).mean()),
    "nov21_minor_share": float(old["key"].str.endswith("Min").mean()),
    "dec02_minor_share": float(main["key"].str.endswith("Min").mean()),
}

json.dump(res, open(os.path.join(DATA, "beatport_results.json"), "w"), indent=2)
print(json.dumps(res, indent=2))
