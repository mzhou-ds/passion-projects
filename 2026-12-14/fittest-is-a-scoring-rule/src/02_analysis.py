"""Re-score every CrossFit Games title (2011-2026, points era) under
alternative scoring rules; leave-one-event-out; slate bootstrap; curve sweep."""
import json, re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(7)

a = pd.read_csv(ROOT/"data/athletes.csv", dtype={"competitor_id": str})
s = pd.read_csv(ROOT/"data/event_scores.csv", dtype={"competitor_id": str})
for c in ["rank", "points"]:
    s[c] = pd.to_numeric(s[c], errors="coerce")
a["overall_rank"] = pd.to_numeric(a["overall_rank"], errors="coerce")
a["overall_score"] = pd.to_numeric(a["overall_score"], errors="coerce")

s = s[s.year >= 2011].copy()
# 2020: ordinals 1-8 are the online stage 1; only the in-person final
# (ordinals 9-20) counted toward the title (verified: points sum = overall).
s = s[~((s.year == 2020) & (s.ordinal <= 8))]
# complete athletes: a rank in every event (finalists in cut years)
cnt = s.groupby(["year", "division", "competitor_id"])["rank"].agg(["size", "count"]).reset_index()
complete = cnt[cnt["size"] == cnt["count"]]
s = s.merge(complete[["year", "division", "competitor_id"]],
            on=["year", "division", "competitor_id"])

SYSTEMS = {  # name -> (score fn on rank array, higher_is_better)
    "official_points": None,  # handled from points pivot
    "rank_sum": (lambda r: -r.sum(axis=1), True),
    "median_rank": (lambda r: -np.median(r, axis=1), True),
    "geometric_mean_rank": (lambda r: -np.exp(np.log(r).mean(axis=1)), True),
    "event_wins": (lambda r: (r == 1).sum(axis=1) * 1000 - r.sum(axis=1), True),
    "top5_finishes": (lambda r: (r <= 5).sum(axis=1) * 1000 - r.sum(axis=1), True),
    "drop_worst_event": (lambda r: -np.sort(r, axis=1)[:, :-1].sum(axis=1), True),
    "drop_best_and_worst": (lambda r: -np.sort(r, axis=1)[:, 1:-1].sum(axis=1), True),
    "flat_curve_k02": (lambda r: np.exp(-0.02 * (r - 1)).sum(axis=1), True),
    "steep_curve_k12": (lambda r: np.exp(-0.12 * (r - 1)).sum(axis=1), True),
    "winner_take_most_k25": (lambda r: np.exp(-0.25 * (r - 1)).sum(axis=1), True),
}

rows, margins = [], []
for (year, div), sub in s.groupby(["year", "division"]):
    rp = sub.pivot_table(index="name", columns="ordinal", values="rank", aggfunc="first")
    pp = sub.pivot_table(index="name", columns="ordinal", values="points", aggfunc="first")
    names, R, P = list(rp.index), rp.values, pp.values
    official = a[(a.year == year) & (a.division == div) & (a.overall_rank == 1)].iloc[0]
    champ = official["name"]
    ci = names.index(champ)
    scores = {"official_points": P.sum(axis=1)}
    for name, spec in SYSTEMS.items():
        if spec:
            scores[name] = spec[0](R)
    winners = {k: names[int(np.argmax(v))] for k, v in scores.items()}
    # podium overlap vs official top-3 (complete athletes only)
    off_top3 = [names[i] for i in np.argsort(-scores["official_points"])[:3]]
    podium_same = {k: len(set(off_top3) & {names[i] for i in np.argsort(-v)[:3]})
                   for k, v in scores.items()}
    # leave-one-event-out on official points
    loeo_flips = [names[int(np.argmax(np.delete(P, j, axis=1).sum(axis=1)))]
                  for j in range(P.shape[1])]
    loeo_flip_winners = [w for w in loeo_flips if w != champ]
    # slate bootstrap: resample events with replacement, same slate size
    B = 4000
    idx = rng.integers(0, P.shape[1], size=(B, P.shape[1]))
    boot_totals = P[:, idx].sum(axis=2)          # athletes x B
    boot_win_share = float((boot_totals.argmax(axis=0) == ci).mean())
    # scoring-curve sweep: points = exp(-k*(rank-1)), k in [0.005, 0.30]
    ks = np.linspace(0.005, 0.30, 120)
    k_wins = [names[int(np.argmax(np.exp(-k * (R - 1)).sum(axis=1)))] == champ for k in ks]
    # champion profile + margin decomposition vs runner-up
    order = np.argsort(-scores["official_points"])
    ru = order[1]
    diff = P[ci] - P[ru]
    rows.append({
        "year": year, "division": div, "champion": champ, "runner_up": names[ru],
        "n_complete": len(names), "n_events": P.shape[1],
        "margin_points": float(scores["official_points"][ci] - scores["official_points"][ru]),
        "champ_event_wins": int((R[ci] == 1).sum()),
        "most_wins_in_field": int((R == 1).sum(axis=1).max()),
        "champ_worst_rank": int(R[ci].max()), "champ_median_rank": float(np.median(R[ci])),
        "champ_rank_sum": int(R[ci].sum()), "best_rank_sum": int(R.sum(axis=1).min()),
        "loeo_flips": len(loeo_flip_winners), "loeo_flip_winners": "; ".join(sorted(set(loeo_flip_winners))),
        "bootstrap_win_share": boot_win_share,
        "curve_sweep_win_share": float(np.mean(k_wins)),
        **{f"winner_{k}": v for k, v in winners.items()},
        **{f"podium_overlap_{k}": v for k, v in podium_same.items()},
    })
    for j in range(P.shape[1]):
        margins.append({"year": year, "division": div, "ordinal": int(rp.columns[j]),
                        "champ_rank": int(R[ci, j]), "ru_rank": int(R[ru, j]),
                        "points_diff": float(diff[j])})

