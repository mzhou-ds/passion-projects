"""Assimilation is generational, not residential (build #97, nutrition).

Question: how fast does an immigrant's diet converge to the US-born
reference diet as years in the US accumulate, nutrient by nutrient --
and how does 30 years of residence compare with one generation
(US-born co-ethnics)?

Data: NHANES 2011-2018 (first cycles with a non-Hispanic Asian
category), adults 20-79, reliable day-1 recall, 500-6000 kcal.
Nutrients are densities per 1,000 kcal so composition is separated
from total intake; kcal and BMI are tracked separately.

Main model (survey-weighted OLS, weights = WTDRD1/4 pooled cycles):
  nutrient ~ group + years-in-US slope (foreign-born Asian, Hispanic)
             + group-specific age quadratic + sex + cycle
Groups: White US-born (reference), Asian US/FB, Hispanic US/FB,
Black US/FB. From it, per nutrient and ethnicity:
  gap0        foreign-born gap vs White US-born at arrival (years=0),
              evaluated at age 45
  slope/decade, years-to-close = -gap0/slope (linear clock)
  pct closed after 30 years of residence
  pct closed in the US-born generation
Uncertainty: PSU bootstrap (resample PSUs within cycle x stratum,
the NHANES design variables SDMVSTRA/SDMVPSU), 1,000 reps.

Supporting pieces: age/sex-standardized means by duration bin and by
age at arrival; food-group (FNDDS first-two-digits) decomposition of
kcal/sodium/fiber/sugar/caffeine; sensitivities (shared age curve,
+education/income, day-2 recall, log-years, ages 35-64).
"""
import json
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RAW = os.path.join(DATA, "raw")
os.makedirs(DATA, exist_ok=True)
rng = np.random.default_rng(20261215)

CYCLES = {2011: "G", 2013: "H", 2015: "I", 2017: "J"}
# DMDYRSUS recode (NHANES codebook): 1 <1y, 2 1-<5, 3 5-<10, 4 10-<15,
# 5 15-<20, 6 20-<30, 7 30-<40, 8 40-<50, 9 50+. Midpoints used.
YRS_MID = {1: 0.5, 2: 3, 3: 7.5, 4: 12.5, 5: 17.5, 6: 25, 7: 35, 8: 45, 9: 55}

# nutrient name -> (day-total variable stem, unit per 1,000 kcal)
NUTRIENTS = {
    "protein": ("PROT", "g"), "sugar": ("SUGR", "g"), "fiber": ("FIBE", "g"),
    "satfat": ("SFAT", "g"), "sodium": ("SODI", "mg"),
    "potassium": ("POTA", "mg"), "alcohol": ("ALCO", "g"),
    "caffeine": ("CAFF", "mg"), "calcium": ("CALC", "mg"),
    "folate": ("FF", "mcg food folate"),
}
GROUPS = ["White_US", "Asian_US", "Asian_FB", "Hisp_US", "Hisp_FB",
          "Black_US", "Black_FB"]


def load_people(day=1):
    frames = []
    for year, sfx in CYCLES.items():
        demo = pd.read_sas(os.path.join(RAW, f"DEMO_{sfx}.xpt"), format="xport")
        tot = pd.read_sas(os.path.join(RAW, f"DR{day}TOT_{sfx}.xpt"),
                          format="xport")
        bmx = pd.read_sas(os.path.join(RAW, f"BMX_{sfx}.xpt"), format="xport")
        d = demo.merge(tot, on="SEQN", how="inner", suffixes=("", "_t"))
        d = d.merge(bmx[["SEQN", "BMXBMI"]], on="SEQN", how="left")
        d["cycle"] = sfx
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    p = f"DR{day}"
    a = df[(df.RIDAGEYR >= 20) & (df.RIDAGEYR <= 79)
           & (df[f"{p}DRSTZ"] == 1)
           & (df[f"{p}TKCAL"] >= 500) & (df[f"{p}TKCAL"] <= 6000)].copy()
    wcol = "WTDRD1" if day == 1 else "WTDR2D"
    a = a[a[wcol] > 0].copy()
    a["weight"] = a[wcol] / len(CYCLES)
    a["yrs"] = a.DMDYRSUS.map(YRS_MID)
    a["arr_age"] = a.RIDAGEYR - a.yrs
    base = {6: "Asian", 1: "Hisp", 2: "Hisp", 3: "White", 4: "Black"}
    a["grp"] = [base.get(r, "Other") + ("_US" if b == 1 else "_FB")
                for r, b in zip(a.RIDRETH3, a.DMDBORN4)]
    a = a[a.grp.isin(GROUPS)].copy()
    a["kcal"] = a[f"{p}TKCAL"]
    for name, (stem, _) in NUTRIENTS.items():
        a[name] = a[f"{p}T{stem}"] / a.kcal * 1000
    a["bmi"] = a.BMXBMI
    a["age"] = a.RIDAGEYR
    a["female"] = (a.RIAGENDR == 2).astype(float)
    return a


