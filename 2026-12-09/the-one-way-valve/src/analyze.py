"""The One-Way Valve: baby-name flows between Canada and the United States.

Reads the trimmed aggregates in ../data (see fetch_data.py for provenance)
and writes every number quoted in the README to ../output, plus charts
to ../charts and the data payload for ../explorer.html.

Method notes
------------
* Names are matched on an accent/hyphen-stripped uppercase key, so
  EDOUARD (StatCan) and Edouard (SSA) are the same name. Spelling
  variants that differ in letters (Catherine/Katherine) stay distinct.
* Both sources suppress names given to fewer than 5 babies in a
  year/sex (Canada nationally, the US nationally and by state).
  Shares are computed over recorded babies. For ratio work a floor of
  2.5 pseudo-babies (half the suppression threshold) is added to each
  side so a suppressed name is treated as "somewhere under 5", not 0.
* The state embedding treats Canada as a 52nd place alongside the 50
  states and DC. Each place is a vector of name shares (boys and girls
  each weighted one half); distance is 1 - cosine similarity.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT, CHARTS = ROOT / "data", ROOT / "output", ROOT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

RED, BLUE, GREY, INK = "#c0392b", "#2471a3", "#95a5a6", "#1a1a2e"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.edgecolor": "#cccccc",
    "axes.labelcolor": INK, "text.color": INK, "xtick.color": "#555555",
    "ytick.color": "#555555", "figure.facecolor": "white",
})


def load(name):
    df = pd.read_csv(DATA / name)
    df["share"] = df["count"] / df.groupby(["year", "sex"])["count"].transform("sum")
    df["rank"] = df.groupby(["year", "sex"])["count"].rank(ascending=False, method="min")
    return df


ca = load("ca_names.csv.gz")
us = load("us_names.csv.gz")
ca = ca[ca.year.between(1991, 2024)]
us = us[us.year.between(1991, 2024)]
findings = []


def note(s):
    findings.append(s)
    print(s)


# ---------------------------------------------------------------- yearly
rows = []
for y in range(1991, 2025):
    a, b = ca[ca.year == y], us[us.year == y]
    j = a.merge(b, on=["sex", "key"], suffixes=("_ca", "_us"), how="outer")
    for c in ["count_ca", "count_us", "share_ca", "share_us"]:
        j[c] = j[c].fillna(0)
    # joint share vectors (each sex weighted 1/2)
    va, vb = j.share_ca / 2, j.share_us / 2
    cos = float((va * vb).sum() / np.sqrt((va ** 2).sum() * (vb ** 2).sum()))
    overlap = np.mean([
        len(set(a[(a.sex == s)].nlargest(100, "count").key)
            & set(b[(b.sex == s)].nlargest(100, "count").key))
        for s in "MF"])
    ratio = (j.share_ca + 2.5 / a["count"].sum()) / (j.share_us + 2.5 / b["count"].sum())
    row = {"year": y, "cosine": cos, "top100_overlap": overlap,
           "ca_babies": int(a["count"].sum()), "us_babies": int(b["count"].sum())}
    for thr in (3, 10, 30):
        row[f"ca_distinct_{thr}x"] = j.loc[ratio >= thr, "count_ca"].sum() / a["count"].sum()
        row[f"us_distinct_{thr}x"] = j.loc[ratio <= 1 / thr, "count_us"].sum() / b["count"].sum()
    for label, df in (("ca", a), ("us", b)):
        eff, top10 = [], []
        for s in "MF":
            x = df[df.sex == s]
            eff.append(1 / (x.share ** 2).sum())
            top10.append(x.nlargest(10, "count").share.sum())
        row[f"{label}_effective_names"] = float(np.mean(eff))
        row[f"{label}_top10_share"] = float(np.mean(top10))
    rows.append(row)
yearly = pd.DataFrame(rows)
yearly.to_csv(OUT / "yearly_metrics.csv", index=False)
r24 = yearly[yearly.year == 2024].iloc[0]
r91 = yearly[yearly.year == 1991].iloc[0]
note(f"2024 distinctive >=10x: CA {r24.ca_distinct_10x:.1%} of babies, "
     f"US {r24.us_distinct_10x:.1%}; >=30x: CA {r24.ca_distinct_30x:.1%}, "
     f"US {r24.us_distinct_30x:.2%}")
note(f"1991 distinctive >=10x: CA {r91.ca_distinct_10x:.1%}, US {r91.us_distinct_10x:.1%}")
note(f"cosine 1991 {r91.cosine:.3f} -> 2024 {r24.cosine:.3f}; "
     f"top-100 overlap 1991 {r91.top100_overlap:.0f} -> 2024 {r24.top100_overlap:.0f}")
note(f"effective names 2024: CA {r24.ca_effective_names:.0f}, US {r24.us_effective_names:.0f}; "
     f"top-10 share CA {r24.ca_top10_share:.1%}, US {r24.us_top10_share:.1%}")

# ------------------------------------------------------- distinctive 2024
a, b = ca[ca.year == 2024], us[us.year == 2024]
j = a.merge(b, on=["sex", "key"], suffixes=("_ca", "_us"), how="outer")
for c in ["count_ca", "count_us", "share_ca", "share_us"]:
    j[c] = j[c].fillna(0)
j["name"] = j.name_ca.fillna(j.name_us).str.title()
j["ratio_ca_us"] = ((j.share_ca + 2.5 / a["count"].sum())
                    / (j.share_us + 2.5 / b["count"].sum()))
ca_dist = (j[j.count_ca >= 100].nlargest(30, "ratio_ca_us")
           [["sex", "name", "count_ca", "count_us", "share_ca", "share_us", "ratio_ca_us"]])
ca_dist.to_csv(OUT / "distinctive_canada_2024.csv", index=False)
us_dist = (j[j.count_us >= 1000].nsmallest(30, "ratio_ca_us")
           [["sex", "name", "count_ca", "count_us", "share_ca", "share_us", "ratio_ca_us"]])
us_dist = us_dist.assign(ratio_us_ca=1 / us_dist.ratio_ca_us)
us_dist.to_csv(OUT / "distinctive_us_2024.csv", index=False)
note("most Canadian names 2024: " + ", ".join(
    f"{r.name} ({int(r.count_ca)} CA vs {int(r.count_us)} US)" for r in ca_dist.head(6).itertuples()))
note("most American names 2024: " + ", ".join(
    f"{r.name} ({int(r.count_us)} US vs {int(r.count_ca)} CA)" for r in us_dist.head(6).itertuples()))

# names in one top-200 but not the other
for s, word in (("M", "boys"), ("F", "girls")):
    ta = a[a.sex == s].nlargest(200, "count")
    tb = b[b.sex == s].nlargest(200, "count")
    note(f"CA top-200 {word} not in US top-200: "
         + ", ".join(ta[~ta.key.isin(tb.key)].name.str.title()))
    note(f"US top-200 {word} not in CA top-200: "
         + ", ".join(tb[~tb.key.isin(ta.key)].name.str.title()))

# ---------------------------------------------------------------- lead-lag
def name_stats(df):
    out = {}
    for (sex, key), x in df.groupby(["sex", "key"]):
        if x["rank"].min() <= 100:
            out[(sex, key)] = {
                "first100": x.loc[x["rank"] <= 100, "year"].min(),
                "peak_year": x.loc[x.share.idxmax(), "year"],
                "peak_share": x.share.max()}
    return pd.DataFrame.from_dict(out, orient="index")


ll = name_stats(ca).join(name_stats(us), lsuffix="_ca", rsuffix="_us", how="inner")
ll = ll.reset_index().rename(columns={"level_0": "sex", "level_1": "key"})
ll["lag"] = ll.first100_ca - ll.first100_us
ll["taste"] = np.log(ll.peak_share_ca / ll.peak_share_us)
ll.to_csv(OUT / "lead_lag_all.csv", index=False)
rising = ll[ll.first100_ca.between(1995, 2015) & ll.first100_us.between(1995, 2015)].copy()
rising.to_csv(OUT / "lead_lag_rising.csv", index=False)
note(f"rising names (first top-100 in both, 1995-2015): n={len(rising)}, "
     f"median lag {rising.lag.median():.0f} yr, mean {rising.lag.mean():+.2f}, "
     f"CA first {(rising.lag < 0).mean():.0%}, same year {(rising.lag == 0).mean():.0%}, "
     f"US first {(rising.lag > 0).mean():.0%}")
note(f"lag vs taste (log peak-share ratio) correlation: {rising.lag.corr(rising.taste):.2f}")
for lo, hi, lab in ((-9, -0.3, "US-loved"), (-0.3, 0.3, "even"), (0.3, 9, "CA-loved")):
    k = rising[rising.taste.between(lo, hi)]
    note(f"  {lab} names: n={len(k)}, mean lag {k.lag.mean():+.1f} yr (negative = Canada first)")
note("Canada-first examples: " + ", ".join(
    f"{r.key.title()} ({int(r.first100_ca)} vs {int(r.first100_us)})"
    for r in rising.nsmallest(8, "lag").itertuples()))
note("US-first examples: " + ", ".join(
    f"{r.key.title()} ({int(r.first100_us)} vs {int(r.first100_ca)})"
    for r in rising.nlargest(8, "lag").itertuples()))

# ------------------------------------------------------- gap -> catch-up
def panel(df, label):
    return df.pivot_table(index=["sex", "key"], columns="year", values="share").add_prefix(label)


P = panel(ca, "ca").join(panel(us, "us"), how="outer").fillna(0)
for horizon in (5, 10):
    frames = []
    for t in range(1995, 2025 - horizon):
        d = pd.DataFrame({"ca": P[f"ca{t}"], "us": P[f"us{t}"],
                          "ca_f": P[f"ca{t + horizon}"], "us_f": P[f"us{t + horizon}"]})
        d = d[(d.ca > 0.0002) | (d.us > 0.0002)]
        d["gap"] = np.log((d.ca + 1e-5) / (d.us + 1e-5))
        d["us_growth"] = np.log((d.us_f + 1e-5) / (d.us + 1e-5))
        d["ca_growth"] = np.log((d.ca_f + 1e-5) / (d.ca + 1e-5))
        frames.append(d)
    d = pd.concat(frames)
    d["quintile"] = pd.qcut(d.gap, 5, labels=False)
    q = d.groupby("quintile")[["gap", "us_growth", "ca_growth"]].mean()
    q.to_csv(OUT / f"gap_catchup_{horizon}y.csv")
    note(f"gap -> {horizon}y growth corr: US {d.gap.corr(d.us_growth):.3f}, "
         f"CA {(-d.gap).corr(d.ca_growth):.3f} (n={len(d)} name-years)")

# ------------------------------------------------------------- state space
states = pd.read_csv(DATA / "us_states_selected.csv.gz")


def place_matrix(year):
    places = {}
    for state, x in states[states.year == year].groupby("state"):
        v = x.copy()
        v["share"] = v["count"] / v.groupby("sex")["count"].transform("sum") / 2
        places[state] = v.set_index(["sex", "key"]).share
    x = ca[ca.year == year].copy()
    x["share"] = x["count"] / x.groupby("sex")["count"].transform("sum") / 2
    places["CAN"] = x.set_index(["sex", "key"]).share
    idx = sorted(set().union(*[p.index for p in places.values()]))
    return pd.DataFrame({k: p.reindex(idx).fillna(0) for k, p in places.items()})


def distances(M):
    A = M.values
    norms = np.sqrt((A ** 2).sum(0))
    cos = (A.T @ A) / np.outer(norms, norms)
    return pd.DataFrame(1 - cos, index=M.columns, columns=M.columns)


trend = []
for year in (1995, 2005, 2015, 2024):
    D = distances(place_matrix(year))
    nn = {c: D[c].drop(c).min() for c in D.columns}
    nearest = D["CAN"].drop("CAN").sort_values()
    rank_iso = sorted(nn, key=nn.get, reverse=True).index("CAN") + 1
    trend.append({"year": year, "can_nn_dist": nn["CAN"],
                  "median_state_nn": float(np.median([v for k, v in nn.items() if k != "CAN"])),
                  "can_nearest": nearest.index[0], "can_isolation_rank": rank_iso,
                  "can_median_dist": float(nearest.median())})
    if year == 2024:
        D.round(4).to_csv(OUT / "place_distances_2024.csv")
        nearest.rename("distance").to_csv(OUT / "canada_distance_to_states_2024.csv")
        nn_table = pd.DataFrame({
            "nearest": {c: D[c].drop(c).idxmin() for c in D.columns},
            "nn_dist": nn,
            "median_dist": {c: D[c].drop(c).median() for c in D.columns},
        }).sort_values("nn_dist", ascending=False)
        nn_table.to_csv(OUT / "place_isolation_2024.csv")
        note("Canada nearest places 2024: " + ", ".join(
            f"{k} {v:.3f}" for k, v in nearest.head(8).items()))
        note("Canada farthest: " + ", ".join(
            f"{k} {v:.3f}" for k, v in nearest.tail(5).items()))
trend = pd.DataFrame(trend)
trend.to_csv(OUT / "canada_isolation_trend.csv", index=False)
for r in trend.itertuples():
    note(f"{r.year}: Canada NN dist {r.can_nn_dist:.3f} ({r.can_nearest}) vs median state "
         f"{r.median_state_nn:.3f}; isolation rank {r.can_isolation_rank}/52")

# classical MDS on 2024 distances for the map-like scatter
D = distances(place_matrix(2024))
n = len(D)
H = np.eye(n) - np.ones((n, n)) / n
evals, evecs = np.linalg.eigh(-0.5 * H @ (D.values ** 2) @ H)
order = np.argsort(evals)[::-1]
coords = evecs[:, order[:2]] * np.sqrt(np.maximum(evals[order[:2]], 0))
mds = pd.DataFrame(coords, index=D.index, columns=["x", "y"])
mds.to_csv(OUT / "mds_2024.csv")

# ------------------------------------------------- endings / neutrality
for label, df in (("CA", ca), ("US", us)):
    for y in (1991, 2024):
        x = df[(df.year == y) & (df.sex == "F")]
        note(f"{label} {y} girls: -ie {x[x.key.str.endswith('IE')].share.sum():.1%}, "
             f"-y {x[x.key.str.endswith('Y')].share.sum():.1%}, "
             f"-e {x[x.key.str.endswith('E')].share.sum():.1%}, "
             f"mean length {(x.key.str.len() * x.share).sum():.2f}")
        m = df[(df.year == y) & (df.sex == "M")]
        note(f"{label} {y} boys: -son {m[m.key.str.endswith('SON')].share.sum():.1%}, "
             f"mean length {(m.key.str.len() * m.share).sum():.2f}")

for label, df in (("CA", ca), ("US", us)):
    thr = 30 if label == "CA" else 300
    for y in (1991, 2024):
        x = df[df.year == y]
        p = x.pivot_table(index="key", columns="sex", values="count", aggfunc="sum").fillna(0)
        p["tot"] = p.M + p.F
        p["minor"] = p[["M", "F"]].min(axis=1) / p.tot
        neutral = p[(p.tot >= thr) & (p.minor >= 0.1)].tot.sum() / x["count"].sum()
        note(f"{label} {y}: {neutral:.1%} of babies got a name used at least "
             f"10% for the other sex")

# Michael anchor
for label, df in (("CA", ca), ("US", us)):
    x = df[(df.key == "MICHAEL") & (df.sex == "M")].set_index("year")
    note(f"Michael {label}: " + ", ".join(
        f"{y} {x.loc[y, 'share']:.2%} (rank {int(x.loc[y, 'rank'])})"
        for y in (1991, 2000, 2010, 2024)))

# ------------------------------------------------------------------ charts
def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=200)
    plt.close(fig)


fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(yearly.year, yearly.ca_distinct_10x * 100, color=RED, lw=2.5,
        label="Canadian babies, name 10x+ more popular in Canada")
ax.plot(yearly.year, yearly.us_distinct_10x * 100, color=BLUE, lw=2.5,
        label="US babies, name 10x+ more popular in the US")
ax.plot(yearly.year, yearly.ca_distinct_30x * 100, color=RED, lw=1.5, ls="--",
        label="Canadian babies, 30x+")
ax.plot(yearly.year, yearly.us_distinct_30x * 100, color=BLUE, lw=1.5, ls="--",
        label="US babies, 30x+")
ax.set_ylabel("% of babies")
ax.set_title("The one-way valve: distinctive names are a Canadian phenomenon",
             fontsize=13, weight="bold", loc="left")
ax.legend(frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "distinctive_asymmetry.png")

fig, ax = plt.subplots(figsize=(9, 6))
for place, r in mds.iterrows():
    if place == "CAN":
        ax.scatter(r.x, r.y, s=220, color=RED, zorder=5, edgecolor="white")
        ax.annotate("CANADA", (r.x, r.y), fontsize=12, weight="bold",
                    color=RED, xytext=(8, 8), textcoords="offset points")
    else:
        ax.scatter(r.x, r.y, s=45, color=BLUE, alpha=0.75)
        ax.annotate(place, (r.x, r.y), fontsize=8, color="#333333",
                    xytext=(4, 3), textcoords="offset points")
ax.set_title("Name space, 2024: Canada among the states (MDS of cosine distance)",
             fontsize=13, weight="bold", loc="left")
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
save(fig, "name_space_mds.png")

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
axes[0].hist(rising.lag, bins=np.arange(-13.5, 15.5, 1), color=BLUE, alpha=0.85)
axes[0].axvline(0, color=INK, lw=1)
axes[0].set_xlabel("years Canada reached top-100 after the US (negative = Canada first)")
axes[0].set_ylabel("rising names")
axes[0].set_title("Lead-lag is centred on zero", weight="bold", loc="left")
axes[1].scatter(rising.taste, rising.lag, s=28, color=RED, alpha=0.7)
axes[1].axhline(0, color=GREY, lw=1); axes[1].axvline(0, color=GREY, lw=1)
axes[1].set_xlabel("log peak-share ratio, Canada / US")
axes[1].set_ylabel("lag (years)")
axes[1].set_title("Whoever loves a name more, adopts it first", weight="bold", loc="left")
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
save(fig, "lead_lag.png")

fig, axes = plt.subplots(2, 3, figsize=(11, 6), sharex=True)
for ax, key in zip(axes.flat, ["LIAM", "CHARLOTTE", "LEO", "MATEO", "CAMILA", "MUHAMMAD"]):
    for df, color, lab in ((ca, RED, "Canada"), (us, BLUE, "US")):
        x = df[df.key == key].groupby("year").share.max() * 100
        ax.plot(x.index, x.values, color=color, lw=2, label=lab)
    ax.set_title(key.title(), weight="bold", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
axes[0, 0].legend(frameon=False, fontsize=9)
fig.suptitle("Share of babies given the name (%)", fontsize=13, weight="bold", x=0.02, ha="left")
save(fig, "name_trajectories.png")

fig, ax1 = plt.subplots(figsize=(9, 4.5))
ax1.plot(yearly.year, yearly.cosine, color=INK, lw=2.5, label="cosine similarity")
ax1.set_ylabel("cosine similarity of name distributions")
ax1.set_ylim(0.8, 0.95)
ax2 = ax1.twinx()
ax2.plot(yearly.year, yearly.top100_overlap, color=GREY, lw=2, ls="--",
         label="shared names in top 100 (avg of sexes)")
ax2.set_ylabel("shared top-100 names")
ax2.set_ylim(55, 85)
ax1.set_title("The shared pool never converged or diverged: it just stayed shared",
              fontsize=13, weight="bold", loc="left")
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, frameon=False, fontsize=9, loc="lower left")
save(fig, "similarity_flat.png")

# ------------------------------------------------------------- explorer data
top_keys = (pd.concat([ca[ca.year == 2024].nlargest(400, "count"),
                       us[us.year == 2024].nlargest(400, "count")])
            .drop_duplicates(["sex", "key"])[["sex", "key"]])
payload = {}
for sex, key in top_keys.itertuples(index=False):
    entry = {"sex": sex}
    for label, df in (("ca", ca), ("us", us)):
        x = df[(df.sex == sex) & (df.key == key)].set_index("year").share
        entry[label] = [round(float(x.get(y, 0)) * 100, 4) for y in range(1991, 2025)]
    payload[key.title()] = entry
(OUT / "explorer_data.json").write_text(json.dumps(
    {"years": list(range(1991, 2025)), "names": payload}))
note(f"explorer payload: {len(payload)} names")

(ROOT / "findings.txt").write_text("\n".join(findings) + "\n")
print("\nwrote", len(findings), "findings")
