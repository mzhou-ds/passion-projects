"""Analysis: hyphenation, identity vs language vs visibility, cities, age.

Inputs:
  output/origin_by_generation.csv  (from src/parse.py: table 98-10-0338-01)
  output/origin_by_generation_age.csv
  data/ca_vm.csv, data/ca_retention.csv (parsed 2021 Census tables 98-10-0324-01
  and 98-10-0325-01, copied from the 2026-11-19 retention-gap build)

Outputs: output/findings.json + output/*.csv tables (one per finding).
"""
import json
import pandas as pd

GENS = ["First generation", "Second generation", "Third generation or more"]
GEN_SHORT = {"First generation": "1st gen", "Second generation": "2nd gen",
             "Third generation or more": "3rd+ gen"}
COMPARISON = ["Chinese", "Filipino", "Japanese", "Korean", "Vietnamese",
              "Indian (India)", "Italian", "German", "Irish"]

df = pd.read_csv("output/origin_by_generation.csv")
df = df[df["generation"].isin(GENS)]
age = pd.read_csv("output/origin_by_generation_age.csv")
age = age[age["generation"].isin(GENS)]
vm = pd.read_csv("data/ca_vm.csv")
ret = pd.read_csv("data/ca_retention.csv")
vm_tot = (vm[vm["age"] == "Total - Age"]
          .set_index(["geography", "generation"])["chinese_visible_minority"])
mt = (ret.set_index(["geography", "generation"])["chinese_mt"])

findings = {}


def pct(x):
    return round(100 * x, 1)


# ---- 1. Hyphenation league table (Canada) -------------------------------
ca = df[df["geo"] == "Canada"].set_index(["origin", "generation"])
league = pd.DataFrame({
    g: [pct(ca.loc[(o, g), "multiple"] / ca.loc[(o, g), "total"])
        for o in COMPARISON] for g in GENS}, index=COMPARISON)
league.columns = [GEN_SHORT[g] for g in GENS]
league["gen1->gen3 (pts)"] = (league["3rd+ gen"] - league["1st gen"]).round(1)
league.to_csv("output/league_table.csv")
findings["league_table"] = league.round(1).to_dict(orient="index")

# ---- 2. Identity vs language vs visibility (Canada) ----------------------
rows = []
for g in GENS:
    vm_n = int(vm_tot[("Canada", g)])
    org = int(ca.loc[("Chinese", g), "total"])
    org_single = int(ca.loc[("Chinese", g), "single"])
    org_multi = int(ca.loc[("Chinese", g), "multiple"])
    mt_n = int(mt[("Canada", g)])
    rows.append({
        "generation": GEN_SHORT[g],
        "visible_minority_chinese": vm_n,
        "report_chinese_origin": org,
        "origin_as_pct_of_vm": round(100 * org / vm_n, 1),
        "chinese_only_origin": org_single,
        "chinese_plus_other_origin": org_multi,
        "hyphenation_pct": pct(org_multi / org),
        "chinese_mother_tongue": mt_n,
        "language_as_pct_of_vm": pct(mt_n / vm_n),
    })
identity = pd.DataFrame(rows)
identity.to_csv("output/identity_vs_language.csv", index=False)
findings["identity_vs_language"] = identity.to_dict(orient="records")

# ---- 3. Chinese hyphenation by city --------------------------------------
city = (df[df["origin"] == "Chinese"]
        .pivot(index="geo", columns="generation", values="hyphenation") * 100)
city = city[GENS].round(1)
city.columns = [GEN_SHORT[g] for g in GENS]
city["2nd-gen N"] = [int(ca.loc[("Chinese", g), "total"]) if False else
                     int(df[(df["geo"] == geo) & (df["origin"] == "Chinese")
                            & (df["generation"] == "Second generation")]["total"].iloc[0])
                     for geo in city.index]
city = city.sort_values("2nd gen")
city.to_csv("output/chinese_hyphenation_by_city.csv")
findings["chinese_hyphenation_by_city"] = city.round(1).to_dict(orient="index")

# ---- 4. Age gradient within generation (Canada, Chinese) ------------------
age_ch = age[(age["origin"] == "Chinese")].copy()
age_pivot = (age_ch.pivot(index="age", columns="generation", values="hyphenation") * 100)
age_pivot = age_pivot.reindex([
    "0 to 14 years", "15 to 24 years", "25 to 34 years", "35 to 44 years",
    "45 to 54 years", "55 to 64 years", "65 to 74 years", "75 years and over"])