def design(a, group_age=True, log_years=False, extra=None):
    """Design matrix; White_US at age 45 is the reference cell."""
    cols, names = [np.ones(len(a))], ["const"]
    for g in GROUPS[1:]:
        cols.append((a.grp == g).astype(float).to_numpy()); names.append(g)
    for g in ["Asian_FB", "Hisp_FB"]:
        yrs = np.log1p(a.yrs.fillna(0)) if log_years else a.yrs.fillna(0) / 10
        cols.append(np.where(a.grp == g, yrs, 0.0)); names.append(g + "_yrs")
    age = ((a.age - 45) / 10).to_numpy()
    if group_age:
        for g in GROUPS:
            m = (a.grp == g).astype(float).to_numpy()
            cols += [age * m, age ** 2 * m]; names += [g + "_age", g + "_age2"]
    else:
        cols += [age, age ** 2]; names += ["age", "age2"]
    cols.append(a.female.to_numpy()); names.append("female")
    for c in "HIJ":
        cols.append((a.cycle == c).astype(float).to_numpy())
        names.append("cyc" + c)
    if extra is not None:
        for nm, col in extra:
            cols.append(np.asarray(col, dtype=float)); names.append(nm)
    return np.column_stack(cols), names


def wls(X, Y, w):
    XtWX = X.T @ (X * w[:, None])
    if Y.ndim == 1:
        return np.linalg.solve(XtWX, X.T @ (Y * w))
    return np.linalg.solve(XtWX, X.T @ (Y * w[:, None]))


def clock(beta, names, log_years=False):
    """Per ethnicity/nutrient gap-closure quantities from one fit."""
    b = dict(zip(names, beta))
    out = {}
    for eth in ["Asian", "Hisp"]:
        gap0 = b[eth + "_FB"]
        if log_years:
            gap30 = gap0 + b[eth + "_FB_yrs"] * np.log1p(30)
            slope_dec = b[eth + "_FB_yrs"] * (np.log1p(20) - np.log1p(10))
            close = np.nan
        else:
            slope_yr = b[eth + "_FB_yrs"] / 10
            gap30 = gap0 + 30 * slope_yr
            slope_dec = b[eth + "_FB_yrs"]
            close = (-gap0 / slope_yr if slope_yr != 0
                     and np.sign(slope_yr) != np.sign(gap0) else np.nan)
        out[eth] = {
            "gap0": gap0, "slope_per_decade": slope_dec,
            "years_to_close": close, "gap30": gap30,
            "gap_usborn": b[eth + "_US"],
            "pct_closed_30y": 100 * (1 - gap30 / gap0) if gap0 else np.nan,
            "pct_closed_gen2": (100 * (1 - b[eth + "_US"] / gap0)
                                if gap0 else np.nan),
        }
    out["white_ref"] = b["const"]
    return out


def fit_all(a, outcomes, **kw):
    X, names = design(a, **kw)
    res = {}
    for k in outcomes:
        mask = a[k].notna().to_numpy()
        beta = wls(X[mask], a[k].to_numpy(float)[mask], a.weight.to_numpy()[mask])
        res[k] = clock(beta, names, log_years=kw.get("log_years", False))
    return res


