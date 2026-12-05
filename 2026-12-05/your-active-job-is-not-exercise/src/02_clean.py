"""02_clean.py — build the analytic cohorts from NHANES 2011-2014 + linked mortality.

Cohort: employed adults 20-69 (OCD150 = 1 or 2, "working at a job or business"
or "with a job but not at work"), with a complete physical-activity
questionnaire (PAQ). Two analytic samples:
  A — biomarker cross-section: + complete core biomarkers
      (SBP, resting pulse, BMI, waist, HbA1c, HDL, total cholesterol)
  B — mortality: + complete covariates (age, sex, race, education, income,
      BMI, smoking, baseline CVD/cancer), linked to death records through
      Dec 31, 2019 (NCHS public-use LMF)
  C — fasting labs (subset of A): fasting triglycerides + fasting glucose

Activity domains (GPAQ-based PAQ, minutes/week, capped at 16 h/day):
  work_met    = 8 * vigorous-work min + 4 * moderate-work min
  leis_met    = 8 * vigorous-leisure min + 4 * moderate-leisure min
  trans_met   = 4 * walk/bike-for-transport min
  total_met   = work + leisure + transport
  work_share  = work_met / total_met  (share of all activity that is work)
SAS special-missing artifact 5.4e-79 is treated as missing everywhere.
Codes 77/99 (don't know/refused) in day counts and 9999 in minutes are missing.

Mortality layout (SAS_ReadInProgramAllSurveys.sas, NHANES section):
  SEQN cols 1-6, ELIGSTAT col 15, MORTSTAT col 16, UCOD_LEADING cols 17-19,
  PERMTH_INT cols 43-45, PERMTH_EXM cols 46-48. MORTSTAT 1 = deceased.
  UCOD_LEADING "001" = diseases of heart, "005" = cerebrovascular.

Outputs: data/analytic.csv, data/sample_flow.json
"""
import json
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(BASE, "data", "raw")
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

ARTIFACT = 1e-70  # SAS special-missing value leaks through as ~5.4e-79


def read_xpt(name):
    return pd.read_sas(os.path.join(RAW, f"{name}.xpt"))


def load_mort(fname):
    return pd.read_fwf(
        os.path.join(RAW, fname),
        colspecs=[(0, 6), (14, 15), (15, 16), (16, 19), (42, 45), (45, 48)],
        names=["SEQN", "ELIGSTAT", "MORTSTAT", "UCOD_LEADING",
               "PERMTH_INT", "PERMTH_EXM"],
        dtype={"SEQN": int, "UCOD_LEADING": str},
    )


def clean_num(s, lo=None, hi=None):
    """Coerce to float, artifact -> NaN, out-of-range -> NaN."""
    s = pd.to_numeric(s, errors="coerce")
    s = s.where(s.abs() > ARTIFACT)
    if lo is not None:
        s = s.where(s >= lo)
    if hi is not None:
        s = s.where(s <= hi)
    return s


def domain_minutes(yes, days, mins):
    """Weekly minutes for one GPAQ domain. yes: 1=yes,2=no. Returns NaN if
    the yes/no answer is missing or days/minutes are missing when yes=1."""
    days = clean_num(days, 1, 7)
    mins = clean_num(mins, 10, 960)
    out = pd.Series(np.nan, index=yes.index, dtype=float)
    out[yes == 2] = 0.0
    m = (yes == 1) & days.notna() & mins.notna()
    out[m] = days[m] * mins[m]
    return out