age_pivot = age_pivot[GENS].round(1)
age_pivot.columns = [GEN_SHORT[g] for g in GENS]
age_pivot.to_csv("output/chinese_hyphenation_by_age.csv")
findings["chinese_hyphenation_by_age"] = age_pivot.to_dict(orient="index")

# ---- 5. "Canadian" as an origin, by generation (whole population) ---------
can = df[df["origin"] == "Canadian"].set_index(["geo", "generation"])
tot = df[df["origin"] == "Total - Ethnic or cultural origin"].set_index(["geo", "generation"])
can_rows = []
for g in GENS:
    can_rows.append({
        "generation": GEN_SHORT[g],
        "report_canadian_origin_pct": pct(can.loc[("Canada", g), "total"] / tot.loc[("Canada", g), "total"]),
        "report_canadian_n": int(can.loc[("Canada", g), "total"]),
    })
can_df = pd.DataFrame(can_rows)
can_df.to_csv("output/canadian_origin_by_generation.csv", index=False)
findings["canadian_origin_by_generation"] = can_df.to_dict(orient="records")
# Overall multiple-response rate by generation (all origins)
findings["overall_multiple_pct"] = {
    GEN_SHORT[g]: pct(tot.loc[("Canada", g), "multiple"] / tot.loc[("Canada", g), "total"])
    for g in GENS}

# ---- 6. Hong Konger / Taiwanese / Québécois ------------------------------
for origin in ["Hong Konger", "Taiwanese"]:
    sub = df[(df["geo"] == "Canada") & (df["origin"] == origin)]
    findings[origin.lower().replace(" ", "_")] = {
        GEN_SHORT[g]: int(sub[sub["generation"] == g]["total"].iloc[0]) for g in GENS}
qbc = df[(df["geo"] == "Montreal") & (df["origin"] == "Québécois")]
findings["quebecois_montreal"] = {
    GEN_SHORT[g]: int(qbc[qbc["generation"] == g]["total"].iloc[0]) for g in GENS}
can_mtl = df[(df["geo"] == "Montreal") & (df["origin"] == "Canadian")]
findings["canadian_montreal"] = {
    GEN_SHORT[g]: int(can_mtl[can_mtl["generation"] == g]["total"].iloc[0]) for g in GENS}
mtl_tot = df[(df["geo"] == "Montreal") & (df["origin"] == "Total - Ethnic or cultural origin")]
findings["montreal_population"] = {
    GEN_SHORT[g]: int(mtl_tot[mtl_tot["generation"] == g]["total"].iloc[0]) for g in GENS}

# ---- 7. Identity vs language by city (gen 3) -----------------------------
city_rows = []
for geo in ["Canada", "Toronto", "Vancouver", "Montreal", "Calgary", "Edmonton", "Ottawa-Gatineau"]:
    try:
        vm3 = int(vm_tot[(geo, "Third generation or more")])
        mt3 = int(mt[(geo, "Third generation or more")])
    except KeyError:
        continue
    org3 = int(df[(df["geo"] == geo) & (df["origin"] == "Chinese")
                  & (df["generation"] == "Third generation or more")]["total"].iloc[0])
    city_rows.append({"geo": geo, "vm_gen3": vm3, "origin_gen3": org3,
                      "origin_as_pct_of_vm": round(100 * org3 / vm3, 1),
                      "mt_gen3": mt3, "language_as_pct_of_vm": pct(mt3 / vm3)})
city_id = pd.DataFrame(city_rows)
city_id.to_csv("output/identity_vs_language_by_city.csv", index=False)
findings["identity_vs_language_by_city"] = city_id.to_dict(orient="records")

with open("output/findings.json", "w") as f:
    json.dump(findings, f, indent=2)

print("== LEAGUE TABLE (hyphenation %, Canada) ==")
print(league)
print("\n== IDENTITY VS LANGUAGE (Canada) ==")
print(identity.to_string(index=False))
print("\n== CHINESE HYPHENATION BY CITY ==")
print(city)
print("\n== AGE GRADIENT (Chinese, Canada) ==")
print(age_pivot)
print("\n== CANADIAN ORIGIN BY GENERATION ==")
print(can_df.to_string(index=False))
print("\nOverall multiple-response % by generation:", findings["overall_multiple_pct"])
print("\nHong Konger:", findings["hong_konger"], "| Taiwanese:", findings["taiwanese"])
print("\n== IDENTITY VS LANGUAGE, GEN 3, BY CITY ==")
print(city_id.to_string(index=False))