def summarize(res, outcomes):
    """Median pct-closed across nutrients with a non-trivial arrival gap
    (|gap0| >= 10% of the White reference level). kcal/BMI excluded."""
    summ = {}
    for eth in ["Asian", "Hisp"]:
        keep = [k for k in outcomes
                if abs(res[k][eth]["gap0"]) >= 0.10 * abs(res[k]["white_ref"])]
        summ[eth] = {
            "nutrients_kept": keep,
            "median_pct_closed_30y": float(np.median(
                [res[k][eth]["pct_closed_30y"] for k in keep])),
            "median_pct_closed_gen2": float(np.median(
                [res[k][eth]["pct_closed_gen2"] for k in keep])),
            "median_years_to_close": float(np.nanmedian(
                [res[k][eth]["years_to_close"] for k in keep])),
        }
    return summ


def bootstrap(a, outcomes, reps=1000):
    """PSU bootstrap within cycle x stratum (NHANES design)."""
    X, names = design(a)
    Y = np.column_stack([a[k].to_numpy(float) for k in outcomes])
    w = a.weight.to_numpy()
    strata = (a.cycle.astype(str) + "_" + a.SDMVSTRA.astype(str)).to_numpy()
    psu = (strata + "_" + a.SDMVPSU.astype(str)).to_numpy()
    psu_ids, psu_code = np.unique(psu, return_inverse=True)
    psu_stratum = {}
    for pid, s in zip(psu_ids, strata[np.unique(psu_code, return_index=True)[1]]):
        psu_stratum.setdefault(s, []).append(pid)
    psu_index = {pid: i for i, pid in enumerate(psu_ids)}
    draws = []
    for _ in range(reps):
        mult_psu = np.zeros(len(psu_ids))
        for s, pids in psu_stratum.items():
            pick = rng.choice(pids, size=len(pids), replace=True)
            for pid in pick:
                mult_psu[psu_index[pid]] += 1
        mult = mult_psu[psu_code]
        ww = w * mult
        beta = wls(X, Y, ww)  # outcomes have no missing in main sample
        draws.append({k: clock(beta[:, j], names)
                      for j, k in enumerate(outcomes)})
    return draws


def ci(vals):
    v = np.array([x for x in vals if np.isfinite(x)], dtype=float)
    if len(v) < 50:
        return [None, None]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


# ---- standardized subgroup means -------------------------------------------
def standardized(a, subgroups, outcomes, ref_mask, age_lo=20, age_hi=79):
    """Age-band x sex standardization to the White US-born distribution.
    Cells with n<10 in a subgroup fall back to the age-band mean."""
    d = a[(a.age >= age_lo) & (a.age <= age_hi)].copy()
    d["band"] = pd.cut(d.age, [19, 34, 49, 64, 79], labels=[0, 1, 2, 3])
    ref = d[ref_mask(d)]
    cellw = ref.groupby(["band", "female"], observed=True).weight.sum()
    cellw = (cellw / cellw.sum()).to_dict()
    rows = []
    for name, mask in subgroups.items():
        sub = d[mask(d)]
        row = {"subgroup": name, "n": int(len(sub)),
               "mean_age": float(np.average(sub.age, weights=sub.weight))}
        for k in outcomes:
            total = 0.0
            for (band, fem), cw in cellw.items():
                cell = sub[(sub.band == band) & (sub.female == fem)
                           & sub[k].notna()]
                if len(cell) < 10:
                    cell = sub[(sub.band == band) & sub[k].notna()]
                if len(cell) == 0:
                    total = np.nan
                    break
                total += cw * np.average(cell[k], weights=cell.weight)
            row[k] = total
        rows.append(row)
    return pd.DataFrame(rows)


