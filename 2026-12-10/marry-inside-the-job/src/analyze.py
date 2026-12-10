"""Marry Inside the Job: occupational homogamy in ACS 2024 PUMS couples.

Couples = householder (RELSHIPP 20) + spouse/partner (21-24) in the same
household. Main sample: both partners employed (ESR 1,2,4,5) with a coded
occupation. Weighted by the partner's person weight (PWGTP).

Benchmark: expected same-occupation share if partners were randomly paired
given the sex-specific occupation marginals among coupled employed people.
Decomposition: re-compute the benchmark within state, state x age-band, and
state x age-band x education-pair cells, so geography / age / education
sorting gets credited before any "meeting at work" story.

Outputs: output/*.csv, output/findings.json, charts/*.png
"""
import csv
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

COLS = ["SERIALNO", "RELSHIPP", "AGEP", "SEX", "OCCP", "INDP", "SCHL", "PWGTP",
        "MAR", "ESR", "WKHP", "PINCP", "WAGP", "RAC1P", "HISP", "NATIVITY",
        "FOD1P", "STATE", "PUMA", "JWTRNS", "DIS", "MARHYP", "MARHT", "COW",
        "SOCP", "SCIENGP"]


def load_labels():
    labels = {}
    with open(RAW / "PUMS_Data_Dictionary_2024.csv") as f:
        for row in csv.reader(f):
            if len(row) >= 7 and row[0] == "VAL" and row[4].isdigit():
                var, code, lab = row[1], int(row[4]), row[6]
                if var == "OCCP":
                    labels[("OCCP", code)] = (lab.split("-", 1)[-1].strip().title()
                    .replace(" And ", " and ").replace(" Of ", " of "))
                elif var in ("FOD1P", "STATE", "INDP"):
                    labels[(var, code)] = lab.split("/")[0].strip().title()
    return labels


def load_couples():
    z = zipfile.ZipFile(RAW / "csv_pus.zip")
    names = [n for n in z.namelist() if n.endswith(".csv")]
    print("reading", names, flush=True)
    # Chunked + filtered + downcast: the full person file OOMs this box.
    dtypes = {c: "float32" for c in COLS if c not in ("SERIALNO", "SOCP")}
    dtypes["SERIALNO"] = str
    dtypes["SOCP"] = str
    parts, total = [], 0
    for name in names:  # national file ships as psam_pusa.csv + psam_pusb.csv
        for chunk in pd.read_csv(z.open(name), usecols=COLS, dtype=dtypes,
                                 chunksize=250_000, low_memory=False):
            total += len(chunk)
            parts.append(chunk[chunk.RELSHIPP.isin([20, 21, 22, 23, 24])])
    df = pd.concat(parts, ignore_index=True)
    del parts
    print("person records", total, "householder/partner records", len(df), flush=True)
    h = df[df.RELSHIPP == 20].add_suffix("_h").rename(columns={"SERIALNO_h": "SERIALNO"})
    p = df[df.RELSHIPP.isin([21, 22, 23, 24])].add_suffix("_p").rename(
        columns={"SERIALNO_p": "SERIALNO"})
    c = p.merge(h, on="SERIALNO", how="inner")
    print("householder couples", len(c))
    return df, c


def wavg(d, col, w="w"):
    return float(np.average(d[col], weights=d[w])) if len(d) else float("nan")


def wmedian(values, weights):
    order = np.argsort(values)
    v, w = np.asarray(values)[order], np.asarray(weights)[order]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])


def expected_same(opp, cell_cols=None):
    """Random-pairing expected same-occ share, optionally within cells."""
    if not cell_cols:
        m = opp.groupby("m_occ").w.sum(); m = m / m.sum()
        f = opp.groupby("f_occ").w.sum(); f = f / f.sum()
        return float((m * f).sum())
    total_w = opp.w.sum()
    exp = 0.0
    for _, g in opp.groupby(cell_cols):
        if g.w.sum() <= 0:
            continue
        m = g.groupby("m_occ").w.sum(); m = m / m.sum()
        f = g.groupby("f_occ").w.sum(); f = f / f.sum()
        exp += (g.w.sum() / total_w) * float((m * f).sum())
    return float(exp)


