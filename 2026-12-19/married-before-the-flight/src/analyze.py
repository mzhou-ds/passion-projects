"""Married Before the Flight: where Asian-American endogamy is actually formed.

Couples = householder (RELSHIPP 20) + spouse (21 opposite-sex, 23 same-sex)
in ACS 2024 1-year PUMS. Each married person becomes an "ego" row (both
spouses appear), weighted by the partner record's person weight (PWGTP),
so shares read as shares of married people.

Ethnicity = first reported ancestry (ANC1P), which is finer than race:
Chinese, Filipino, Vietnamese etc. are separate codes. The standard
intermarriage statistic (Pew) uses broad race, so a Chinese-Filipino
marriage counts as "same race" there and as cross-ethnic here.

Key split for the foreign-born: year of most recent marriage (MARHYP)
vs year of entry to the US (YOEP). Married before entry = the marriage
was formed abroad and imported. Married after entry = formed in the
US marriage market. US-born = formed in the US market, second generation.

Outputs: output/*.csv, output/findings.json, charts/*.png
"""
import json
import pathlib
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "output"
CHARTS = ROOT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

ASIAN = {603: "Bangladeshi", 609: "Nepali", 615: "Asian Indian",
         680: "Pakistani", 690: "Sri Lankan", 700: "Burmese",
         703: "Cambodian", 706: "Chinese", 720: "Filipino",
         730: "Indonesian", 740: "Japanese", 750: "Korean",
         765: "Laotian", 768: "Hmong", 776: "Thai",
         782: "Taiwanese", 785: "Vietnamese"}
BIG = [615, 706, 720, 740, 750, 785]  # groups with big US-born samples

COLS = ["SERIALNO", "RELSHIPP", "AGEP", "SEX", "PWGTP", "MARHYP", "RAC1P",
        "HISP", "NATIVITY", "POBP", "ANC1P", "ANC2P", "YOEP", "SCHL", "STATE"]

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})
C_SAME, C_OTHER, C_WHITE, C_REST = "#1f6f5b", "#e0a458", "#7a9cc6", "#c9c9c9"


def load_ego():
    z = zipfile.ZipFile(RAW / "csv_pus.zip")
    parts = []
    for name in [n for n in z.namelist() if n.endswith(".csv")]:
        for chunk in pd.read_csv(z.open(name), usecols=COLS,
                                 chunksize=250_000, low_memory=False,
                                 dtype={"SERIALNO": str}):
            parts.append(chunk[chunk.RELSHIPP.isin([20, 21, 23])])
    df = pd.concat(parts, ignore_index=True)
    h = df[df.RELSHIPP == 20].add_suffix("_h").rename(
        columns={"SERIALNO_h": "SERIALNO"})
    p = df[df.RELSHIPP.isin([21, 23])].add_suffix("_p").rename(
        columns={"SERIALNO_p": "SERIALNO"})
    m = p.merge(h, on="SERIALNO", how="inner")
    m["w"] = m.PWGTP_p.astype("float64")
    print("married couples", len(m), flush=True)

    def ego(side, other):
        return pd.DataFrame({
            "anc": m[f"ANC1P_{side}"], "anc_sp": m[f"ANC1P_{other}"],
            "nat": m[f"NATIVITY_{side}"], "nat_sp": m[f"NATIVITY_{other}"],
            "sex": m[f"SEX_{side}"], "age": m[f"AGEP_{side}"],
            "yr": m[f"MARHYP_{side}"], "yoep": m[f"YOEP_{side}"],
            "rac_sp": m[f"RAC1P_{other}"], "w": m.w,
            "schl": m[f"SCHL_{side}"], "schl_sp": m[f"SCHL_{other}"],
            "state": m.STATE_h})
    e = pd.concat([ego("h", "p"), ego("p", "h")], ignore_index=True)
    e["gap"] = e.yr - e.yoep                      # yrs in US before marriage
    e["arr_age"] = e.age - (2024 - e.yoep)        # age at entry (approx)
    e["seg"] = np.where(e.nat == 1, "US-born",
                        np.where(e.gap < 0, "FB, married pre-entry",
                                 "FB, married post-entry"))
    return e


def ws(d, mask):
    """Weighted percent."""
    return float(100 * np.average(mask, weights=d.w)) if len(d) else np.nan


def destination(d):
    """Where the spouse sits, relative to ego's ancestry."""
    same = ws(d, d.anc_sp == d.anc)
    other_asian = ws(d, d.anc_sp.isin(ASIAN) & (d.anc_sp != d.anc))
    white = ws(d, d.rac_sp == 1)
    return {"n": len(d), "same_ancestry": same, "other_asian": other_asian,
            "white_spouse": white, "rest": 100 - same - other_asian - white}


