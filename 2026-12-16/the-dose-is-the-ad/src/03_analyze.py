"""Analysis for The Dose Is the Ad. Writes data/summary.csv, findings.txt, charts."""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.join(os.path.dirname(__file__), "..")
rng = np.random.default_rng(42)

LABELS = {
    "melatonin": "Melatonin", "vitamin_d": "Vitamin D", "vitamin_b12": "Vitamin B12",
    "magnesium": "Magnesium", "zinc": "Zinc", "ashwagandha": "Ashwagandha",
    "creatine": "Creatine", "l_theanine": "L-theanine", "berberine": "Berberine",
    "nmn": "NMN", "lions_mane": "Lion's mane", "tongkat_ali": "Tongkat ali",
}
# reference daily dose in canonical unit, and what it is
REF = {
    "melatonin": (0.3, "physiologic dose (Zhdanova 2001)"),
    "vitamin_d": (15, "RDA, mcg (600 IU)"),
    "vitamin_b12": (2.4, "RDA, mcg"),
    "magnesium": (420, "RDA men, mg (DV also 420)"),
    "zinc": (11, "RDA men, mg"),
    "ashwagandha": (600, "top of common trial range 300-600 mg"),
    "creatine": (5, "standard 5 g"),
    "l_theanine": (200, "common trial dose, mg"),
    "berberine": (1500, "common trial total 500 mg x3, mg"),
    "nmn": (500, "mid trial range 250-600 mg"),
    "lions_mane": (1000, "low-mid trial range 500-3000 mg"),
    "tongkat_ali": (400, "top of common trial range 200-400 mg"),
}
UL = {"vitamin_d": 100, "magnesium": 350, "zinc": 40}  # mcg / mg / mg per day
BOTANICAL = {"ashwagandha", "berberine", "lions_mane", "tongkat_ali",
             "l_theanine", "nmn", "creatine"}


def boot_ratio(a, b, n=4000):
    if len(a) < 4 or len(b) < 4:
        return np.nan, np.nan
    ratios = [np.median(rng.choice(a, len(a), replace=True)) /
              np.median(rng.choice(b, len(b), replace=True)) for _ in range(n)]
    return np.percentile(ratios, 2.5), np.percentile(ratios, 97.5)


def ols(X, y, names):
    X1 = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    dof = len(y) - X1.shape[1]
    cov = np.linalg.inv(X1.T @ X1) * (resid @ resid / dof)
    se = np.sqrt(np.diag(cov))
    return {n: (b, s, 2 * stats.t.sf(abs(b / s), dof))
            for n, b, s in zip(["const"] + names, beta, se)}