# ---- food-group decomposition ----------------------------------------------
FOOD_GROUPS = {
    11: "Milk, yogurt", 12: "Cream", 13: "Milk desserts", 14: "Cheese",
    20: "Meat (unspec.)", 21: "Beef", 22: "Pork", 23: "Lamb, game",
    24: "Poultry", 25: "Cured meats", 26: "Fish, shellfish",
    27: "Meat mixtures", 28: "Frozen meals, soups", 31: "Eggs",
    32: "Egg mixtures", 33: "Egg substitutes", 41: "Legumes", 42: "Nuts",
    43: "Seeds", 44: "Carob", 50: "Flour, mixes", 51: "Yeast breads",
    52: "Quick breads", 53: "Cakes, cookies, pies", 54: "Crackers, snacks",
    55: "Pancakes, other grains", 56: "Pasta, rice, cooked cereals",
    57: "Dry cereals", 58: "Grain mixtures", 59: "Meat substitutes",
    61: "Citrus fruit, juice", 62: "Dried fruit", 63: "Other fruit",
    64: "Fruit juice", 67: "Baby fruit", 71: "Potatoes, starchy veg",
    72: "Dark-green veg", 73: "Orange veg", 74: "Tomatoes",
    75: "Other vegetables", 76: "Baby vegetables", 77: "Veg with meat",
    78: "Vegetable mixtures", 81: "Fats", 82: "Oils",
    83: "Salad dressings", 89: "Sandwich/veg add-ons",
    91: "Sugars, sweets", 92: "Nonalcoholic beverages",
    93: "Alcoholic beverages", 94: "Water",
    95: "Nutrition/energy drinks", 99: "Ingredient codes",
}
ITEM_NUTS = {"kcal": "DR1IKCAL", "sodium": "DR1ISODI", "fiber": "DR1IFIBE",
             "sugar": "DR1ISUGR", "caffeine": "DR1ICAFF"}


