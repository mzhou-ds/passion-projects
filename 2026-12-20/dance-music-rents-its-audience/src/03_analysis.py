"""Analysis for build #102: Dance Music Rents Its Audience.

Questions:
1. Who owns the streams under an artist's name? Solo vs co-lead vs
   feature shares by genre (median artist, bootstrap CI).
2. How deep is the audience? Daily streams per monthly listener,
   catalog velocity (daily / lifetime), current vs peak listeners.
3. Is the dance gap just size? Tier-matched comparison (streams
   quintiles) + OLS of depth on genre with size controls.
4. Solo tracks vs solo streams: does the solo catalog exist but not
   collect? Track-count shares vs stream shares; top-song concentration.
5. Generations inside dance: pioneer / peak-edm / new-wave.
6. The two scoreboards: DJ Mag Top 100 (2026) and Beatport Top 100
   (2026-12-02, build #84) matched against the streaming elite.
7. What predicts depth across all 314 roster artists? OLS with
   permutation-style drop-one R2.
"""
import json
import os
import re

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RNG = np.random.default_rng(20261220)
GENRES = ["dance", "pop", "hip-hop", "rock", "country", "latin"]


def boot_median_ci(x, n=4000):
    x = np.asarray([v for v in x if pd.notna(v)], dtype=float)
    if len(x) < 3:
        return float(np.median(x)), float("nan"), float("nan")
    meds = [np.median(RNG.choice(x, size=len(x), replace=True))
            for _ in range(n)]
    return float(np.median(x)), float(np.percentile(meds, 2.5)), \
        float(np.percentile(meds, 97.5))


def ols(X, y, names):
    X1 = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    dof = len(y) - X1.shape[1]
    sigma2 = resid @ resid / dof
    cov = sigma2 * np.linalg.inv(X1.T @ X1)
    se = np.sqrt(np.diag(cov))
    r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean()))
    return {"names": ["intercept"] + names, "beta": beta.tolist(),
            "se": se.tolist(), "t": (beta / se).tolist(), "r2": float(r2),
            "n": int(len(y))}


