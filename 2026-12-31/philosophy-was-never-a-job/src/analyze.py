"""Philosophy Was Never a Job — career structure of 49,542 philosophers.

Questions:
1. When was "philosopher" a standalone identity vs one tag among several?
2. What were the day jobs, era by era?
3. Does fame track mobility (birthplace -> deathplace distance)?
4. Which second trades predict fame, controlling for era and mobility?

Fame proxy: Wikidata sitelink count (number of Wikipedia language editions).
It measures global encyclopedic footprint, not quality or citations.
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA, CHARTS = ROOT / "data" / "raw", ROOT / "data", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
LABELS = json.load(open(DATA / "labels.json"))
PHIL = "Q4964182"
INK, ACCENT, MUTED = "#1a1a2e", "#b03a2e", "#8a8d93"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK, "figure.dpi": 150})


def year_of(s):
    m = re.match(r"(-?\d+)-", str(s))
    return int(m.group(1)) if m else np.nan


def point_of(s):
    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", str(s))
    return (float(m.group(1)), float(m.group(2))) if m else (np.nan, np.nan)


def haversine_km(lon1, lat1, lon2, lat2):
    p = np.radians
    a = (np.sin(p(lat2 - lat1) / 2) ** 2
         + np.cos(p(lat1)) * np.cos(p(lat2)) * np.sin(p(lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def ols(X, y):
    """Coefficients, standard errors, R^2 via numpy."""
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - X.shape[1]
    sigma2 = resid @ resid / dof
    se = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - resid @ resid / ((y - y.mean()) ** 2).sum()
    return beta, se, r2


def build_panel():
    core = pd.read_csv(RAW / "core.csv")
    occ = pd.read_csv(RAW / "occ.csv")
    coords = pd.read_csv(RAW / "coords.csv")
    for d in (core, occ, coords):
        d["qid"] = d.item.str.split("/").str[-1]
    core["byear"] = core.birth.map(year_of)
    core["dyear"] = core.death.map(year_of)
    g = core.groupby("qid").agg(
        byear=("byear", "first"), dyear=("dyear", "first"),
        sitelinks=("sitelinks", "first"), gender=("gender", "first")).reset_index()
    g["female"] = g.gender.str.endswith("Q6581072").fillna(False)
    coords = coords.groupby("qid").first().reset_index()
    coords[["blon", "blat"]] = coords.bcoord.map(point_of).tolist()
    coords[["dlon", "dlat"]] = coords.dcoord.map(point_of).tolist()
    g = g.merge(coords[["qid", "blon", "blat", "dlon", "dlat"]],
                on="qid", how="left")
    g["dist_km"] = haversine_km(g.blon, g.blat, g.dlon, g.dlat)
    occ["oq"] = occ.occ.str.split("/").str[-1]
    occ = occ.drop_duplicates(["qid", "oq"])
    g = g.join(occ.groupby("qid").oq.nunique().rename("n_occ"), on="qid")
    g["only_phil"] = g.n_occ == 1
    g["century"] = np.floor(g.byear / 100) * 100
    return g, occ


def era_of(byear):
    return pd.cut(byear, [-9999, 499, 1499, 1799, 1899, 2100],
                  labels=["Ancient\n(pre-500)", "Medieval\n(500-1499)",
                          "Early modern\n(1500-1799)", "1800s", "1900s+"])


def main():
    g, occ = build_panel()
    res = {"n_philosophers": int(len(g)),
           "n_birth_year_known": int(g.byear.notna().sum()),
           "n_deceased_with_distance": int((g.dyear.notna() & g.dist_km.notna()).sum())}

    # --- 1. Only-philosopher share by century, all vs notable ---------------
    dated = g[g.byear.between(-600, 1999)]
    by_cent = dated.groupby("century").agg(
        n=("qid", "count"), only_all=("only_phil", "mean"))
    notable = dated[dated.sitelinks >= 10]
    by_cent["only_notable"] = notable.groupby("century").only_phil.mean()
    by_cent["n_notable"] = notable.groupby("century").size()
    by_cent.to_csv(DATA / "only_philosopher_by_century.csv")
    res["only_notable_400s_bce"] = float(by_cent.loc[-400, "only_notable"])
    res["only_notable_1700s"] = float(by_cent.loc[1700, "only_notable"])
    res["only_notable_1900s"] = float(by_cent.loc[1900, "only_notable"])
    res["only_all_1900s"] = float(by_cent.loc[1900, "only_all"])
    post1700_notable = notable[notable.byear >= 1700]
    res["share_notable_post1700_with_second_trade"] = float(
        1 - post1700_notable.only_phil.mean())
    res["n_notable_post1700"] = int(len(post1700_notable))

    fig, ax = plt.subplots(figsize=(9, 4.6))
    plot = by_cent[by_cent.n_notable >= 20]
    ax.plot(plot.index + 50, plot.only_notable * 100, color=ACCENT, lw=2.4,
            marker="o", ms=4, label="Notable (10+ language editions)")
    ax.plot(plot.index + 50, plot.only_all * 100, color=MUTED, lw=1.6,
            ls="--", label="All recorded philosophers")
    ax.set_ylabel("% whose only recorded occupation\nis 'philosopher'")
    ax.set_xlabel("Birth century")
    ax.set_title("The pure philosopher died with antiquity", fontsize=13,
                 fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(CHARTS / "only_philosopher.png"); plt.close(fig)

    # --- 2. Day-job composition by era (notable only) -----------------------
    trades = ["university teacher", "writer", "theologian", "politician",
              "mathematician", "poet", "journalist", "physician", "jurist",
              "historian"]
    label_to_qid = {v: k for k, v in LABELS.items()}
    occ_n = occ[occ.qid.isin(set(notable.qid))].copy()
    occ_n["era"] = era_of(occ_n.qid.map(notable.set_index("qid").byear))
    comp = {}
    for t in trades:
        q = label_to_qid.get(t)
        holders = set(occ_n[occ_n.oq == q].qid)
        comp[t] = notable.assign(era=era_of(notable.byear)).groupby(
            "era", observed=True).qid.apply(
            lambda s: s.isin(holders).mean() * 100)
    comp = pd.DataFrame(comp)
    comp.to_csv(DATA / "day_jobs_by_era.csv")
    res["day_jobs_by_era_pct"] = {t: {str(k): round(float(v), 1)
                                      for k, v in comp[t].items()} for t in trades}

    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = np.arange(len(comp))
    for t in trades:
        ax.plot(x, comp[t], marker="o", ms=4, lw=2 if t in
                ("theologian", "university teacher", "writer") else 1.2,
                label=t)
    ax.set_xticks(x, comp.index, fontsize=9)
    ax.set_ylabel("% of notable philosophers\nin era holding the trade")
    ax.set_title("Every era paid its philosophers through a different trade",
                 fontsize=13, fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=8.5, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(CHARTS / "day_jobs.png"); plt.close(fig)

    # --- 3. Mobility premium within era --------------------------------------
    dead = g[g.dyear.notna() & g.dist_km.notna() & g.byear.notna()].copy()
    dead["era"] = pd.cut(dead.byear, [-9999, 1699, 1849, 1949, 2100],
                         labels=["pre-1700", "1700-1849", "1850-1949", "1950+"])
    dead["top_decile"] = dead.groupby("era", observed=True).sitelinks.transform(
        lambda s: s >= s.quantile(0.9))
    mob = dead.groupby(["era", "top_decile"], observed=True).agg(
        n=("qid", "count"), med_km=("dist_km", "median"),
        gt500=("dist_km", lambda s: (s > 500).mean() * 100)).reset_index()
    mob.to_csv(DATA / "mobility_by_era.csv", index=False)
    res["mobility"] = mob.round(1).to_dict("records")
    res["share_died_gt500km_all"] = float((dead.dist_km > 500).mean())

    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=False)
    eras = ["pre-1700", "1700-1849", "1850-1949", "1950+"]
    for ax, col, title in [(axes[0], "med_km", "Median km, birthplace to deathplace"),
                           (axes[1], "gt500", "% who died 500+ km from birthplace")]:
        for flag, color, lab in [(False, MUTED, "Bottom 90% by fame"),
                                 (True, ACCENT, "Top decile by fame")]:
            s = mob[mob.top_decile == flag].set_index("era").loc[eras, col]
            ax.plot(eras, s, marker="o", color=color, lw=2.2, label=lab)
        ax.set_title(title, fontsize=10.5, fontweight="bold", loc="left")
        ax.tick_params(axis="x", rotation=20, labelsize=9)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle("In every era, the famous died farther from home",
                 fontsize=13, fontweight="bold", x=0.02, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(CHARTS / "mobility.png"); plt.close(fig)

    # --- 4. Fame model: which second trades pay? ------------------------------
    model_trades = ["university teacher", "writer", "theologian", "politician",
                    "mathematician", "poet", "journalist", "physician",
                    "jurist", "historian", "sociologist", "psychologist",
                    "economist", "translator", "teacher"]
    d = dead[dead.byear.between(-600, 1949)].copy()
    occ_sets = occ.groupby("qid").oq.apply(set)
    feats, names = [], []
    for t in model_trades:
        q = label_to_qid.get(t)
        feats.append(d.qid.map(lambda x: q in occ_sets.get(x, set())).astype(float))
        names.append(t)
    X = np.column_stack(feats + [
        np.log1p(d.dist_km), d.n_occ.astype(float), d.female.astype(float),
        (d.byear / 100).astype(float), np.ones(len(d))])
    names += ["log distance moved", "n occupations", "female",
              "birth century", "const"]
    y = np.log(d.sitelinks.clip(lower=1)).values
    beta, se, r2 = ols(X, y)
    coefs = pd.DataFrame({"term": names, "coef": beta, "se": se})
    coefs["t"] = coefs.coef / coefs.se
    coefs = coefs.sort_values("coef", ascending=False)
    coefs.to_csv(DATA / "fame_model.csv", index=False)
    res["fame_model"] = {"n": int(len(d)), "r2": round(float(r2), 3),
                         "terms": coefs.round(3).to_dict("records")}

    plot = coefs[~coefs.term.isin(["const", "birth century"])].iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    colors = [ACCENT if c > 0 else MUTED for c in plot.coef]
    ax.barh(plot.term, plot.coef, xerr=1.96 * plot.se, color=colors,
            error_kw={"ecolor": INK, "lw": 0.9}, height=0.62)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel("Association with log language editions (OLS, era-trended, "
                  "deceased philosophers born before 1950)")
    ax.set_title("Politics and poetry out-earn the lecture hall",
                 fontsize=13, fontweight="bold", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(CHARTS / "fame_model.png"); plt.close(fig)

    # --- 5. Top 30 table + gender trend ---------------------------------------
    top = g.nlargest(30, "sitelinks").copy()
    top["name"] = top.qid.map(LABELS)
    top["trades"] = top.qid.map(lambda x: ", ".join(
        LABELS.get(q, q) for q in occ_sets.get(x, set()) if q != PHIL))
    top[["name", "byear", "dyear", "sitelinks", "dist_km", "trades"]].to_csv(
        DATA / "top30.csv", index=False)
    res["top30"] = top[["name", "byear", "sitelinks", "dist_km", "trades"]].round(
        {"dist_km": 0}).to_dict("records")

    women = dated[dated.byear.between(1700, 1999)].groupby("century").agg(
        n=("qid", "count"), female_share=("female", "mean"))
    res["women_share_by_century"] = {
        str(int(k)): round(float(v), 3) for k, v in women.female_share.items()}

    panel_out = g.drop(columns=["gender"])
    panel_out.to_csv(DATA / "panel.csv.gz", index=False, compression="gzip")
    json.dump(res, open(ROOT / "results.json", "w"), indent=2, default=str)
    print(json.dumps({k: v for k, v in res.items()
                      if k not in ("top30", "fame_model", "mobility",
                                   "day_jobs_by_era_pct")}, indent=2, default=str))
    print("\nMobility:\n", mob.round(1).to_string(index=False))
    print("\nDay jobs (% of notable in era):\n", comp.round(1).to_string())
    print("\nFame model R2=%.3f n=%d\n" % (r2, len(d)), coefs.round(3).to_string(index=False))
    print("\nTop 15:\n", top[["name", "byear", "sitelinks", "dist_km", "trades"]]
          .head(15).to_string(index=False))


if __name__ == "__main__":
    main()