flow = {}
frames = []
for suf, cyc in [("G", "2011-12"), ("H", "2013-14")]:
    demo = read_xpt(f"DEMO_{suf}")
    paq = read_xpt(f"PAQ_{suf}")
    ocq = read_xpt(f"OCQ_{suf}")
    bmx = read_xpt(f"BMX_{suf}")
    bpx = read_xpt(f"BPX_{suf}")
    biopro = read_xpt(f"BIOPRO_{suf}")
    ghb = read_xpt(f"GHB_{suf}")
    hdl = read_xpt(f"HDL_{suf}")
    trig = read_xpt(f"TRIGLY_{suf}")
    glu = read_xpt(f"GLU_{suf}")
    smq = read_xpt(f"SMQ_{suf}")
    mcq = read_xpt(f"MCQ_{suf}")
    alq = read_xpt(f"ALQ_{suf}")
    hsq = read_xpt(f"HSQ_{suf}")

    df = demo[["SEQN", "RIDAGEYR", "RIAGENDR", "RIDRETH3", "DMDEDUC2",
               "INDFMPIR", "WTMEC2YR"]].copy()
    df["cycle"] = cyc
    df = df.merge(ocq[["SEQN", "OCD150", "OCQ180", "OCD241"]], on="SEQN", how="left")
    df = df.merge(paq, on="SEQN", how="left")
    df = df.merge(bmx[["SEQN", "BMXBMI", "BMXWAIST"]], on="SEQN", how="left")
    df = df.merge(bpx[["SEQN", "BPXSY1", "BPXSY2", "BPXSY3",
                       "BPXDI1", "BPXDI2", "BPXDI3", "BPXPLS"]],
                  on="SEQN", how="left")
    df = df.merge(biopro[["SEQN", "LBXSCH", "LBXSGL"]], on="SEQN", how="left")
    df = df.merge(ghb[["SEQN", "LBXGH"]], on="SEQN", how="left")
    df = df.merge(hdl[["SEQN", "LBDHDD"]], on="SEQN", how="left")
    df = df.merge(trig[["SEQN", "LBXTR"]], on="SEQN", how="left")
    df = df.merge(glu[["SEQN", "LBXGLU"]], on="SEQN", how="left")
    df = df.merge(smq[["SEQN", "SMQ020", "SMQ040"]], on="SEQN", how="left")
    df = df.merge(mcq[["SEQN", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E",
                       "MCQ160F", "MCQ220"]], on="SEQN", how="left")
    df = df.merge(alq[["SEQN", "ALQ130"]], on="SEQN", how="left")
    df = df.merge(hsq[["SEQN", "HSD010"]], on="SEQN", how="left")
    frames.append(df)

df = pd.concat(frames, ignore_index=True)
flow["demo_20_69"] = int(((df.RIDAGEYR >= 20) & (df.RIDAGEYR <= 69)).sum())
df = df[(df.RIDAGEYR >= 20) & (df.RIDAGEYR <= 69)].copy()

# --- employment: OCD150 1 = working at a job/business, 2 = with a job ---
df["employed"] = df.OCD150.isin([1, 2])
flow["employed"] = int(df.employed.sum())
df = df[df.employed].copy()

# --- activity domains ---
df["work_vig_min"] = domain_minutes(df.PAQ605, df.PAQ610, df.PAD615)
df["work_mod_min"] = domain_minutes(df.PAQ620, df.PAQ625, df.PAD630)
df["trans_min"] = domain_minutes(df.PAQ635, df.PAQ640, df.PAD645)
df["leis_vig_min"] = domain_minutes(df.PAQ650, df.PAQ655, df.PAD660)
df["leis_mod_min"] = domain_minutes(df.PAQ665, df.PAQ670, df.PAD675)
df["sit_min_day"] = clean_num(df.PAD680, 0, 1440)

for c in ["work_vig_min", "work_mod_min", "trans_min", "leis_vig_min", "leis_mod_min"]:
    df[c] = df[c].clip(upper=6720)  # 16 h/day x 7 d, per domain

df["work_met"] = 8 * df.work_vig_min + 4 * df.work_mod_min
df["leis_met"] = 8 * df.leis_vig_min + 4 * df.leis_mod_min
df["trans_met"] = 4 * df.trans_min
df["total_met"] = df.work_met + df.leis_met + df.trans_met
df["work_share"] = df.work_met / df.total_met.replace(0, np.nan)
df["any_activity"] = df.total_met > 0

paq_complete = df[["work_met", "leis_met", "trans_met"]].notna().all(axis=1)
flow["paq_complete"] = int(paq_complete.sum())
df = df[paq_complete].copy()

# --- vitals / labs ---
df["sbp"] = df[["BPXSY1", "BPXSY2", "BPXSY3"]].apply(
    lambda r: pd.to_numeric(r, errors="coerce").where(
        lambda s: s.abs() > ARTIFACT).mean(), axis=1)
df["dbp"] = df[["BPXDI1", "BPXDI2", "BPXDI3"]].apply(
    lambda r: pd.to_numeric(r, errors="coerce").where(
        lambda s: s.abs() > ARTIFACT).mean(), axis=1)
df["pulse"] = clean_num(df.BPXPLS, 30, 200)
df["bmi"] = clean_num(df.BMXBMI, 12, 80)
df["waist"] = clean_num(df.BMXWAIST, 40, 200)
df["hba1c"] = clean_num(df.LBXGH, 3, 18)
df["hdl"] = clean_num(df.LBDHDD, 5, 200)
df["totchol"] = clean_num(df.LBXSCH, 50, 600)
df["fast_tg"] = clean_num(df.LBXTR, 10, 3000)
df["fast_glu"] = clean_num(df.LBXGLU, 40, 500)
df["srh"] = clean_num(df.HSD010, 1, 5)  # 1 excellent .. 5 poor