def main():
    labels = load_labels()
    df, c = load_couples()
    F = {}

    both = c[c.OCCP_p.notna() & c.OCCP_h.notna()
             & c.ESR_p.isin([1, 2, 4, 5]) & c.ESR_h.isin([1, 2, 4, 5])].copy()
    both["w"] = both.PWGTP_p
    both["same_occ"] = (both.OCCP_p == both.OCCP_h).astype(float)
    both["same_ind"] = (both.INDP_p == both.INDP_h).astype(float)
    both["soc_maj_p"] = both.SOCP_p.astype(str).str[:2]
    both["soc_maj_h"] = both.SOCP_h.astype(str).str[:2]
    both["same_socmaj"] = (both.soc_maj_p == both.soc_maj_h).astype(float)
    both["age"] = (both.AGEP_p + both.AGEP_h) / 2
    both["state"] = both.STATE_p.astype(int)
    both["ca"] = both.state == 6
    F["n_couples_all"] = int(len(c))
    F["n_both_employed"] = int(len(both))
    F["weighted_both_employed"] = float(both.w.sum())
    F["same_occ_share"] = wavg(both, "same_occ")
    F["same_ind_share"] = wavg(both, "same_ind")
    F["same_socmaj_share"] = wavg(both, "same_socmaj")

    # ---- opposite-sex couples oriented male/female ----
    opp = both[both.RELSHIPP_p.isin([21, 22])].copy()
    male_p = opp.SEX_p == 1
    opp["m_occ"] = np.where(male_p, opp.OCCP_p, opp.OCCP_h).astype(int)
    opp["f_occ"] = np.where(male_p, opp.OCCP_h, opp.OCCP_p).astype(int)
    opp["m_age"] = np.where(male_p, opp.AGEP_p, opp.AGEP_h)
    opp["f_age"] = np.where(male_p, opp.AGEP_h, opp.AGEP_p)
    opp["m_schl"] = np.where(male_p, opp.SCHL_p, opp.SCHL_h)
    opp["f_schl"] = np.where(male_p, opp.SCHL_h, opp.SCHL_p)
    opp["ageband"] = pd.cut(opp.age, [17, 29, 39, 49, 59, 120],
                            labels=["18-29", "30-39", "40-49", "50-59", "60+"]).astype(str)

    def educ_cat(s):
        return np.select([s <= 15, s <= 17, s <= 20], ["<=HS", "some college", "BA"], "grad")
    opp["m_educ"] = educ_cat(opp.m_schl)
    opp["f_educ"] = educ_cat(opp.f_schl)

    F["opp_n"] = int(len(opp))
    F["opp_same_occ"] = wavg(opp, "same_occ")
    F["exp_random"] = expected_same(opp)
    F["exp_within_state"] = expected_same(opp, ["state"])
    F["exp_state_age"] = expected_same(opp, ["state", "ageband"])
    F["exp_state_age_educ"] = expected_same(opp, ["state", "ageband", "m_educ", "f_educ"])
    ca = opp[opp.ca]
    F["ca_n"] = int(len(ca))
    F["ca_same_occ"] = wavg(ca, "same_occ")
    F["ca_exp_random"] = expected_same(ca)

    # same-sex
    ss = both[both.RELSHIPP_p.isin([23, 24])]
    F["samesex_n"] = int(len(ss))
    F["samesex_same_occ"] = wavg(ss, "same_occ")

    # ---- occupation rankings (person level, opposite-sex couples) ----
    pl = []
    for sex, occ_col, part_col in [(1, "m_occ", "f_occ"), (2, "f_occ", "m_occ")]:
        d = pd.DataFrame({"sex": sex, "occ": opp[occ_col], "pocc": opp[part_col],
                          "w": opp.w, "age": opp.age, "ca": opp.ca})
        pl.append(d)
    pl = pd.concat(pl)
    pl["same"] = (pl.occ == pl.pocc).astype(float)
    pl["wsame"] = pl.w * pl.same
    g = pl.groupby(["occ", "sex"]).agg(n=("same", "size"), n_same=("same", "sum"),
                                       w=("w", "sum"), wsame=("wsame", "sum")).reset_index()
    g["share_same"] = g.wsame / g.w
    tot = pl.groupby("sex").w.sum()
    marg = pl.groupby(["occ", "sex"]).w.sum().unstack(fill_value=0)
    for s in (1, 2):
        marg[s] = marg[s] / tot[s]
    g["expected_share"] = [marg.loc[r.occ, 2 if r.sex == 1 else 1] for r in g.itertuples()]
    g["lift"] = g.share_same / g.expected_share
    g["label"] = g.occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    g["sex_label"] = g.sex.map({1: "men", 2: "women"})
    g.sort_values(["sex", "share_same"], ascending=[True, False]).to_csv(
        OUT / "occupation_homogamy_by_sex.csv", index=False)
    big = g[g.n >= 300]
    F["top_share_women"] = big[big.sex == 2].nlargest(15, "share_same")[
        ["label", "n", "share_same", "expected_share", "lift"]].to_dict("records")
    F["top_share_men"] = big[big.sex == 1].nlargest(15, "share_same")[
        ["label", "n", "share_same", "expected_share", "lift"]].to_dict("records")
    F["top_lift"] = big[big.n_same >= 30].nlargest(15, "lift")[
        ["label", "sex_label", "n", "n_same", "share_same", "expected_share", "lift"]].to_dict("records")
    F["bottom_share"] = big.nsmallest(10, "share_same")[
        ["label", "sex_label", "n", "share_same", "lift"]].to_dict("records")
    # software developers + a few anchors, national and CA
    anchors = {}
    for occ in [1021, 3090, 3255, 2310, 2100, 2205, 440, 6050, 800, 3870]:
        sub = g[g.occ == occ]
        anchors[str(occ)] = {
            "label": labels.get(("OCCP", occ), str(occ)),
            "men_share": float(sub[sub.sex == 1].share_same.iloc[0]) if (sub.sex == 1).any() else None,
            "women_share": float(sub[sub.sex == 2].share_same.iloc[0]) if (sub.sex == 2).any() else None,
            "lift": float(sub.lift.iloc[0]) if len(sub) else None,
        }
    F["anchors"] = anchors
    capl = pl[pl.ca]
    cag = capl.groupby(["occ", "sex"]).agg(n=("same", "size"), w=("w", "sum"),
                                           wsame=("wsame", "sum")).reset_index()
    cag["share_same"] = cag.wsame / cag.w
    cag["label"] = cag.occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    cag.to_csv(OUT / "occupation_homogamy_ca.csv", index=False)
    F["ca_top_share"] = cag[cag.n >= 150].nlargest(12, "share_same").assign(
        sex_label=lambda d: d.sex.map({1: "men", 2: "women"}))[
        ["label", "sex_label", "n", "share_same"]].to_dict("records")

    # ---- couple pair types ----
    mtot = opp.groupby("m_occ").w.sum(); ftot = opp.groupby("f_occ").w.sum(); W = opp.w.sum()
    pairs = opp.groupby(["m_occ", "f_occ"]).agg(n=("w", "size"), w=("w", "sum")).reset_index()
    pairs["expected_w"] = pairs.m_occ.map(mtot) * pairs.f_occ.map(ftot) / W
    pairs["lift"] = pairs.w / pairs.expected_w
    pairs["m_label"] = pairs.m_occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    pairs["f_label"] = pairs.f_occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    pairs.sort_values("w", ascending=False).head(500).to_csv(OUT / "top_couple_pairs.csv", index=False)
    F["top_pairs_by_count"] = pairs.nlargest(15, "w")[
        ["m_label", "f_label", "n", "w", "lift"]].to_dict("records")
    unlike = pairs[(pairs.n >= 150) & (pairs.m_occ != pairs.f_occ)]
    F["top_unlike_pairs_lift"] = unlike.nlargest(15, "lift")[
        ["m_label", "f_label", "n", "w", "lift"]].to_dict("records")
    capairs = ca.groupby(["m_occ", "f_occ"]).agg(n=("w", "size"), w=("w", "sum")).reset_index()
    capairs["m_label"] = capairs.m_occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    capairs["f_label"] = capairs.f_occ.map(lambda o: labels.get(("OCCP", int(o)), str(o)))
    F["ca_top_pairs"] = capairs.nlargest(12, "w")[["m_label", "f_label", "n", "w"]].to_dict("records")

    # ---- cuts: relationship type, age, marriage cohort, duration, WFH, state ----
    cuts = {}
    for k, sub in both.groupby("RELSHIPP_p"):
        cuts[f"rel_{int(k)}"] = {"n": int(len(sub)), "same": wavg(sub, "same_occ")}
    both["ageband"] = pd.cut(both.age, [17, 29, 39, 49, 59, 69, 120],
                             labels=["18-29", "30-39", "40-49", "50-59", "60-69", "70+"])
    for k, sub in both.groupby("ageband", observed=True):
        cuts[f"age_{k}"] = {"n": int(len(sub)), "same": wavg(sub, "same_occ")}
    m = both[both.RELSHIPP_p.isin([21, 23]) & both.MARHYP_p.notna()].copy()
    m["cohort"] = pd.cut(m.MARHYP_p, [1950, 1989, 1999, 2009, 2014, 2019, 2024],
                         labels=["<=1989", "1990s", "2000s", "2010-14", "2015-19", "2020-24"])
    for k, sub in m.groupby("cohort", observed=True):
        cuts[f"married_{k}"] = {"n": int(len(sub)), "same": wavg(sub, "same_occ"),
                                "mean_age": float(np.average(sub.age, weights=sub.w))}
    for k, sub in m[m.age < 45].groupby("cohort", observed=True):
        cuts[f"married_u45_{k}"] = {"n": int(len(sub)), "same": wavg(sub, "same_occ")}
    both["wfh_n"] = (both.JWTRNS_p == 11).astype(int) + (both.JWTRNS_h == 11).astype(int)
    for k, sub in both.groupby("wfh_n"):
        cuts[f"wfh_{int(k)}"] = {"n": int(len(sub)), "same": wavg(sub, "same_occ"),
                                 "share_of_couples": float(sub.w.sum() / both.w.sum())}
    F["wfh_both_share"] = float(both[both.wfh_n == 2].w.sum() / both.w.sum())
    F["wfh_either_share"] = float(both[both.wfh_n >= 1].w.sum() / both.w.sum())
    F["cuts"] = cuts

    st = both.groupby("state").apply(lambda d: pd.Series(
        {"n": len(d), "same": wavg(d, "same_occ")})).reset_index()
    st["label"] = st.state.map(lambda s: labels.get(("STATE", int(s)), str(s)))
    st.to_csv(OUT / "same_occ_by_state.csv", index=False)
    F["states_high"] = st[st.n >= 2000].nlargest(8, "same")[["label", "n", "same"]].to_dict("records")
    F["states_low"] = st[st.n >= 2000].nsmallest(8, "same")[["label", "n", "same"]].to_dict("records")

    # ---- degree-field homogamy ----
    bd = c[c.FOD1P_p.notna() & c.FOD1P_h.notna()].copy()
    bd["w"] = bd.PWGTP_p
    bd["same_fod"] = (bd.FOD1P_p == bd.FOD1P_h).astype(float)
    F["both_degree_n"] = int(len(bd))
    F["same_fod_share"] = wavg(bd, "same_fod")
    pl2 = []
    for suf, osuf in [("_p", "_h"), ("_h", "_p")]:
        pl2.append(pd.DataFrame({"sex": bd["SEX" + suf], "fod": bd["FOD1P" + suf].astype(int),
                                 "pfod": bd["FOD1P" + osuf].astype(int), "w": bd.w}))
    pl2 = pd.concat(pl2)
    pl2["same"] = (pl2.fod == pl2.pfod).astype(float)
    pl2["ws"] = pl2.w * pl2.same
    fg = pl2.groupby(["fod", "sex"]).agg(n=("same", "size"), w=("w", "sum"),
                                         ws=("ws", "sum")).reset_index()
    fg["share_same"] = fg.ws / fg.w
    fg["label"] = fg.fod.map(lambda o: labels.get(("FOD1P", int(o)), str(o)))
    fg["sex_label"] = fg.sex.map({1: "men", 2: "women"})
    fg.to_csv(OUT / "degree_field_homogamy.csv", index=False)
    F["top_fod"] = fg[fg.n >= 500].nlargest(12, "share_same")[
        ["label", "sex_label", "n", "share_same"]].to_dict("records")

    # ---- income ----
    both["hh_wag"] = both.WAGP_p.fillna(0) + both.WAGP_h.fillna(0)
    inc = {}
    for k, sub in both.groupby("same_occ"):
        inc[str(int(k))] = {"n": int(len(sub)),
                            "median_hh_wag": wmedian(sub.hh_wag, sub.w),
                            "mean_age": float(np.average(sub.age, weights=sub.w))}
    F["income_by_same_occ"] = inc
    # OLS log household wages on same-occ + age + educ + state FE (weighted)
    d = both[both.hh_wag > 0].copy()
    d["logwag"] = np.log(d.hh_wag)
    d["educ_p"] = educ_cat(d.SCHL_p); d["educ_h"] = educ_cat(d.SCHL_h)
    X = pd.get_dummies(d[["educ_p", "educ_h", "state"]].astype(str), drop_first=True).astype(float)
    X.insert(0, "same_occ", d.same_occ.values)
    X.insert(1, "age", d.age.values)
    X.insert(2, "age2", (d.age.values ** 2) / 100)
    X.insert(0, "const", 1.0)
    Xv, yv = X.values, d.logwag.values
    wv = d.w.values * len(d) / d.w.sum()  # scale to sample size for SEs
    sw = np.sqrt(wv)
    beta, *_ = np.linalg.lstsq(Xv * sw[:, None], yv * sw, rcond=None)
    resid = yv - Xv @ beta
    dof = len(yv) - Xv.shape[1]
    XtWX_inv = np.linalg.inv(Xv.T @ (Xv * wv[:, None]))
    meat = Xv.T @ (Xv * (wv * resid)[:, None] ** 2 / wv[:, None]) if False else \
        (Xv * (wv * resid)[:, None]).T @ (Xv * resid[:, None])
    cov = XtWX_inv @ meat @ XtWX_inv
    se = np.sqrt(np.diag(cov))
    F["ols_logwag_same_occ"] = {"coef": float(beta[1]), "se": float(se[1]), "n": int(len(d))}

    # linear probability model for same-occ (opp couples)
    d2 = opp.copy()
    d2["married"] = (d2.RELSHIPP_p == 21).astype(float)
    d2["same_educ"] = (d2.m_educ == d2.f_educ).astype(float)
    d2["same_race"] = (d2.RAC1P_p == d2.RAC1P_h).astype(float)
    d2["wfh_both"] = ((d2.JWTRNS_p == 11) & (d2.JWTRNS_h == 11)).astype(float)
    d2["wfh_one"] = (((d2.JWTRNS_p == 11) ^ (d2.JWTRNS_h == 11))).astype(float)
    feats = ["married", "same_educ", "same_race", "wfh_both", "wfh_one", "age"]
    X2 = np.column_stack([np.ones(len(d2))] + [d2[f].values for f in feats])
    y2 = d2.same_occ.values
    w2 = d2.w.values * len(d2) / d2.w.sum()
    sw2 = np.sqrt(w2)
    b2, *_ = np.linalg.lstsq(X2 * sw2[:, None], y2 * sw2, rcond=None)
    r2 = y2 - X2 @ b2
    XtWX2_inv = np.linalg.inv(X2.T @ (X2 * w2[:, None]))
    meat2 = (X2 * (w2 * r2)[:, None]).T @ (X2 * r2[:, None])
    se2 = np.sqrt(np.diag(XtWX2_inv @ meat2 @ XtWX2_inv))
    F["lpm_same_occ"] = {f: {"coef": float(b), "se": float(s)}
                         for f, b, s in zip(["const"] + feats, b2, se2)}

    with open(OUT / "findings.json", "w") as fh:
        json.dump(F, fh, indent=1, default=float)
    print(json.dumps(F, indent=1, default=float)[:6000])
    make_charts(F, g, pairs, both, m)
    return F