titles = pd.DataFrame(rows)
titles.to_csv(ROOT/"data/titles_rescored.csv", index=False)
pd.DataFrame(margins).to_csv(ROOT/"data/margin_by_event.csv", index=False)

# canonical points table: 2022 (40-athlete field, all events full weight-ish)
canon = (s[(s.year == 2022) & (s.division == "Men") & (s.ordinal == 1)]
         .sort_values("rank")[["rank", "points"]])
canon.to_csv(ROOT/"data/points_table_2022.csv", index=False)

# champion body profile vs field (parse height/weight, 2011+)
def parse_h(x):
    if not isinstance(x, str): return np.nan
    m = re.match(r"([\d.]+)\s*(in|cm)", x)
    if not m: return np.nan
    v = float(m.group(1)); return v if m.group(2) == "in" else v / 2.54
def parse_w(x):
    if not isinstance(x, str): return np.nan
    m = re.match(r"([\d.]+)\s*(lb|kg)", x)
    if not m: return np.nan
    v = float(m.group(1)); return v if m.group(2) == "lb" else v * 2.20462
a["height_in"] = a["height"].map(parse_h); a["weight_lb"] = a["weight"].map(parse_w)
body = {}
for div in ["Men", "Women"]:
    sub = a[(a.year >= 2011) & (a.division == div)]
    for label, grp in [("champions", sub[sub.overall_rank == 1]),
                       ("top10", sub[sub.overall_rank <= 10]),
                       ("field", sub)]:
        body[f"{div}_{label}"] = {
            "n": int(len(grp)), "age": float(grp.age.median()),
            "height_in": float(grp.height_in.median()), "weight_lb": float(grp.weight_lb.median())}

summary = {
    "n_titles": int(len(titles)),
    "flip_counts": {k: int((titles[f"winner_{k}"] != titles.champion).sum())
                    for k in SYSTEMS if k != "official_points"},
    "podium_overlap_mean": {k: float(titles[f"podium_overlap_{k}"].mean())
                            for k in SYSTEMS if k != "official_points"},
    "champ_most_wins_share": float((titles.champ_event_wins == titles.most_wins_in_field).mean()),
    "champ_zero_or_one_win": int((titles.champ_event_wins <= 1).sum()),
    "champ_median_wins": float(titles.champ_event_wins.median()),
    "champ_median_worst_rank": float(titles.champ_worst_rank.median()),
    "loeo_titles_with_flip": int((titles.loeo_flips > 0).sum()),
    "loeo_total_flips": int(titles.loeo_flips.sum()),
    "loeo_total_events": int(titles.n_events.sum()),
    "bootstrap_median": float(titles.bootstrap_win_share.median()),
    "bootstrap_min": titles.loc[titles.bootstrap_win_share.idxmin(),
                                ["year", "division", "champion", "bootstrap_win_share"]].to_dict(),
    "curve_sweep_median": float(titles.curve_sweep_win_share.median()),
    "margin_median": float(titles.margin_points.median()),
    "body": body,
}
(ROOT/"data/summary.json").write_text(json.dumps(summary, indent=1, default=str))
print(json.dumps(summary, indent=1, default=str))
print(titles[["year", "division", "champion", "margin_points", "champ_event_wins",
              "champ_worst_rank", "loeo_flips", "bootstrap_win_share",
              "curve_sweep_win_share"]].to_string(index=False))