def logit(X, y, w, names):
    """Weighted logistic regression by IRLS. Returns odds ratios + z."""
    X = np.asarray(X, float); y = np.asarray(y, float); w = np.asarray(w, float)
    w = w / w.mean()
    beta = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ beta))
        W = w * p * (1 - p)
        g = X.T @ (w * (y - p))
        H = (X * W[:, None]).T @ X
        step = np.linalg.solve(H + 1e-8 * np.eye(len(beta)), g)
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    cov = np.linalg.inv(H)
    se = np.sqrt(np.diag(cov))
    return pd.DataFrame({"term": names, "odds_ratio": np.exp(beta),
                         "z": beta / se})


def main():
    e = load_ego()
    a = e[e.anc.isin(ASIAN)].copy()
    F = {}

    # ---- 1. The decomposition -------------------------------------------
    rows = []
    for seg in ["FB, married pre-entry", "FB, married post-entry", "US-born"]:
        d = a[a.seg == seg]
        r = destination(d); r["segment"] = seg
        r["share_of_married_asian_ancestry"] = 100 * d.w.sum() / a.w.sum()
        rows.append(r)
    seg_tbl = pd.DataFrame(rows)
    seg_tbl.to_csv(OUT / "segments.csv", index=False)
    same = a[a.anc_sp == a.anc]
    F["overall_same_ancestry_pct"] = ws(a, a.anc_sp == a.anc)
    F["overall_asian_race_spouse_pct"] = ws(a, a.rac_sp == 6)
    F["segments"] = seg_tbl.round(2).to_dict("records")
    F["share_of_same_ancestry_marriages_by_segment"] = {
        k: float(v) for k, v in
        (100 * same.groupby("seg").w.sum() / same.w.sum()).items()}
    formed_us = a[a.seg != "FB, married pre-entry"]
    F["same_ancestry_excl_imported_pct"] = ws(formed_us,
                                              formed_us.anc_sp == formed_us.anc)
    recent = a[a.yr >= 2020]
    F["married_2020_24"] = {"n": len(recent),
                            "same_ancestry": ws(recent, recent.anc_sp == recent.anc),
                            "asian_race_spouse": ws(recent, recent.rac_sp == 6)}

    # ---- 2. Destination by segment x sex --------------------------------
    rows = []
    for (seg, sex), d in a.groupby(["seg", "sex"]):
        r = destination(d); r.update(segment=seg, sex=int(sex)); rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / "destination_by_segment_sex.csv", index=False)
    usb = a[a.nat == 1]
    for sex in (1, 2):
        d = usb[usb.sex == sex]; out = d[d.anc_sp != d.anc]
        F[f"usborn_sex{sex}"] = {**destination(d),
                                 "of_out_other_asian": ws(out, out.anc_sp.isin(ASIAN)),
                                 "of_out_white": ws(out, out.rac_sp == 1)}

    # ---- 3. Arrival age and years-in-US-before-marriage ------------------
    post = a[(a.nat == 2) & (a.gap >= 0)]
    bands = [(0, 5), (6, 9), (10, 12), (13, 15), (16, 17), (18, 21),
             (22, 29), (30, 90)]
    rows = []
    for lo, hi in bands:
        d = post[(post.arr_age >= lo) & (post.arr_age <= hi)]
        rows.append({"arr_age": f"{lo}-{hi}", "mid": min((lo + hi) / 2, 35),
                     **destination(d),
                     "same_men": ws(d[d.sex == 1],
                                    d[d.sex == 1].anc_sp == d[d.sex == 1].anc),
                     "same_women": ws(d[d.sex == 2],
                                      d[d.sex == 2].anc_sp == d[d.sex == 2].anc)})
    arr_tbl = pd.DataFrame(rows); arr_tbl.to_csv(OUT / "arrival_age.csv", index=False)
    F["arrival_age"] = arr_tbl.round(2).to_dict("records")

    rows = []
    for lo, hi in [(-60, -1), (0, 1), (2, 4), (5, 9), (10, 19), (20, 60)]:
        d = a[(a.nat == 2) & (a.gap >= lo) & (a.gap <= hi)]
        rows.append({"gap_years": f"{lo}..{hi}", **destination(d),
                     "spouse_usborn": ws(d, d.nat_sp == 1)})
    pd.DataFrame(rows).to_csv(OUT / "gap_years.csv", index=False)

    # Women who marry within a year of arrival vs men (marriage channel)
    for sex in (1, 2):
        d = a[(a.nat == 2) & (a.sex == sex) & (a.gap >= 0) & (a.gap <= 1)]
        F[f"fb_gap01_sex{sex}"] = {"n": len(d),
                                   "spouse_usborn": ws(d, d.nat_sp == 1),
                                   "same_ancestry": ws(d, d.anc_sp == d.anc)}

    # ---- 4. By ethnic group ---------------------------------------------
    rows = []
    for code, name in ASIAN.items():
        d = a[a.anc == code]
        if len(d) < 300:
            continue
        r = {"group": name, "n": len(d),
             "overall_same": ws(d, d.anc_sp == code),
             "usborn_share": ws(d, d.nat == 1)}
        for seg, key in [("FB, married pre-entry", "pre"),
                         ("FB, married post-entry", "post"),
                         ("US-born", "usborn")]:
            dd = d[d.seg == seg]
            r[f"{key}_n"] = len(dd)
            r[f"{key}_same"] = ws(dd, dd.anc_sp == code) if len(dd) >= 80 else np.nan
            r[f"{key}_other_asian"] = (ws(dd, dd.anc_sp.isin(ASIAN)
                                          & (dd.anc_sp != code))
                                       if len(dd) >= 80 else np.nan)
        rows.append(r)
    grp = pd.DataFrame(rows).sort_values("overall_same", ascending=False)
    grp.to_csv(OUT / "by_group.csv", index=False)
    F["by_group"] = grp.round(2).to_dict("records")

    # US-born by group x sex (big groups)
    rows = []
    for code in BIG:
        for sex in (1, 2):
            d = usb[(usb.anc == code) & (usb.sex == sex)]
            rows.append({"group": ASIAN[code], "sex": sex, **destination(d)})
    pd.DataFrame(rows).to_csv(OUT / "usborn_by_group_sex.csv", index=False)

    # ---- 5. Marriage cohort within segment -------------------------------
    rows = []
    for lo, hi in [(1970, 1989), (1990, 1999), (2000, 2009),
                   (2010, 2019), (2020, 2024)]:
        for seg in ["FB, married post-entry", "US-born"]:
            d = a[(a.seg == seg) & (a.yr >= lo) & (a.yr <= hi)]
            rows.append({"cohort": f"{lo}-{hi}", "segment": seg,
                         **destination(d)})
    coh = pd.DataFrame(rows); coh.to_csv(OUT / "cohort.csv", index=False)
    F["cohort"] = coh.round(2).to_dict("records")

    # ---- 6. Pan-Asian affinity (US-born, married to Asian ancestry) -----
    # Conditional on an Asian-ancestry spouse, how is that spouse's group
    # distributed vs the pool of married US-born Asian-ancestry people of
    # the opposite sex? Lift > 1 = pairing beyond availability.
    lift = {}
    for code in BIG:
        d = usb[(usb.anc == code) & (usb.anc_sp.isin(BIG))
                & (usb.anc_sp != code)]
        share = d.groupby("anc_sp").w.sum() / d.w.sum()
        pool = usb[usb.anc.isin(BIG) & (usb.anc != code)]
        lift[ASIAN[code]] = {}
        for code2 in BIG:
            if code2 == code:
                lift[ASIAN[code]][ASIAN[code2]] = np.nan
                continue
            avail = pool[pool.anc == code2].w.sum() / pool.w.sum()
            lift[ASIAN[code]][ASIAN[code2]] = float(share.get(code2, 0) / avail)
    lift_tbl = pd.DataFrame(lift).T
    lift_tbl.to_csv(OUT / "affinity_lift.csv")
    F["affinity_lift"] = lift_tbl.round(2).to_dict()

    # ---- 7. Geography (US-born) ------------------------------------------
    rows = []
    for st, name in [(6, "California"), (36, "New York"), (53, "Washington"),
                     (48, "Texas")]:
        d = usb[usb.state == st]
        rows.append({"state": name, **destination(d)})
    d = usb[~usb.state.isin([6, 36, 53, 48])]
    rows.append({"state": "All other states", **destination(d)})
    geo = pd.DataFrame(rows); geo.to_csv(OUT / "geography_usborn.csv", index=False)
    F["geography_usborn"] = geo.round(2).to_dict("records")

    # ---- 8. Education match by destination (US-born, BA+) ----------------
    d = usb[usb.schl >= 21]
    F["usborn_ba_spouse_ba"] = {}
    for label, mask in [("same_ancestry", d.anc_sp == d.anc),
                        ("other_asian", d.anc_sp.isin(ASIAN) & (d.anc_sp != d.anc)),
                        ("white_spouse", d.rac_sp == 1)]:
        dd = d[mask]
        F["usborn_ba_spouse_ba"][label] = {
            "n": len(dd), "spouse_ba_pct": ws(dd, dd.schl_sp >= 21),
            "spouse_grad_pct": ws(dd, dd.schl_sp >= 22)}

    # ---- 9. Mexican-ancestry contrast ------------------------------------
    mex = e[e.anc == 210]
    F["mexican"] = {}
    for seg in ["FB, married pre-entry", "FB, married post-entry", "US-born"]:
        d = mex[mex.seg == seg]
        F["mexican"][seg] = {"n": len(d), "same_ancestry": ws(d, d.anc_sp == 210),
                             "share": 100 * d.w.sum() / mex.w.sum()}

    # ---- 10. Logistic models ---------------------------------------------
    # US-born: same-ancestry spouse ~ female + BA + married 2010+ + CA + group
    d = usb[usb.anc.isin(BIG)].copy()
    X = [np.ones(len(d)), (d.sex == 2).astype(float),
         (d.schl >= 21).astype(float), (d.yr >= 2010).astype(float),
         (d.state == 6).astype(float)]
    names = ["const", "female", "bachelor_plus", "married_2010_plus", "california"]
    for code in BIG[1:]:
        X.append((d.anc == code).astype(float)); names.append(ASIAN[code])
    res = logit(np.column_stack(X), (d.anc_sp == d.anc).astype(float), d.w, names)
    res.to_csv(OUT / "logit_usborn.csv", index=False)
    F["logit_usborn"] = res.round(3).to_dict("records")

    # FB married post-entry: arrival-age bands + gap + female + BA + group
    d = post[post.anc.isin(BIG)].copy()
    X = [np.ones(len(d)), (d.sex == 2).astype(float),
         (d.schl >= 21).astype(float),
         ((d.arr_age >= 13) & (d.arr_age <= 17)).astype(float),
         (d.arr_age >= 18).astype(float),
         (d.gap >= 10).astype(float)]
    names = ["const", "female", "bachelor_plus", "arrived_13_17",
             "arrived_18_plus", "in_us_10y_before_marriage"]
    for code in BIG[1:]:
        X.append((d.anc == code).astype(float)); names.append(ASIAN[code])
    res = logit(np.column_stack(X), (d.anc_sp == d.anc).astype(float), d.w, names)
    res.to_csv(OUT / "logit_fb_post.csv", index=False)
    F["logit_fb_post"] = res.round(3).to_dict("records")

    with open(OUT / "findings.json", "w") as f:
        json.dump(F, f, indent=1, default=float)
    print(json.dumps(F, indent=1, default=float)[:4000])

    make_charts(seg_tbl, arr_tbl, grp, coh, lift_tbl, a, usb)