def main():
    df = pd.read_csv(os.path.join(ROOT, "data", "labels.csv"))
    df["botanical"] = df.ingredient.isin(BOTANICAL)
    df["name_dose"] = df["product"].str.contains(
        r"\d[\d,]*\s*(?:mg|mcg|iu)\b", case=False, regex=True)
    # drop transcription absurdities >=100x ingredient median
    med = df.groupby("ingredient").dose_per_serving.transform("median")
    clean = df[df.dose_per_serving.isna() | (df.dose_per_serving < 100 * med)].copy()
    dropped = df[~df.index.isin(clean.index)]
    d = clean.dropna(subset=["dose_daily_max"]).copy()
    d["ref_multiple"] = d.apply(
        lambda r: r.dose_daily_max / REF[r.ingredient][0], axis=1)

    rows = []
    for ing, g in clean.groupby("ingredient"):
        dd = g.dropna(subset=["dose_daily_max"])
        hero, inc = dd[dd.hero], dd[~dd.hero]
        lo, hi = boot_ratio(hero.dose_daily_max.values, inc.dose_daily_max.values)
        trend = stats.spearmanr(dd.entry_year, np.log10(dd.dose_daily_max),
                                nan_policy="omit")
        rows.append({
            "ingredient": ing, "label": LABELS[ing], "unit": g.dose_unit.iloc[0],
            "n_labels": len(g), "n_with_dose": len(dd), "n_hero": len(hero),
            "median_daily": dd.dose_daily_max.median(),
            "p10_daily": dd.dose_daily_max.quantile(.1),
            "p90_daily": dd.dose_daily_max.quantile(.9),
            "dispersion_p90_p10": dd.dose_daily_max.quantile(.9) /
            dd.dose_daily_max.quantile(.1),
            "hero_median_daily": hero.dose_daily_max.median(),
            "incidental_median_daily": inc.dose_daily_max.median(),
            "hero_ratio": hero.dose_daily_max.median() /
            inc.dose_daily_max.median(),
            "hero_ratio_lo": lo, "hero_ratio_hi": hi,
            "ref": REF[ing][0], "ref_label": REF[ing][1],
            "median_ref_multiple": dd.dose_daily_max.median() / REF[ing][0],
            "hero_ref_multiple": hero.dose_daily_max.median() / REF[ing][0],
            "p90_ref_multiple": dd.dose_daily_max.quantile(.9) / REF[ing][0],
            "pct_no_dose": 100 * g.dose_per_serving.isna().mean(),
            "pct_blend": 100 * g.has_proprietary_blend.mean(),
            "pct_name_dose_hero": 100 * g[g.hero].name_dose.mean(),
            "pct_over_ul": 100 * (dd.dose_daily_max > UL[ing]).mean()
            if ing in UL else np.nan,
            "pct_hero_over_ul": 100 * (hero.dose_daily_max > UL[ing]).mean()
            if ing in UL else np.nan,
            "trend_spearman": trend.statistic, "trend_p": trend.pvalue,
        })
    s = pd.DataFrame(rows).sort_values("hero_ratio", ascending=False)
    s.to_csv(os.path.join(ROOT, "data", "summary.csv"), index=False)

    # pooled model: log10 ref multiple ~ hero + form + blend + year + off-market
    # + ingredient fixed effects
    dd = d.dropna(subset=["entry_year"]).copy()
    dd["y"] = np.log10(dd.ref_multiple)
    feats = pd.DataFrame({
        "hero": dd.hero.astype(float),
        "gummy": (dd.form == "Gummy or Jelly").astype(float),
        "powder": (dd.form == "Powder").astype(float),
        "blend": dd.has_proprietary_blend.astype(float),
        "year_c": dd.entry_year - 2020,
        "off_market": dd.off_market.astype(float),
    })
    for ing in sorted(dd.ingredient.unique())[1:]:
        feats[f"ing_{ing}"] = (dd.ingredient == ing).astype(float)
    model = ols(feats.values, dd.y.values, list(feats.columns))

    # undisclosed-dose model (linear probability)
    clean["no_dose"] = clean.dose_per_serving.isna().astype(float)
    feats2 = pd.DataFrame({
        "botanical": clean.botanical.astype(float),
        "hero": clean.hero.astype(float),
        "blend": clean.has_proprietary_blend.astype(float),
    })
    model2 = ols(feats2.values, clean.no_dose.values, list(feats2.columns))

    mel = d[d.ingredient == "melatonin"]
    lines = []
    lines.append(f"labels sampled {len(df)}, with dose {df.dose_per_serving.notna().sum()}, "
                 f"dropped as transcription absurdities {len(dropped)}: "
                 + "; ".join(f"{r.ingredient} {r.product} {r.dose_per_serving}{r.dose_unit}"
                             for r in dropped.itertuples()))
    lines.append("\nHERO RATIO (median daily dose, hero vs incidental)")
    for r in s.itertuples():
        lines.append(f"  {r.label:14s} {r.hero_ratio:5.2f}x  "
                     f"[{r.hero_ratio_lo:.2f}, {r.hero_ratio_hi:.2f}]  "
                     f"hero {r.hero_median_daily:g} vs inc {r.incidental_median_daily:g} {r.unit} "
                     f"(n hero {r.n_hero})")
    lines.append(f"\npooled hero coefficient log10: {model['hero'][0]:.3f} "
                 f"(se {model['hero'][1]:.3f}, p {model['hero'][2]:.2g}) "
                 f"-> {10**model['hero'][0]:.2f}x, ingredient FE + form/blend/year/off-market")
    for k in ("gummy", "powder", "blend", "year_c", "off_market"):
        b, se, p = model[k]
        lines.append(f"  {k}: {b:+.3f} log10 (p {p:.3f})")
    lines.append("\nREFERENCE MULTIPLES (median daily / reference; hero; p90)")
    for r in s.sort_values("median_ref_multiple", ascending=False).itertuples():
        lines.append(f"  {r.label:14s} {r.median_ref_multiple:7.1f}x  hero {r.hero_ref_multiple:7.1f}x  "
                     f"p90 {r.p90_ref_multiple:7.1f}x   ref: {r.ref_label}")
    lines.append("\nUL EXCEEDANCE (daily max dose alone)")
    for r in s.dropna(subset=["pct_over_ul"]).itertuples():
        lines.append(f"  {r.label}: {r.pct_over_ul:.0f}% of products, "
                     f"{r.pct_hero_over_ul:.0f}% of hero products, over UL {UL[r.ingredient]}")
    lines.append(f"\nmelatonin: median {mel.dose_per_serving.median()} mg, "
                 f"<=0.5mg {100*(mel.dose_per_serving<=0.5).mean():.0f}%, "
                 f">=5mg {100*(mel.dose_per_serving>=5).mean():.0f}%, "
                 f">=10mg {100*(mel.dose_per_serving>=10).mean():.0f}% (n={len(mel)})")
    lines.append("\nNO DOSE DISCLOSED")
    for r in s.sort_values("pct_no_dose", ascending=False).itertuples():
        lines.append(f"  {r.label:14s} {r.pct_no_dose:4.0f}%  blend {r.pct_blend:.0f}%")
    lines.append(f"  botanical-ish {100*clean[clean.botanical].no_dose.mean():.0f}% vs "
                 f"nutrient/hormone {100*clean[~clean.botanical].no_dose.mean():.0f}%; "
                 f"LPM botanical coef {model2['botanical'][0]:+.3f} (p {model2['botanical'][2]:.2g}), "
                 f"hero {model2['hero'][0]:+.3f} (p {model2['hero'][2]:.3f}), "
                 f"blend {model2['blend'][0]:+.3f} (p {model2['blend'][2]:.3f})")
    lines.append("\nDISPERSION p90/p10 daily dose")
    for r in s.sort_values("dispersion_p90_p10", ascending=False).itertuples():
        lines.append(f"  {r.label:14s} {r.dispersion_p90_p10:5.1f}x")
    lines.append("\nTREND entry year vs log dose (Spearman)")
    for r in s.itertuples():
        lines.append(f"  {r.label:14s} rho {r.trend_spearman:+.2f} p {r.trend_p:.3f}")
    pooled = stats.spearmanr(dd.entry_year, dd.y - dd.groupby("ingredient").y.transform("median"))
    lines.append(f"  pooled within-ingredient rho {pooled.statistic:+.3f} p {pooled.pvalue:.3f}")
    lines.append(f"\ndose in product name: hero {100*clean[clean.hero].name_dose.mean():.0f}% "
                 f"vs incidental {100*clean[~clean.hero].name_dose.mean():.0f}%")
    text = "\n".join(lines)
    with open(os.path.join(ROOT, "findings.txt"), "w") as f:
        f.write(text + "\n")
    print(text)

    # ---- charts ----
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False})
    os.makedirs(os.path.join(ROOT, "charts"), exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4.6))
    ss = s.sort_values("hero_ratio")
    ax.barh(ss.label, ss.hero_ratio, color="#c2410c")
    ax.errorbar(ss.hero_ratio, ss.label,
                xerr=[ss.hero_ratio - ss.hero_ratio_lo,
                      ss.hero_ratio_hi - ss.hero_ratio],
                fmt="none", ecolor="#444", capsize=3, lw=1)
    ax.axvline(1, color="#444", lw=1)
    ax.set_xscale("log")
    ax.set_xlabel("Median daily dose: hero product / incidental product (x, log scale)")
    ax.set_title("Same molecule, bigger dose when it is the headline")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "charts", "01_hero_ratio.png"), dpi=200)

    fig, ax = plt.subplots(figsize=(8, 4.6))
    ss = s.sort_values("hero_ref_multiple")
    y = np.arange(len(ss))
    ax.barh(y, ss.hero_ref_multiple, color="#1d4ed8", label="Hero median")
    ax.scatter(ss.median_ref_multiple, y, color="#111", zorder=5, label="All median")
    ax.scatter(ss.p90_ref_multiple, y, color="#f59e0b", zorder=5, label="p90")
    ax.set_yticks(y, ss.label); ax.set_xscale("log"); ax.axvline(1, color="#444", lw=1)
    ax.set_xlabel("Daily dose / reference dose (x, log scale)")
    ax.set_title("How far the shelf sits from the reference dose")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "charts", "02_ref_multiple.png"), dpi=200)

    fig, ax = plt.subplots(figsize=(8, 4.6))
    ss = s.sort_values("pct_no_dose")
    colors = ["#15803d" if i in BOTANICAL else "#64748b" for i in ss.ingredient]
    ax.barh(ss.label, ss.pct_no_dose, color=colors)
    ax.set_xlabel("% of sampled labels with no disclosed dose for the ingredient")
    ax.set_title("Botanicals hide the dose; nutrients cannot (green = botanical-ish)")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "charts", "03_undisclosed.png"), dpi=200)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    counts = mel.dose_per_serving.value_counts().sort_index()
    ax.bar(counts.index.astype(str), counts.values, color="#7c3aed")
    ax.set_xlabel("Melatonin dose per serving (mg)"); ax.set_ylabel("Labels")
    ax.set_title("Melatonin: the physiologic dose is 0.3 mg; the shelf starts at 1")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "charts", "04_melatonin.png"), dpi=200)


if __name__ == "__main__":
    main()