def main():
    roster = pd.read_csv(os.path.join(BASE, "data", "roster_matched.csv"))
    pages = pd.read_csv(os.path.join(BASE, "data", "artist_pages.csv"))
    kworb = pd.read_csv(os.path.join(BASE, "data", "kworb_artists.csv"))
    df = roster[roster.in_top3000 == True].copy()  # noqa: E712
    df = df.merge(pages.drop(columns=["genre", "cohort"]),
                  on="artist", how="left")
    df["solo_share"] = df.solo_m / df.streams_m
    df["colead_share"] = (df.lead_m - df.solo_m) / df.streams_m
    df["feature_share"] = df.feature_m / df.streams_m
    df["velocity"] = df.daily_m / df.streams_m          # per day
    df["depth"] = df.daily_m * 1e6 / df.monthly_listeners  # streams/listener/day
    df["peak_ratio"] = df.monthly_listeners / df.peak_listeners
    df["solo_track_share"] = df.tracks_solo / df.tracks_total
    df["streams_per_track_m"] = df.streams_m / df.tracks_total
    df.to_csv(os.path.join(BASE, "data", "analysis_frame.csv"), index=False)

    out = {"snapshot": "2026-12-20", "n_roster": int(len(roster)),
           "n_matched": int(len(df)), "genres": {}}
    for g in GENRES:
        sub = df[df.genre == g]
        entry = {"n": int(len(sub)),
                 "n_roster": int((roster.genre == g).sum())}
        for col in ["solo_share", "colead_share", "feature_share",
                    "depth", "velocity", "peak_ratio", "solo_track_share",
                    "top1_share", "top5_share", "top10_share",
                    "streams_m", "daily_m", "monthly_listeners",
                    "tracks_total", "streams_per_track_m"]:
            med, lo, hi = boot_median_ci(sub[col])
            entry[col] = {"median": med, "ci_lo": lo, "ci_hi": hi,
                          "q1": float(sub[col].quantile(0.25)),
                          "q3": float(sub[col].quantile(0.75))}
        # stream-weighted (aggregate) ownership
        entry["aggregate"] = {
            "solo_share": float(sub.solo_m.sum() / sub.streams_m.sum()),
            "colead_share": float((sub.lead_m - sub.solo_m).sum()
                                  / sub.streams_m.sum()),
            "feature_share": float(sub.feature_m.sum()
                                   / sub.streams_m.sum()),
            "total_streams_b": float(sub.streams_m.sum() / 1000),
        }
        out["genres"][g] = entry

    # --- tier-matched: streams quintiles over pooled roster ---
    df["tier"] = pd.qcut(df.streams_m, 5,
                         labels=["Q1 smallest", "Q2", "Q3", "Q4",
                                 "Q5 biggest"])
    tier = (df.groupby(["tier", "genre"], observed=True)
              .agg(n=("artist", "count"),
                   solo_share=("solo_share", "median"),
                   depth=("depth", "median"))
              .reset_index())
    tier.to_csv(os.path.join(BASE, "output", "tier_matched.csv"),
                index=False)
    out["tier_matched"] = tier.to_dict("records")

    # --- OLS: log depth on genre + size; solo share on genre + size ---
    d = df.dropna(subset=["depth"]).copy()
    dummies = pd.get_dummies(d.genre, prefix="g", drop_first=False)
    cols = [c for c in dummies.columns if c != "g_dance"]
    X = np.column_stack([dummies[cols].values.astype(float),
                         np.log(d.streams_m), np.log(d.monthly_listeners)])
    out["ols_log_depth"] = ols(X, np.log(d.depth).values,
                               cols + ["log_streams", "log_listeners"])
    X2 = np.column_stack([dummies[cols].values.astype(float),
                          np.log(d.streams_m)])
    out["ols_solo_share"] = ols(X2, d.solo_share.values,
                                cols + ["log_streams"])

    # --- what predicts depth: drop-one R2 ---
    feats = {
        "solo_share": d.solo_share, "feature_share": d.feature_share,
        "log_streams": np.log(d.streams_m),
        "log_listeners": np.log(d.monthly_listeners),
        "top10_share": d.top10_share, "peak_ratio": d.peak_ratio,
        "log_tracks": np.log(d.tracks_total),
    }
    dd = d.dropna(subset=["top10_share", "peak_ratio"])
    feats = {k: v.loc[dd.index] for k, v in feats.items()}
    y = np.log(dd.depth).values
    full = ols(np.column_stack([v.values for v in feats.values()]), y,
               list(feats.keys()))
    drops = {}
    for k in feats:
        rest = [v.values for kk, v in feats.items() if kk != k]
        drops[k] = full["r2"] - ols(np.column_stack(rest), y,
                                    [kk for kk in feats if kk != k])["r2"]
    out["depth_model"] = {"full": full, "drop_one_r2": drops}

    # --- dance cohorts ---
    cohorts = {}
    for c in ["pioneer", "peak-edm", "new-wave"]:
        sub = df[(df.genre == "dance") & (df.cohort == c)]
        cohorts[c] = {"n": int(len(sub)),
                      "n_roster": int(((roster.genre == "dance")
                                       & (roster.cohort == c)).sum())}
        for col in ["solo_share", "colead_share", "feature_share",
                    "depth", "velocity", "peak_ratio", "top10_share",
                    "streams_m", "monthly_listeners"]:
            med, lo, hi = boot_median_ci(sub[col])
            cohorts[c][col] = {"median": med, "ci_lo": lo, "ci_hi": hi}
    out["dance_cohorts"] = cohorts

    # --- DJ Mag + Beatport vs streaming elite ---
    kworb_names = {a.lower(): a for a in kworb.artist}
    kworb["rank_streams"] = range(1, len(kworb) + 1)
    kw_rank = dict(zip(kworb.artist.str.lower(), kworb.rank_streams))
    djmag = pd.read_csv(os.path.join(BASE, "data", "djmag_top100_2026.csv"))
    djmag["in_top3000"] = djmag.artist.str.lower().isin(kworb_names)
    djmag["streams_rank"] = djmag.artist.str.lower().map(kw_rank)
    djmag.to_csv(os.path.join(BASE, "output", "djmag_vs_streaming.csv"),
                 index=False)
    out["djmag"] = {
        "n_in_top3000": int(djmag.in_top3000.sum()),
        "top10_in_top3000": int(djmag.head(10).in_top3000.sum()),
        "median_streams_rank_of_matched":
            float(djmag.streams_rank.median()),
        "missing": djmag.loc[~djmag.in_top3000, "artist"].tolist(),
    }
    beat = pd.read_csv(os.path.join(
        BASE, "data", "beatport_top100_2026-12-02.csv"))
    names = set()
    for cell in beat.artists.dropna():
        for part in re.split(r",| & | x | feat\.? ", str(cell)):
            p = part.strip()
            if p:
                names.add(p)
    in_kw = [n for n in names if n.lower() in kworb_names]
    out["beatport"] = {"distinct_credited_artists": len(names),
                       "in_top3000": len(in_kw),
                       "examples_in": sorted(in_kw)[:20]}

    # --- extremes for the write-up ---
    dance = df[df.genre == "dance"].sort_values("solo_share")
    out["dance_lowest_solo"] = dance.head(8)[
        ["artist", "solo_share", "streams_m", "depth"]].to_dict("records")
    out["dance_highest_solo"] = dance.tail(8)[
        ["artist", "solo_share", "streams_m", "depth"]].to_dict("records")
    out["dance_deepest"] = df[df.genre == "dance"].nlargest(8, "depth")[
        ["artist", "depth", "solo_share", "monthly_listeners"]
    ].to_dict("records")
    out["dance_shallowest"] = df[df.genre == "dance"].nsmallest(8, "depth")[
        ["artist", "depth", "solo_share", "monthly_listeners"]
    ].to_dict("records")

    os.makedirs(os.path.join(BASE, "output"), exist_ok=True)
    with open(os.path.join(BASE, "output", "results.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)

    # console summary
    print(f"matched {len(df)}/{len(roster)} roster artists")
    for g in GENRES:
        e = out["genres"][g]
        print(f"{g:8s} n={e['n']:3d} solo {e['solo_share']['median']*100:5.1f}% "
              f"colead {e['colead_share']['median']*100:5.1f}% "
              f"feat {e['feature_share']['median']*100:5.1f}% "
              f"depth {e['depth']['median']:.3f} "
              f"velocity {e['velocity']['median']*100:.3f}%/d "
              f"peakratio {e['peak_ratio']['median']:.2f} "
              f"top10 {e['top10_share']['median']*100:.0f}% "
              f"soloTracks {e['solo_track_share']['median']*100:.0f}%")
    for c, e in cohorts.items():
        print(f"dance/{c:9s} n={e['n']:2d}/{e['n_roster']} "
              f"solo {e['solo_share']['median']*100:.1f}% "
              f"depth {e['depth']['median']:.3f}")
    print("DJ Mag in top3000:", out["djmag"]["n_in_top3000"], "/100")
    print("Beatport artists in top3000:", out["beatport"]["in_top3000"],
          "/", out["beatport"]["distinct_credited_artists"])
    print("OLS log-depth R2", round(out["ols_log_depth"]["r2"], 3),
          dict(zip(out["ols_log_depth"]["names"],
                   np.round(out["ols_log_depth"]["beta"], 3))))
    print("depth model R2", round(full["r2"], 3), "drop-one",
          {k: round(v, 3) for k, v in drops.items()})


if __name__ == "__main__":
    main()