# --- covariates ---
df["age"] = df.RIDAGEYR
df["male"] = (df.RIAGENDR == 1).astype(int)
df["smoke_current"] = (df.SMQ040 == 1).astype(float)
df["smoke_current"] = df.smoke_current.where(df.SMQ020.notna())
df["smoke_ever"] = (df.SMQ020 == 1).astype(float)
df["drinks_day"] = clean_num(df.ALQ130, 0, 30)
df["educ"] = clean_num(df.DMDEDUC2, 1, 5)
df["income_pir"] = clean_num(df.INDFMPIR, 0, 5)
df["hours_worked"] = clean_num(df.OCQ180, 1, 120)
df["occupation_group"] = clean_num(df.OCD241, 1, 23)
df["cvd_baseline"] = df[["MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E",
                         "MCQ160F"]].eq(1).any(axis=1).astype(int)
df["cancer_baseline"] = (df.MCQ220 == 1).astype(int)
df["wt"] = df.WTMEC2YR / 2  # pooled 2-cycle MEC weight

# --- metabolic risk count (non-fasting version, 5 items) ---
df["risk_high_bp"] = ((df.sbp >= 130) | (df.dbp >= 85)).astype(float)
df["risk_low_hdl"] = np.where(df.male == 1, df.hdl < 40, df.hdl < 50).astype(float)
df["risk_high_a1c"] = (df.hba1c >= 5.7).astype(float)
df["risk_obese"] = (df.bmi >= 30).astype(float)
df["risk_big_waist"] = np.where(
    df.male == 1, df.waist > 102, df.waist > 88).astype(float)
risk_cols = ["risk_high_bp", "risk_low_hdl", "risk_high_a1c",
             "risk_obese", "risk_big_waist"]
df["risk_count"] = df[risk_cols].sum(axis=1, min_count=5)

# --- mortality linkage ---
mort = pd.concat([
    load_mort("NHANES_2011_2012_MORT_2019_PUBLIC.dat"),
    load_mort("NHANES_2013_2014_MORT_2019_PUBLIC.dat"),
], ignore_index=True)
mort["died"] = (pd.to_numeric(mort.MORTSTAT, errors="coerce") == 1).astype(int)
mort["fu_months"] = pd.to_numeric(mort.PERMTH_INT, errors="coerce")
mort["cvd_death"] = mort.UCOD_LEADING.isin(["001", "005"]).astype(int)
mort["cancer_death"] = (mort.UCOD_LEADING == "002").astype(int)
df = df.merge(mort[["SEQN", "ELIGSTAT", "died", "fu_months",
                    "cvd_death", "cancer_death"]], on="SEQN", how="left")
flow["mortality_linked"] = int(df.ELIGSTAT.eq(1).sum())

# --- analytic samples ---
core_bio = ["sbp", "pulse", "bmi", "waist", "hba1c", "hdl", "totchol"]
covs = ["age", "male", "RIDRETH3", "educ", "income_pir", "bmi",
        "smoke_current", "cvd_baseline", "cancer_baseline"]
df["sample_A"] = df[core_bio].notna().all(axis=1)
df["sample_B"] = df[covs].notna().all(axis=1) & df.ELIGSTAT.eq(1) & df.fu_months.notna()
df["sample_C"] = df.sample_A & df[["fast_tg", "fast_glu"]].notna().all(axis=1)
flow["sample_A_biomarkers"] = int(df.sample_A.sum())
flow["sample_B_mortality"] = int(df.sample_B.sum())
flow["sample_C_fasting"] = int(df.sample_C.sum())
flow["deaths_in_B"] = int(df.loc[df.sample_B, "died"].sum())
flow["cvd_deaths_in_B"] = int(df.loc[df.sample_B, "cvd_death"].sum())

keep = ["SEQN", "cycle", "age", "male", "RIDRETH3", "educ", "income_pir",
        "wt", "hours_worked", "occupation_group",
        "work_vig_min", "work_mod_min", "trans_min", "leis_vig_min", "leis_mod_min",
        "work_met", "leis_met", "trans_met", "total_met", "work_share",
        "any_activity", "sit_min_day",
        "sbp", "dbp", "pulse", "bmi", "waist", "hba1c", "hdl", "totchol",
        "fast_tg", "fast_glu", "srh", "risk_count",
        "smoke_current", "smoke_ever", "drinks_day",
        "cvd_baseline", "cancer_baseline",
        "died", "fu_months", "cvd_death", "cancer_death",
        "sample_A", "sample_B", "sample_C"]
df[keep].to_csv(os.path.join(DATA, "analytic.csv"), index=False)
with open(os.path.join(DATA, "sample_flow.json"), "w") as f:
    json.dump(flow, f, indent=2)
print(json.dumps(flow, indent=2))
print("analytic rows:", len(df))
