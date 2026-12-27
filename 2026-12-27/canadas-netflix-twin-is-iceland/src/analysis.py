"""Canada's Netflix twin is Iceland. America's is Canada.

Question: if you measure cultural proximity by what actually charts --
every weekly Netflix Top 10 (Films + TV) in 94 countries, 2021-07-04 to
2026-12-20, 286 weeks -- who is Canada's nearest neighbour, and who is
America's? The naive expectation is that they are each other's, by a mile:
same language, same continent, 8,891 km of shared border.

They are not. The asymmetry, and the film/TV split underneath it, is the
finding. This script computes:

  1. Pairwise chart overlap for all country pairs (mean shared titles per
     Top 10 list), overall / Films only / TV only, plus a rank-weighted
     version (cosine on (11-rank)/10 weights) and split-period checks.
  2. Nearest-neighbour structure: who points at whom.
  3. "Breadth" of every charting title (in how many countries' Top 10s it
     appears the same week) -- the mechanism variable. Global day-and-date
     titles have breadth 40-90; territorial licensed library titles have
     breadth 1-5.
  4. Conditional overlap by breadth, and a Kitagawa-style reweighting of
     the film/TV overlap gap.
  5. A logistic model of P(title charts in both CA and US | charts in at
     least one) on breadth, category, and rank.
  6. Ward clustering of countries on film-chart distance.
  7. Non-English share of CA vs US chart slots (language from the global
     Top 10 category of the same title), and the most country-skewed titles.

Outputs: data/*.csv, data/summary.json, data/partner_top10.json.
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

BASE = Path(__file__).resolve().parents[1]
RAW, DATA = BASE / "data" / "raw", BASE / "data"
MIN_WEEKS = 200          # of 286; drops Russia (35 weeks, exited Mar 2022)
BREADTH_BINS = [0, 2, 5, 10, 20, 40, 200]
BREADTH_LABELS = ["1-2", "3-5", "6-10", "11-20", "21-40", "41+"]


def load():
    c = pd.read_csv(RAW / "countries.tsv", sep="\t")
    g = pd.read_csv(RAW / "global.tsv", sep="\t")
    for df in (c, g):
        df["key"] = (df.show_title.str.lower().str.strip() + "|"
                     + df.season_title.fillna("").str.lower().str.strip())
    return c, g


# ---------------------------------------------------------------- similarity
def overlap_matrices(c, cats, lo="0000", hi="9999"):
    """Mean shared titles per list + observation counts, all country pairs.

    For each week x category, build a countries x titles binary matrix M;
    M @ M.T counts shared titles for every pair at once. The rank-weighted
    robustness check is cosine similarity on weights (11-rank)/10,
    averaged over the same lists.
    """
    isos = sorted(c.country_iso2.unique())
    ix = {iso: i for i, iso in enumerate(isos)}
    n = len(isos)
    total, wtotal, count = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    sub = c[c.category.isin(cats) & (c.week >= lo) & (c.week <= hi)]
    for (_, _), df in sub.groupby(["week", "category"]):
        titles = {k: j for j, k in enumerate(df.key.unique())}
        M = np.zeros((n, len(titles)))
        W = np.zeros((n, len(titles)))
        rows = df.country_iso2.map(ix).values
        cols = df.key.map(titles).values
        M[rows, cols] = 1
        W[rows, cols] = (11 - df.weekly_rank.values) / 10
        total += M @ M.T
        norms = np.sqrt((W ** 2).sum(axis=1))
        denom = np.outer(norms, norms)
        wtotal += np.where(denom > 0, (W @ W.T) / np.maximum(denom, 1e-12), 0)
        present = (M.sum(axis=1) > 0).astype(float)
        count += np.outer(present, present)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(count > 0, total / np.maximum(count, 1), np.nan)
        wmean = np.where(count > 0, wtotal / np.maximum(count, 1), np.nan)
    return isos, mean, wmean, count


def partners(isos, mean, count, base, min_lists):
    """Ranked partner list for one country, coverage-filtered."""
    i = isos.index(base)
    s = pd.Series(mean[i], index=isos).drop(base)
    s = s[count[i][[isos.index(x) for x in s.index]] >= min_lists]
    return s.sort_values(ascending=False)


def nearest_neighbours(isos, mean, count, min_lists):
    nn = {}
    for iso in isos:
        s = partners(isos, mean, count, iso, min_lists)
        if len(s):
            nn[iso] = (s.index[0], float(s.iloc[0]))
    return nn


# ------------------------------------------------------------------- breadth
def add_breadth(c):
    breadth = (c.groupby(["week", "category", "key"]).country_iso2.nunique()
                 .rename("breadth").reset_index())
    c = c.merge(breadth, on=["week", "category", "key"])
    # breadth outside CA/US: the exogenous part, for the model
    other = (c[~c.country_iso2.isin(["CA", "US"])]
             .groupby(["week", "category", "key"]).country_iso2.nunique()
             .rename("breadth_other").reset_index())
    c = c.merge(other, on=["week", "category", "key"], how="left")
    c["breadth_other"] = c.breadth_other.fillna(0)
    return c


def conditional_overlap(c):
    """P(title also charts across the border | breadth bin), CA->US, US->CA."""
    frames = []
    for home, away in [("CA", "US"), ("US", "CA")]:
        away_keys = set(zip(c[c.country_iso2 == away].week,
                            c[c.country_iso2 == away].category,
                            c[c.country_iso2 == away].key))
        d = c[c.country_iso2 == home].copy()
        d["also_away"] = [(w, ct, k) in away_keys
                           for w, ct, k in zip(d.week, d.category, d.key)]
        d["b_bin"] = pd.cut(d.breadth, BREADTH_BINS, labels=BREADTH_LABELS)
        t = (d.groupby(["category", "b_bin"], observed=True).also_away
               .agg(["mean", "count"]).reset_index())
        t["direction"] = f"{home}->{away}"
        frames.append(t)
    return pd.concat(frames, ignore_index=True)


def reweight_gap(c):
    """How much of the TV-vs-Films overlap gap is breadth composition?

    Reweight TV slots to the Films breadth distribution (and vice versa)
    using CA->US conditional rates. If composition explains the gap, the
    reweighted TV rate falls to the Films rate.
    """
    cond = conditional_overlap(c)
    ca = cond[cond.direction == "CA->US"]
    rates = {(r.category, r.b_bin): r["mean"] for _, r in ca.iterrows()}
    shares = {}
    for cat in ["Films", "TV"]:
        t = ca[ca.category == cat]
        shares[cat] = {r.b_bin: r["count"] / t["count"].sum()
                       for _, r in t.iterrows()}
    out = {}
    for rate_cat in ["Films", "TV"]:
        for share_cat in ["Films", "TV"]:
            out[f"{rate_cat}_rates_x_{share_cat}_mix"] = float(sum(
                rates[(rate_cat, b)] * shares[share_cat].get(b, 0)
                for b in BREADTH_LABELS))
    return out


# --------------------------------------------------------------------- model
def logistic_model(c):
    """P(in both charts | in at least one), title-week level, CA/US union."""
    ca = c[c.country_iso2 == "CA"][["week", "category", "key", "show_title",
                                    "weekly_rank", "breadth_other"]]
    us = c[c.country_iso2 == "US"][["week", "category", "key",
                                    "weekly_rank", "breadth_other"]]
    m = ca.merge(us, on=["week", "category", "key"], how="outer",
                 suffixes=("_ca", "_us"))
    m["both"] = (m.weekly_rank_ca.notna() & m.weekly_rank_us.notna()).astype(float)
    m["breadth_other"] = m.breadth_other_ca.fillna(m.breadth_other_us)
    m["best_rank"] = m[["weekly_rank_ca", "weekly_rank_us"]].min(axis=1)
    m["is_tv"] = (m.category == "TV").astype(float)
    m["log_breadth"] = np.log1p(m.breadth_other)
    m["log_breadth_x_tv"] = m.log_breadth * m.is_tv
    X = np.column_stack([np.ones(len(m)), m.log_breadth, m.is_tv,
                         m.log_breadth_x_tv, m.best_rank])
    y = m.both.values
    beta = np.zeros(X.shape[1])
    for _ in range(50):                      # Newton-Raphson
        p = 1 / (1 + np.exp(-X @ beta))
        W = p * (1 - p)
        step = np.linalg.solve(X.T @ (X * W[:, None]) + 1e-8 * np.eye(len(beta)),
                               X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    p = 1 / (1 + np.exp(-X @ beta))
    # AUC by Mann-Whitney
    order = np.argsort(p)
    ranks = np.empty(len(p)); ranks[order] = np.arange(1, len(p) + 1)
    auc = (ranks[y == 1].sum() - (y == 1).sum() * ((y == 1).sum() + 1) / 2) \
        / ((y == 1).sum() * (y == 0).sum())
    names = ["intercept", "log1p(breadth_other)", "is_tv",
             "log_breadth_x_tv", "best_rank"]
    return {
        "n_title_weeks": int(len(m)),
        "share_both": float(y.mean()),
        "auc": float(auc),
        "coefficients": {n: float(b) for n, b in zip(names, beta)},
        "odds_ratios": {n: float(np.exp(b)) for n, b in zip(names, beta)},
        # predicted P(both) for a #5-ranked title at breadth_other 0/5/40
        "predicted": {
            f"{cat}_breadth{bo}": float(1 / (1 + np.exp(-(
                beta[0] + beta[1] * np.log1p(bo) + beta[2] * tv
                + beta[3] * np.log1p(bo) * tv + beta[4] * 5))))
            for cat, tv in [("Films", 0), ("TV", 1)] for bo in [0, 5, 40]
        },
    }


# ---------------------------------------------------------------------- main
def main():
    c, g = load()
    c = add_breadth(c)
    names = dict(zip(c.country_iso2, c.country_name))
    summary = {
        "weeks": int(c.week.nunique()),
        "week_min": c.week.min(), "week_max": c.week.max(),
        "countries": int(c.country_iso2.nunique()),
        "rows": int(len(c)),
    }

    mats = {}
    for label, cats, min_lists in [("overall", ["Films", "TV"], 2 * MIN_WEEKS),
                                   ("films", ["Films"], MIN_WEEKS),
                                   ("tv", ["TV"], MIN_WEEKS)]:
        isos, mean, wmean, count = overlap_matrices(c, cats)
        mats[label] = (isos, mean, wmean, count, min_lists)
        nn = nearest_neighbours(isos, mean, count, min_lists)
        summary[label] = {}
        for base, other in [("CA", "US"), ("US", "CA")]:
            s = partners(isos, mean, count, base, min_lists)
            ws = partners(isos, wmean, count, base, min_lists)
            summary[label][base] = {
                "nearest": s.index[0], "nearest_overlap": float(s.iloc[0]),
                "top5": [(k, round(float(v), 2)) for k, v in s.head(5).items()],
                f"{other}_overlap": float(s[other]),
                f"{other}_rank": int(list(s.index).index(other) + 1),
                f"{other}_of": int(len(s)),
                "weighted_nearest": ws.index[0],
                f"weighted_{other}_rank": int(list(ws.index).index(other) + 1),
            }
        summary[label]["point_at_us"] = sorted(k for k, v in nn.items() if v[0] == "US")
        summary[label]["point_at_ca"] = sorted(k for k, v in nn.items() if v[0] == "CA")
        mutual = [(a, b) for a, (b, _) in nn.items()
                  if nn.get(b, ("",))[0] == a and a < b]
        summary[label]["mutual_nn_pairs"] = [list(p) for p in sorted(mutual)]
        summary[label]["nn_counts_top"] = Counter(v[0] for v in nn.values()).most_common(5)

    # CA-US pair rank among all pairs (overall)
    isos, mean, _, count, min_lists = mats["overall"]
    pair_vals = []
    for i, a in enumerate(isos):
        for j in range(i + 1, len(isos)):
            if count[i, j] >= min_lists:
                pair_vals.append(((a, isos[j]), mean[i, j]))
    pair_vals.sort(key=lambda x: -x[1])
    summary["ca_us_pair_rank"] = [k for k, _ in pair_vals].index(("CA", "US")) + 1
    summary["n_pairs"] = len(pair_vals)
    summary["top_pairs"] = [([a, b], round(float(v), 2)) for (a, b), v in pair_vals[:10]]

    # split-period stability of Canada's nearest neighbour
    for label, lo, hi in [("2021_2023", "2021-01-01", "2023-12-31"),
                          ("2024_2026", "2024-01-01", "2026-12-31")]:
        isos_p, mean_p, _, count_p = overlap_matrices(c, ["Films", "TV"], lo, hi)
        s = partners(isos_p, mean_p, count_p, "CA", 200)
        summary[f"ca_nearest_{label}"] = [(k, round(float(v), 2))
                                          for k, v in s.head(3).items()]

    # weekly CA-US overlap series
    rows = []
    for (week, cat), df in c.groupby(["week", "category"]):
        ca = df[df.country_iso2 == "CA"]; us = df[df.country_iso2 == "US"]
        if len(ca) == 10 and len(us) == 10:
            ca_r = dict(zip(ca.key, ca.weekly_rank))
            us_r = dict(zip(us.key, us.weekly_rank))
            rows.append({
                "week": week, "category": cat,
                "overlap": len(set(ca_r) & set(us_r)),
                "same_no1": [k for k, v in ca_r.items() if v == 1][0]
                            == [k for k, v in us_r.items() if v == 1][0],
                "top3_overlap": len({k for k, v in ca_r.items() if v <= 3}
                                    & {k for k, v in us_r.items() if v <= 3}),
            })
    weekly = pd.DataFrame(rows)
    weekly.to_csv(DATA / "weekly_ca_us_overlap.csv", index=False)
    summary["weekly"] = {
        cat: {"mean_overlap": float(d.overlap.mean()),
              "same_no1_rate": float(d.same_no1.mean()),
              "mean_top3_overlap": float(d.top3_overlap.mean())}
        for cat, d in weekly.groupby("category")}
    summary["weekly_by_year"] = {
        f"{y}_{cat}": float(d.overlap.mean())
        for (y, cat), d in weekly.groupby([weekly.week.str[:4], "category"])}

    # breadth profiles
    prof = (c.groupby(["country_iso2", "country_name", "category"]).breadth
              .agg(median_breadth="median", mean_breadth="mean",
                   narrow_share=lambda s: float((s <= 5).mean()))
              .reset_index())
    prof.to_csv(DATA / "breadth_profile.csv", index=False)
    summary["breadth"] = {}
    for cat in ["Films", "TV"]:
        p = prof[prof.category == cat].sort_values("median_breadth")
        summary["breadth"][cat] = {
            "lowest_median": [(r.country_iso2, float(r.median_breadth))
                              for r in p.head(5).itertuples()],
            "ca": p[p.country_iso2 == "CA"].iloc[0].to_dict(),
            "us": p[p.country_iso2 == "US"].iloc[0].to_dict(),
        }
        for iso in ["ca", "us"]:
            summary["breadth"][cat][iso] = {
                k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                for k, v in summary["breadth"][cat][iso].items()}

    cond = conditional_overlap(c)
    cond.to_csv(DATA / "conditional_overlap.csv", index=False)
    summary["reweight"] = reweight_gap(c)
    summary["model"] = logistic_model(c)

    # language of chart slots via global Top 10 category
    g["lang"] = np.where(g.category.str.contains("Non-English"),
                         "Non-English", "English")
    lang = g.groupby("key").lang.agg(lambda s: s.mode().iloc[0])
    c["lang"] = c.key.map(lang)
    summary["language"] = {}
    for iso in ["CA", "US", "GB", "AU", "IS"]:
        for cat in ["Films", "TV"]:
            d = c[(c.country_iso2 == iso) & (c.category == cat)]
            known = d[d.lang.notna()]
            broad = known[known.breadth >= 20]
            summary["language"][f"{iso}_{cat}"] = {
                "coverage": float(len(known) / len(d)),
                "non_english_share_known": float((known.lang == "Non-English").mean()),
                "non_english_share_broad": float((broad.lang == "Non-English").mean()),
            }

    # most skewed titles
    cnt = pd.concat([
        c[c.country_iso2 == "CA"].groupby(["category", "show_title"]).size().rename("ca_weeks"),
        c[c.country_iso2 == "US"].groupby(["category", "show_title"]).size().rename("us_weeks"),
    ], axis=1).fillna(0).reset_index()
    cnt["diff"] = cnt.ca_weeks - cnt.us_weeks
    cnt.sort_values("diff", ascending=False).to_csv(DATA / "title_skew.csv", index=False)
    summary["ca_skew_top"] = cnt.sort_values("diff", ascending=False).head(10).values.tolist()
    summary["us_skew_top"] = cnt.sort_values("diff").head(10).values.tolist()

    # partner tables + explorer data (top 10 partners per country per cut)
    partner_rows, explorer = [], {}
    for label, (isos, mean, _, count, min_lists) in mats.items():
        for iso in isos:
            s = partners(isos, mean, count, iso, min_lists)
            explorer.setdefault(iso, {"name": names[iso]})[label] = [
                [k, names[k], round(float(v), 2)] for k, v in s.head(10).items()]
            if iso in ("CA", "US"):
                for rank, (k, v) in enumerate(s.items(), 1):
                    partner_rows.append({"cut": label, "base": iso, "rank": rank,
                                         "partner": k, "partner_name": names[k],
                                         "mean_overlap": float(v)})
    pd.DataFrame(partner_rows).to_csv(DATA / "ca_us_partners.csv", index=False)
    json.dump(explorer, open(DATA / "partner_top10.json", "w"), indent=1)

    # Ward clustering on film-chart distance (coverage-filtered countries)
    isos, mean, _, count, min_lists = mats["films"]
    keep = [i for i, iso in enumerate(isos)
            if iso != "RU"]
    sub_isos = [isos[i] for i in keep]
    dist = 10 - mean[np.ix_(keep, keep)]
    np.fill_diagonal(dist, 0)
    Z = linkage(squareform(dist, checks=False), method="ward")
    labels = fcluster(Z, t=8, criterion="maxclust")
    clusters = pd.DataFrame({"iso": sub_isos,
                             "name": [names[i] for i in sub_isos],
                             "film_cluster": labels})
    clusters.to_csv(DATA / "film_clusters.csv", index=False)
    summary["film_clusters"] = {
        str(k): sorted(v.iso) for k, v in clusters.groupby("film_cluster")}
    summary["ca_film_cluster"] = sorted(
        clusters[clusters.film_cluster
                 == clusters.loc[clusters.iso == "CA", "film_cluster"].iloc[0]].iso)
    summary["us_film_cluster"] = sorted(
        clusters[clusters.film_cluster
                 == clusters.loc[clusters.iso == "US", "film_cluster"].iloc[0]].iso)

    json.dump(summary, open(DATA / "summary.json", "w"), indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
