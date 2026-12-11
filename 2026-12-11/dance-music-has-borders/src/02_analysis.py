"""Parse cached charts and measure how borderless each genre really is.

Core measure: for every pair of storefronts, the overlap coefficient of
their top-100 track sets (|A n B| / min(|A|,|B|)), plus Jaccard.
Tracks are keyed by Apple track id (im:id), so the same recording counts
as the same track across storefronts; different edits/remixes are
different ids, which if anything understates overlap.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import COUNTRIES, GENRES

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(BASE, "data", "raw")
DATA = os.path.join(BASE, "data")
SNAPSHOT = "2026-12-11"


def parse_itunes(path):
    feed = json.load(open(path)).get("feed", {})
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    rows = []
    for i, e in enumerate(entries):
        price = e.get("im:price", {})
        rows.append({
            "rank": i + 1,
            "track_id": e.get("id", {}).get("attributes", {}).get("im:id", ""),
            "title": e.get("im:name", {}).get("label", ""),
            "artist": e.get("im:artist", {}).get("label", ""),
            "price_amount": float(price.get("attributes", {}).get("amount", np.nan)),
            "price_currency": price.get("attributes", {}).get("currency", ""),
            # some storefronts localize the label, e.g. 2026\u5e7412\u670810\u65e5
            "release_date": (e.get("im:releaseDate", {}).get("attributes", {})
                             .get("label", "")
                             .replace("\u5e74", "-").replace("\u6708", "-")
                             .replace("\u65e5", "")),
            "category": e.get("category", {}).get("attributes", {}).get("term", ""),
        })
    return rows


def parse_applemusic(path):
    feed = json.load(open(path)).get("feed", {})
    rows = []
    for i, e in enumerate(feed.get("results", [])):
        rows.append({
            "rank": i + 1,
            "track_id": e.get("id", ""),
            "title": e.get("name", ""),
            "artist": e.get("artistName", ""),
            "release_date": e.get("releaseDate", ""),
            "category": (e.get("genres") or [{}])[0].get("name", ""),
        })
    return rows


def load_all():
    frames = []
    for cc in COUNTRIES:
        for genre in GENRES:
            path = os.path.join(RAW, f"itunes_{genre}_{cc}.json")
            if not os.path.exists(path):
                continue
            rows = parse_itunes(path)
            for r in rows:
                r.update(country=cc, chart=f"itunes_{genre}")
            frames.extend(rows)
        path = os.path.join(RAW, f"applemusic_all_{cc}.json")
        if os.path.exists(path):
            rows = parse_applemusic(path)
            for r in rows:
                r.update(country=cc, chart="applemusic_all")
            frames.extend(rows)
    df = pd.DataFrame(frames)
    df = df[df.track_id.astype(str) != ""]
    df["track_id"] = df.track_id.astype(str)
    return df


def overlap_stats(df, chart):
    """Pairwise overlap for one chart; returns (pair_df, sets)."""
    sub = df[df.chart == chart]
    sets = {cc: set(g.track_id) for cc, g in sub.groupby("country")}
    sets = {cc: s for cc, s in sets.items() if len(s) >= 50}
    rows = []
    for a, b in combinations(sorted(sets), 2):
        inter = len(sets[a] & sets[b])
        rows.append({
            "a": a, "b": b, "shared": inter,
            "overlap": inter / min(len(sets[a]), len(sets[b])),
            "jaccard": inter / len(sets[a] | sets[b]),
            "same_region": COUNTRIES[a][1] == COUNTRIES[b][1],
            "same_language": COUNTRIES[a][2] == COUNTRIES[b][2],
            "both_english": COUNTRIES[a][2] == COUNTRIES[b][2] == "English",
        })
    return pd.DataFrame(rows), sets


def main():
    df = load_all()
    df.to_csv(os.path.join(DATA, "charts_long.csv"), index=False)
    findings = {"snapshot": SNAPSHOT, "coverage": {}, "genres": {}}

    pair_frames = {}
    for chart in sorted(df.chart.unique()):
        pairs, sets = overlap_stats(df, chart)
        pair_frames[chart] = pairs
        sub = df[df.chart == chart]
        findings["coverage"][chart] = {
            "storefronts": int(len(sets)),
            "slots": int(len(sub)),
            "distinct_tracks": int(sub.track_id.nunique()),
        }
        findings["genres"][chart] = {
            "mean_overlap": round(float(pairs.overlap.mean()), 4),
            "median_overlap": round(float(pairs.overlap.median()), 4),
            "mean_jaccard": round(float(pairs.jaccard.mean()), 4),
            "mean_overlap_same_region": round(float(pairs[pairs.same_region].overlap.mean()), 4),
            "mean_overlap_diff_region": round(float(pairs[~pairs.same_region].overlap.mean()), 4),
            "mean_overlap_same_language": round(float(pairs[pairs.same_language].overlap.mean()), 4),
            "mean_overlap_diff_language": round(float(pairs[~pairs.same_language].overlap.mean()), 4),
            "pairs_zero_shared": int((pairs.shared == 0).sum()),
            "pairs_total": int(len(pairs)),
        }
        pairs.to_csv(os.path.join(DATA, f"pairs_{chart}.csv"), index=False)

    # ---- dance deep dive ----
    dance = df[df.chart == "itunes_dance"].copy()
    pairs = pair_frames["itunes_dance"]

    # how many storefronts each track charts in
    reach = dance.groupby("track_id").country.nunique().rename("n_countries")
    meta = (dance.sort_values("rank").drop_duplicates("track_id")
            .set_index("track_id")[["title", "artist", "release_date"]])
    reach_df = meta.join(reach).sort_values("n_countries", ascending=False)
    reach_df.to_csv(os.path.join(DATA, "dance_track_reach.csv"))
    findings["dance_reach"] = {
        "tracks_in_1_country_share": round(float((reach == 1).mean()), 4),
        "tracks_in_10plus": int((reach >= 10).sum()),
        "tracks_in_20plus": int((reach >= 20).sum()),
        "max_countries": int(reach.max()),
        "top10": [
            {"title": r.title, "artist": r.artist, "n_countries": int(r.n_countries)}
            for r in reach_df.head(10).itertuples()
        ],
    }

    # per-country self-sufficiency: share of its top 100 found nowhere else,
    # and mean overlap with everyone else
    local_only = reach[reach == 1].index
    country_rows = []
    for cc, g in dance.groupby("country"):
        if len(g) < 50:
            continue
        mine = pairs[(pairs.a == cc) | (pairs.b == cc)]
        country_rows.append({
            "country": cc, "name": COUNTRIES[cc][0], "region": COUNTRIES[cc][1],
            "language": COUNTRIES[cc][2], "n_tracks": len(g),
            "local_only_share": float(g.track_id.isin(local_only).mean()),
            "mean_overlap_others": float(mine.overlap.mean()),
            "max_overlap": float(mine.overlap.max()),
            "closest": (mine.loc[mine.overlap.idxmax(), "b"]
                        if mine.loc[mine.overlap.idxmax(), "a"] == cc
                        else mine.loc[mine.overlap.idxmax(), "a"]),
        })
    cdf = pd.DataFrame(country_rows).sort_values("local_only_share", ascending=False)
    cdf.to_csv(os.path.join(DATA, "dance_country_stats.csv"), index=False)
    findings["dance_countries"] = {
        "most_local": cdf.head(8)[["name", "local_only_share", "mean_overlap_others"]]
                      .round(3).to_dict("records"),
        "most_global": cdf.tail(8)[["name", "local_only_share", "mean_overlap_others"]]
                       .round(3).to_dict("records"),
    }

    # Canada vs US, and each one's closest partners
    def partners(cc, chart_pairs, k=6):
        mine = chart_pairs[(chart_pairs.a == cc) | (chart_pairs.b == cc)].copy()
        mine["other"] = np.where(mine.a == cc, mine.b, mine.a)
        return (mine.sort_values("overlap", ascending=False).head(k)
                [["other", "shared", "overlap"]].round(3).to_dict("records"))

    findings["canada_us"] = {}
    for chart in ["itunes_dance", "itunes_pop", "itunes_all", "applemusic_all"]:
        p = pair_frames[chart]
        row = p[((p.a == "ca") & (p.b == "us")) | ((p.a == "us") & (p.b == "ca"))]
        if len(row):
            findings["canada_us"][chart] = {
                "shared": int(row.shared.iloc[0]),
                "overlap": round(float(row.overlap.iloc[0]), 3),
                "ca_closest": partners("ca", p),
                "us_closest": partners("us", p),
            }

    # taste blocs: hierarchical clustering on 1 - overlap (dance)
    countries = sorted(cdf.country)
    mat = pd.DataFrame(0.0, index=countries, columns=countries)
    for r in pairs.itertuples():
        if r.a in mat.index and r.b in mat.index:
            mat.loc[r.a, r.b] = mat.loc[r.b, r.a] = r.overlap
    np.fill_diagonal(mat.values, 1.0)
    mat.to_csv(os.path.join(DATA, "dance_overlap_matrix.csv"))
    dist = squareform(1 - mat.values, checks=False)
    Z = linkage(dist, method="average")
    labels = fcluster(Z, t=6, criterion="maxclust")
    blocs = defaultdict(list)
    for cc, lab in zip(countries, labels):
        blocs[int(lab)].append(COUNTRIES[cc][0])
    findings["dance_blocs_k6"] = sorted(blocs.values(), key=len, reverse=True)
    np.save(os.path.join(DATA, "dance_linkage.npy"), Z)
    json.dump(countries, open(os.path.join(DATA, "dance_countries_order.json"), "w"))

    # track age + title markers by genre
    df["release"] = pd.to_datetime(df.release_date, errors="coerce", utc=True,
                                   format="mixed")
    snap = pd.Timestamp(SNAPSHOT, tz="UTC")
    df["age_days"] = (snap - df.release).dt.days
    df["is_remix"] = df.title.str.contains(r"remix|rework|edit\)", case=False, regex=True)
    df["is_collab"] = df.artist.str.contains(r"&|,|feat\.|featuring| x ", case=False, regex=True)
    age_stats = {}
    for chart, g in df.groupby("chart"):
        age_stats[chart] = {
            "median_age_days": float(g.age_days.median()),
            "share_over_1yr": round(float((g.age_days > 365).mean()), 3),
            "share_over_5yr": round(float((g.age_days > 1825).mean()), 3),
            "remix_share": round(float(g.is_remix.mean()), 3),
            "collab_share": round(float(g.is_collab.mean()), 3),
        }
    findings["age_and_markers"] = age_stats

    # dance age by country (catalog vs fresh markets)
    dage = (dance.assign(age_days=(snap - pd.to_datetime(
                dance.release_date, errors="coerce", utc=True,
                format="mixed")).dt.days)
            .groupby("country").age_days.median().sort_values())
    findings["dance_median_age_by_country"] = {
        COUNTRIES[cc][0]: int(v) for cc, v in dage.items() if not np.isnan(v)
    }

    # top dance artists by slots and by country-reach
    art = dance.groupby("artist").agg(
        slots=("track_id", "size"), countries=("country", "nunique"),
        tracks=("track_id", "nunique")).sort_values("slots", ascending=False)
    art.to_csv(os.path.join(DATA, "dance_artist_stats.csv"))
    findings["dance_top_artists"] = art.head(12).reset_index().to_dict("records")

    # ---- pair model: what predicts overlap? (dance) ----
    p = pairs.copy()
    # each country's local-only share as a "closedness" feature
    closed = cdf.set_index("country").local_only_share
    p["closed_a"] = p.a.map(closed)
    p["closed_b"] = p.b.map(closed)
    p["closed_mean"] = (p.closed_a + p.closed_b) / 2
    feats = ["same_region", "same_language", "both_english"]
    X = np.column_stack([np.ones(len(p))] + [p[f].astype(float) for f in feats])
    y = p.overlap.values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    # bootstrap CIs (pairs are not independent; treat as descriptive)
    rng = np.random.default_rng(7)
    boots = []
    for _ in range(500):
        idx = rng.integers(0, len(p), len(p))
        b, *_ = np.linalg.lstsq(X[idx], y[idx], rcond=None)
        boots.append(b)
    boots = np.array(boots)
    findings["pair_model_dance"] = {
        "n_pairs": int(len(p)),
        "r2": round(float(1 - resid.var() / y.var()), 3),
        "coefs": {
            name: {"beta": round(float(beta[i + 1]), 4),
                   "ci95": [round(float(np.percentile(boots[:, i + 1], 2.5)), 4),
                            round(float(np.percentile(boots[:, i + 1], 97.5)), 4)]}
            for i, name in enumerate(feats)
        },
        "intercept": round(float(beta[0]), 4),
    }


    # ---- common-storefront genre comparison (fair fight) ----
    chart_sets = {}
    for chart in ["itunes_dance", "itunes_pop", "itunes_country",
                  "itunes_all", "applemusic_all"]:
        sub = df[df.chart == chart]
        chart_sets[chart] = {cc: set(g.track_id) for cc, g in sub.groupby("country")
                             if len(g) >= 50}
    common = sorted(set.intersection(*[set(s) for s in chart_sets.values()]))
    findings["common_storefronts"] = {"n": len(common), "codes": common}
    findings["genre_overlap_common_set"] = {}
    for chart, s in chart_sets.items():
        ov = [len(s[a] & s[b]) / min(len(s[a]), len(s[b]))
              for a, b in combinations(common, 2)]
        findings["genre_overlap_common_set"][chart] = {
            "mean": round(float(np.mean(ov)), 4),
            "median": round(float(np.median(ov)), 4),
        }
    # hip-hop charts are shallower (median ~43 entries); own-set, min 30
    sub = df[df.chart == "itunes_hiphop"]
    hs = {cc: set(g.track_id) for cc, g in sub.groupby("country") if len(g) >= 30}
    ov = [len(hs[a] & hs[b]) / min(len(hs[a]), len(hs[b]))
          for a, b in combinations(sorted(hs), 2)]
    findings["genre_overlap_common_set"]["itunes_hiphop_own_set"] = {
        "mean": round(float(np.mean(ov)), 4), "median": round(float(np.median(ov)), 4),
        "storefronts": len(hs),
    }

    # ---- core vs isolates: graph where edge = >=10 shared tracks ----
    for thresh in (0.05, 0.10):
        adj = {cc: set() for cc in cdf.country}
        for r in pairs[pairs.overlap >= thresh].itertuples():
            if r.a in adj and r.b in adj:
                adj[r.a].add(r.b); adj[r.b].add(r.a)
        seen, comps = set(), []
        for cc in adj:
            if cc in seen:
                continue
            stack, comp = [cc], []
            while stack:
                x = stack.pop()
                if x in seen:
                    continue
                seen.add(x); comp.append(x); stack += list(adj[x] - seen)
            comps.append(sorted(COUNTRIES[c][0] for c in comp))
        comps.sort(key=len, reverse=True)
        findings[f"dance_components_{int(thresh*100)}pct"] = {
            "core": comps[0], "core_size": len(comps[0]),
            "isolates": [c[0] for c in comps[1:] if len(c) == 1],
            "other_components": [c for c in comps[1:] if len(c) > 1],
        }

    # ---- closest partner + Asia focus ----
    cdf_idx = cdf.set_index("country")
    findings["closest_partners"] = {
        COUNTRIES[cc][0]: {"closest": COUNTRIES[cdf_idx.loc[cc, "closest"]][0],
                           "overlap": round(float(cdf_idx.loc[cc, "max_overlap"]), 3)}
        for cc in cdf.country
    }
    asia = ["jp", "tw", "hk", "sg", "my", "id", "ph", "th", "vn", "in"]
    findings["asia_dance"] = {}
    for cc in asia:
        if cc not in cdf_idx.index:
            continue
        row = pairs[((pairs.a == cc) & (pairs.b == "us")) |
                    ((pairs.a == "us") & (pairs.b == cc))]
        findings["asia_dance"][COUNTRIES[cc][0]] = {
            "local_only_share": round(float(cdf_idx.loc[cc, "local_only_share"]), 3),
            "mean_overlap_others": round(float(cdf_idx.loc[cc, "mean_overlap_others"]), 3),
            "overlap_with_us": round(float(row.overlap.iloc[0]), 3) if len(row) else None,
            "closest": COUNTRIES[cdf_idx.loc[cc, "closest"]][0],
        }

    # ---- catalog weight: who fills the slots ----
    dance_age = dance.copy()
    dance_age["release"] = pd.to_datetime(dance_age.release_date, errors="coerce",
                                          utc=True, format="mixed")
    dance_age["age_years"] = (snap - dance_age.release).dt.days / 365.25
    findings["dance_catalog"] = {
        "share_slots_over_5yr": round(float((dance_age.age_years > 5).mean()), 3),
        "share_slots_over_10yr": round(float((dance_age.age_years > 10).mean()), 3),
        "share_slots_under_90d": round(float((dance_age.age_years < 90 / 365.25).mean()), 3),
        "median_age_years": round(float(dance_age.age_years.median()), 2),
    }
    # same for pop/country/all on slots
    for chart in ["itunes_pop", "itunes_country", "itunes_all"]:
        g = df[df.chart == chart]
        rel = pd.to_datetime(g.release_date, errors="coerce", utc=True, format="mixed")
        yrs = (snap - rel).dt.days / 365.25
        findings["dance_catalog"][chart] = {
            "median_age_years": round(float(yrs.median()), 2),
            "share_slots_over_5yr": round(float((yrs > 5).mean()), 3),
        }

    json.dump(findings, open(os.path.join(DATA, "findings.json"), "w"), indent=2)
    print(json.dumps(findings["coverage"], indent=1))
    print(json.dumps(findings["genres"], indent=1))
    print("reach:", findings["dance_reach"]["tracks_in_1_country_share"],
          "max", findings["dance_reach"]["max_countries"])
    print("blocs:", findings["dance_blocs_k6"])


if __name__ == "__main__":
    main()