def short(label, n=34):
    return label if len(label) <= n else label[: n - 1] + "…"


def make_charts(F, g, pairs, both, m):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False})
    # 1. top share by sex
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, sex, title in [(axes[0], 2, "Women: partner has the same job"),
                           (axes[1], 1, "Men: partner has the same job")]:
        sub = g[(g.sex == sex) & (g.n >= 300)].nlargest(12, "share_same").iloc[::-1]
        ax.barh([short(x) for x in sub.label], sub.share_same * 100, color="#38618c")
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("% of coupled, both-employed")
        for i, v in enumerate(sub.share_same * 100):
            ax.text(v + 0.6, i, f"{v:.0f}%", va="center", fontsize=9)
        ax.set_xlim(0, 52)
    fig.suptitle("The most self-marrying jobs in America (ACS 2024)", fontsize=13)
    fig.tight_layout()
    fig.savefig(CHARTS / "chart1_top_share.png", dpi=200)
    plt.close(fig)

    # 2. observed vs expected decomposition
    labels_x = ["Random pairing\n(national)", "Random within\nstate", "Random within\nstate + age",
                "Random within state\n+ age + education", "Observed"]
    vals = [F["exp_random"], F["exp_within_state"], F["exp_state_age"],
            F["exp_state_age_educ"], F["opp_same_occ"]]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    colors = ["#b9c6d3"] * 4 + ["#c0392b"]
    ax.bar(labels_x, [v * 100 for v in vals], color=colors)
    for i, v in enumerate(vals):
        ax.text(i, v * 100 + 0.15, f"{v*100:.1f}%", ha="center", fontsize=10)
    ax.set_ylabel("% of couples, same detailed occupation")
    ax.set_title("Sorting explains some of it. Most of it survives.", fontsize=12)
    fig.tight_layout()
    fig.savefig(CHARTS / "chart2_decomposition.png", dpi=200)
    plt.close(fig)

    # 3. marriage cohort + age
    cohort = m.groupby("cohort", observed=True).apply(
        lambda d: np.average(d.same_occ, weights=d.w))
    ageg = both.groupby("ageband", observed=True).apply(
        lambda d: np.average(d.same_occ, weights=d.w))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    axes[0].plot([str(x) for x in cohort.index], cohort.values * 100, marker="o", color="#38618c")
    axes[0].set_title("By year married")
    axes[0].set_ylabel("% same occupation")
    axes[0].tick_params(axis="x", rotation=30)
    axes[1].plot([str(x) for x in ageg.index], ageg.values * 100, marker="o", color="#c0392b")
    axes[1].set_title("By couple's average age")
    axes[1].tick_params(axis="x", rotation=30)
    fig.suptitle("Apps and remote work did not kill the same-job couple", fontsize=12)
    fig.tight_layout()
    fig.savefig(CHARTS / "chart3_cohort_age.png", dpi=200)
    plt.close(fig)

    # 4. top couple pair types
    top = pairs.nlargest(12, "w").iloc[::-1]
    names = [f"{short(a, 26)} + {short(b, 26)}" for a, b in zip(top.m_label, top.f_label)]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.barh(names, top.w / 1000, color="#38618c")
    ax.set_xlabel("Couples (thousands, weighted, both employed)")
    ax.set_title("The most common couple types in America", fontsize=12)
    fig.tight_layout()
    fig.savefig(CHARTS / "chart4_top_pairs.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