def stacked(ax, labels, same, other, white, rest):
    x = np.arange(len(labels))
    b = np.zeros(len(labels))
    for vals, color, lab in [(same, C_SAME, "Same ancestry"),
                             (other, C_OTHER, "Other Asian ancestry"),
                             (white, C_WHITE, "White spouse"),
                             (rest, C_REST, "Everyone else")]:
        ax.bar(x, vals, bottom=b, color=color, label=lab, width=0.62)
        for xi, (v, bb) in enumerate(zip(vals, b)):
            if v >= 7:
                ax.text(xi, bb + v / 2, f"{v:.0f}%", ha="center",
                        va="center", fontsize=9, color="white")
        b = b + np.asarray(vals)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylim(0, 100); ax.set_ylabel("% of married people")


def make_charts(seg_tbl, arr_tbl, grp, coh, lift_tbl, a, usb):
    # 1. Segments
    fig, ax = plt.subplots(figsize=(8, 4.6))
    labels = ["Foreign-born,\nmarried before\nentering the US\n(31% of married)",
              "Foreign-born,\nmarried after\nentering the US\n(50%)",
              "US-born\n(19%)"]
    stacked(ax, labels, seg_tbl.same_ancestry, seg_tbl.other_asian,
            seg_tbl.white_spouse, seg_tbl.rest)
    ax.set_title("Who Asian-ancestry married people are married to,\nby where the marriage was formed (ACS 2024)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=4)
    fig.tight_layout(); fig.savefig(CHARTS / "chart1_segments.png"); plt.close(fig)

    # 2. Arrival age
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(arr_tbl.mid, arr_tbl.same_men, "o-", color=C_SAME, label="Men")
    ax.plot(arr_tbl.mid, arr_tbl.same_women, "o-", color=C_OTHER, label="Women")
    us_same = ws(usb, usb.anc_sp == usb.anc)
    ax.axhline(us_same, color="#888", ls="--", lw=1)
    ax.text(31, us_same + 1.5, f"US-born: {us_same:.0f}%", color="#555", ha="right")
    for _, r in arr_tbl.iterrows():
        ax.annotate(r.arr_age, (r.mid, r.same_ancestry), fontsize=7.5,
                    color="#555", xytext=(0, -13), textcoords="offset points",
                    ha="center")
    ax.set_xlabel("Age at arrival in the US (foreign-born, married after arrival)")
    ax.set_ylabel("% married to same ancestry")
    ax.set_title("Endogamy is set by the age you land, not just that you landed")
    ax.legend(frameon=False); fig.tight_layout()
    fig.savefig(CHARTS / "chart2_arrival_age.png"); plt.close(fig)

    # 3. Group dumbbell
    g = grp.dropna(subset=["pre_same", "post_same", "usborn_same"]).copy()
    g = g.sort_values("usborn_same")
    fig, ax = plt.subplots(figsize=(8, 5.2))
    y = np.arange(len(g))
    ax.hlines(y, g.usborn_same, g.pre_same, color="#bbb", lw=2, zorder=1)
    ax.scatter(g.pre_same, y, color=C_SAME, s=55, zorder=2,
               label="FB, married pre-entry")
    ax.scatter(g.post_same, y, color=C_OTHER, s=55, zorder=2,
               label="FB, married post-entry")
    ax.scatter(g.usborn_same, y, color=C_WHITE, s=55, zorder=2, label="US-born")
    ax.set_yticks(y); ax.set_yticklabels(g.group)
    ax.set_xlabel("% married to same ancestry")
    ax.set_title("Every group has three different marriage markets")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3); fig.tight_layout()
    fig.savefig(CHARTS / "chart3_groups.png"); plt.close(fig)

    # 4. US-born destination by sex
    rows = []
    for sex, lab in [(1, "US-born men"), (2, "US-born women")]:
        rows.append((lab, destination(usb[usb.sex == sex])))
    fig, ax = plt.subplots(figsize=(7, 4.4))
    stacked(ax, [r[0] for r in rows], [r[1]["same_ancestry"] for r in rows],
            [r[1]["other_asian"] for r in rows],
            [r[1]["white_spouse"] for r in rows], [r[1]["rest"] for r in rows])
    ax.set_title("US-born Asian-ancestry married people: men who marry out\nmarry Asian, women who marry out marry white")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=4)
    fig.tight_layout(); fig.savefig(CHARTS / "chart4_usborn_sex.png"); plt.close(fig)

    # 5. Affinity heatmap
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    M = lift_tbl.values
    im = ax.imshow(np.log2(np.maximum(M, 0.01)), cmap="RdYlGn", vmin=-2, vmax=2)
    ax.set_xticks(range(len(lift_tbl.columns)))
    ax.set_xticklabels(lift_tbl.columns, rotation=30, ha="left")
    ax.set_yticks(range(len(lift_tbl.index))); ax.set_yticklabels(lift_tbl.index)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, "—" if np.isnan(M[i, j]) else f"{M[i, j]:.2f}", ha="center", va="center", fontsize=9)
    ax.set_xlabel("Spouse's ancestry"); ax.set_ylabel("Ego's ancestry (US-born)")
    ax.set_title("Pan-Asian affinity lift: conditional on marrying a different\nAsian ancestry, pairing vs availability (1.00 = random)")
    fig.colorbar(im, ax=ax, shrink=0.85, label="log2 lift")
    fig.tight_layout(); fig.savefig(CHARTS / "chart5_affinity.png"); plt.close(fig)

    # 6. Cohort within segment
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for seg, color in [("FB, married post-entry", C_SAME), ("US-born", C_WHITE)]:
        d = coh[coh.segment == seg]
        ax.plot(d.cohort, d.same_ancestry, "o-", color=color, label=seg)
        ax.plot(d.cohort, d.other_asian, "s--", color=color, alpha=0.55,
                label=seg + ", other-Asian spouse")
    ax.set_ylabel("% of married people"); ax.set_xlabel("Year of most recent marriage")
    ax.set_title("Within each segment, same-ancestry marriage is falling;\nthe other-Asian share is the part that grows")
    ax.legend(frameon=False, fontsize=8.5); fig.tight_layout()
    fig.savefig(CHARTS / "chart6_cohort.png"); plt.close(fig)
    print("charts done")


if __name__ == "__main__":
    main()