def food_decomposition(a, subgroups):
    people = a[["SEQN", "cycle", "grp", "yrs", "age", "female",
                "weight"]].copy()
    cols = ["SEQN", "DR1IFDCD"] + list(ITEM_NUTS.values())
    items = []
    for sfx in CYCLES.values():
        chunks = [ch[cols] for ch in pd.read_sas(
            os.path.join(RAW, f"DR1IFF_{sfx}.xpt"), format="xport",
            chunksize=20000)]
        d = pd.concat(chunks, ignore_index=True)
        d["cycle"] = sfx
        items.append(d)
    it = pd.concat(items, ignore_index=True).merge(
        people, on=["SEQN", "cycle"], how="inner")
    it["g2"] = (it.DR1IFDCD // 1_000_000).astype(int)
    it["label"] = it.g2.map(FOOD_GROUPS).fillna("Other codes")
    out = {}
    for nut, col in ITEM_NUTS.items():
        person = (it.groupby(["SEQN", "cycle", "label"])[col].sum()
                  .unstack(fill_value=0).reset_index())
        merged = people.merge(person, on=["SEQN", "cycle"], how="left")
        labels = [c for c in person.columns if c not in ("SEQN", "cycle")]
        merged[labels] = merged[labels].fillna(0)
        tab = standardized(merged.assign(band_age=merged.age), subgroups,
                           labels, lambda d: d.grp == "White_US")
        out[nut] = tab
    return out


def main():
    a = load_people(day=1)
    outcomes = list(NUTRIENTS)
    print("main sample", len(a), a.grp.value_counts().to_dict())

    slim = a[["SEQN", "cycle", "grp", "age", "female", "yrs", "arr_age",
              "weight", "kcal", "bmi"] + outcomes].copy()
    slim.to_csv(os.path.join(DATA, "people.csv"), index=False)

    main_res = fit_all(a, outcomes + ["kcal", "bmi"])
    summ = summarize(main_res, outcomes)
    print(json.dumps(summ, indent=1))

    draws = bootstrap(a, outcomes, reps=1000)
    rows = []
    for k in outcomes + ["kcal", "bmi"]:
        for eth in ["Asian", "Hisp"]:
            r = dict(main_res[k][eth])
            r.update({"nutrient": k, "ethnicity": eth,
                      "white_ref": main_res[k]["white_ref"]})
            if k in outcomes:
                for q in ["gap0", "slope_per_decade", "pct_closed_30y",
                          "pct_closed_gen2", "years_to_close"]:
                    r[q + "_ci"] = ci([d[k][eth][q] for d in draws])
            rows.append(r)
    clock_df = pd.DataFrame(rows)
    clock_df.to_csv(os.path.join(DATA, "assimilation_clock.csv"), index=False)

    boot_summ = {}
    for eth in ["Asian", "Hisp"]:
        keep = summ[eth]["nutrients_kept"]
        for q in ["pct_closed_30y", "pct_closed_gen2"]:
            vals = [np.median([d[k][eth][q] for k in keep]) for d in draws]
            boot_summ[f"{eth}_{q}_ci"] = ci(vals)
    summary = {"n": int(len(a)),
               "group_n": {g: int((a.grp == g).sum()) for g in GROUPS},
               "main": summ, "bootstrap_ci": boot_summ}
    with open(os.path.join(DATA, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=float)

    # duration-bin and arrival-age standardized means
    subs = {"White_US": lambda d: d.grp == "White_US"}
    for eth in ["Asian", "Hisp"]:
        subs[eth + "_US"] = (lambda e: lambda d: d.grp == e + "_US")(eth)
        for lo, hi, lab in [(0, 5, "<5y"), (5, 10, "5-10y"), (10, 20, "10-20y"),
                            (20, 30, "20-30y"), (30, 99, "30y+")]:
            subs[f"{eth}_FB_{lab}"] = (
                lambda e, lo, hi: lambda d: (d.grp == e + "_FB")
                & (d.yrs >= lo) & (d.yrs < hi))(eth, lo, hi)
    dur = standardized(a, subs, outcomes + ["kcal", "bmi"],
                       lambda d: d.grp == "White_US")
    dur.to_csv(os.path.join(DATA, "duration_bins.csv"), index=False)
    print(dur[["subgroup", "n", "fiber", "sodium", "caffeine", "bmi"]]
          .round(2).to_string())

    arr_subs = {"White_US": lambda d: d.grp == "White_US"}
    for eth in ["Asian", "Hisp"]:
        arr_subs[eth + "_US"] = (lambda e: lambda d: d.grp == e + "_US")(eth)
        for lo, hi, lab in [(0, 18, "arr<18"), (18, 30, "arr18-29"),
                            (30, 99, "arr30+")]:
            arr_subs[f"{eth}_FB_{lab}"] = (
                lambda e, lo, hi: lambda d: (d.grp == e + "_FB")
                & (d.arr_age >= lo) & (d.arr_age < hi))(eth, lo, hi)
    arr = standardized(a, arr_subs, outcomes + ["kcal", "bmi"],
                       lambda d: d.grp == "White_US", age_lo=25, age_hi=54)
    arr.to_csv(os.path.join(DATA, "arrival_age.csv"), index=False)
    print(arr[["subgroup", "n", "fiber", "sodium", "caffeine", "bmi"]]
          .round(2).to_string())

    # food-group decomposition (coarser subgroups for cell sizes)
    food_subs = {"White_US": lambda d: d.grp == "White_US"}
    for eth in ["Asian", "Hisp"]:
        food_subs[eth + "_US"] = (lambda e: lambda d: d.grp == e + "_US")(eth)
        food_subs[eth + "_FB<10y"] = (
            lambda e: lambda d: (d.grp == e + "_FB") & (d.yrs < 10))(eth)
        food_subs[eth + "_FB20y+"] = (
            lambda e: lambda d: (d.grp == e + "_FB") & (d.yrs >= 20))(eth)
    decomp = food_decomposition(a, food_subs)
    for nut, tab in decomp.items():
        tab.to_csv(os.path.join(DATA, f"food_groups_{nut}.csv"), index=False)

    # sensitivities
    sens = {}
    sens["shared_age"] = summarize(fit_all(a, outcomes, group_age=False),
                                   outcomes)
    sens["log_years"] = summarize(fit_all(a, outcomes, log_years=True),
                                  outcomes)
    sens["age35_64"] = summarize(
        fit_all(a[(a.age >= 35) & (a.age <= 64)], outcomes), outcomes)
    edu = []
    for lvl in [2, 3, 4, 5]:
        edu.append((f"edu{lvl}", (a.DMDEDUC2 == lvl).astype(float)))
    edu.append(("edu_missing", (~a.DMDEDUC2.isin([1, 2, 3, 4, 5]))
                .astype(float)))
    pir = a.INDFMPIR.copy()
    edu.append(("pir", pir.fillna(pir.median())))
    edu.append(("pir_missing", pir.isna().astype(float)))
    sens["plus_education_income"] = summarize(
        fit_all(a, outcomes, extra=edu), outcomes)
    a2 = load_people(day=2)
    sens["day2_recall"] = summarize(fit_all(a2, outcomes), outcomes)
    sens["day2_n"] = int(len(a2))
    with open(os.path.join(DATA, "sensitivities.json"), "w") as f:
        json.dump(sens, f, indent=1, default=float)
    print(json.dumps(sens, indent=1, default=float))


if __name__ == "__main__":
    main()
