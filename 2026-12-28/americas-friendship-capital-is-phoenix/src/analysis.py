"""America's friendship capital is Phoenix.

Build #110 (relationships). Uses Meta's Social Connectedness Index (SCI):
for every pair of US counties, scaled_sci is proportional to the probability
that a random Facebook user in county i and a random user in county j are
friends. SCI_ij = connections_ij / (users_i * users_j), rescaled.

Key derived quantities (assuming Facebook users are proportional to county
population, so users cancel):
  share_ij  = SCI_ij * pop_j / sum_k SCI_ik * pop_k
            = share of county i's friends who live in county j
  conn_ij   = SCI_ij * pop_i * pop_j  (proportional to total friendships)

Outputs derived CSVs + summary.json into ../data/.
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data"
summary = {}

# ---------------------------------------------------------------- county meta
gaz = pd.read_csv(RAW / "2024_Gaz_counties_national.txt", sep="\t", dtype={"GEOID": str})
gaz.columns = [c.strip() for c in gaz.columns]
for c in ["INTPTLAT", "INTPTLONG", "ALAND_SQMI"]:
    gaz[c] = pd.to_numeric(gaz[c], errors="coerce")

pop = pd.read_csv(RAW / "co-est2024.csv", encoding="latin1")
pop = pop[pop.SUMLEV == 50].copy()
pop["fips"] = pop.STATE.astype(str).str.zfill(2) + pop.COUNTY.astype(str).str.zfill(3)
pop["growth2020_24"] = pop.POPESTIMATE2024 / pop.ESTIMATESBASE2020 - 1
for label, cols in {
    "netmig_rate": ["NETMIG2021", "NETMIG2022", "NETMIG2023", "NETMIG2024"],
    "dommig_rate": ["DOMESTICMIG2021", "DOMESTICMIG2022", "DOMESTICMIG2023", "DOMESTICMIG2024"],
    "intmig_rate": ["INTERNATIONALMIG2021", "INTERNATIONALMIG2022",
                    "INTERNATIONALMIG2023", "INTERNATIONALMIG2024"],
}.items():
    pop[label] = pop[cols].sum(1) / pop.ESTIMATESBASE2020

meta = gaz.merge(pop[["fips", "POPESTIMATE2024", "growth2020_24", "netmig_rate",
                      "dommig_rate", "intmig_rate"]],
                 left_on="GEOID", right_on="fips", how="inner").reset_index(drop=True)
# inner join keeps the 50 states + DC (no PR/territories in pop estimates file)
n = len(meta)
idx = {g: i for i, g in enumerate(meta.GEOID)}
popv = meta.POPESTIMATE2024.values.astype(float)
names = (meta.NAME + ", " + meta.USPS).values
summary["n_counties"] = n

# ---------------------------------------------------------------- SCI matrix
sci = pd.read_csv(RAW / "us_counties.csv",
                  dtype={"user_region": str, "friend_region": str},
                  usecols=["user_region", "friend_region", "scaled_sci"])
sci = sci[sci.user_region.isin(idx) & sci.friend_region.isin(idx)]
S = np.zeros((n, n))
S[sci.user_region.map(idx), sci.friend_region.map(idx)] = sci.scaled_sci.values
assert np.abs(S - S.T).max() == 0, "SCI should be symmetric"
summary["sci_pairs_directed"] = int(len(sci))

W = S * popv[None, :]                       # friendship mass i -> j
valid = W.sum(1) > 0                        # 25 tiny counties are suppressed (all zero)
summary["n_suppressed_counties"] = int((~valid).sum())
share = np.divide(W, W.sum(1, keepdims=True), out=np.zeros_like(W),
                  where=W.sum(1, keepdims=True) > 0)
conn = S * popv[:, None] * popv[None, :]    # total-friendship proxy

lat, lon = np.radians(meta.INTPTLAT.values), np.radians(meta.INTPTLONG.values)
a = (np.sin((lat[:, None] - lat[None, :]) / 2) ** 2
     + np.cos(lat[:, None]) * np.cos(lat[None, :])
     * np.sin((lon[:, None] - lon[None, :]) / 2) ** 2)
D = 3958.8 * 2 * np.arcsin(np.sqrt(a))      # centroid distance, miles
st = meta.USPS.values
same_state = st[:, None] == st[None, :]

# ------------------------------------------------- overall friendship geography
iu = np.triu_indices(n, 1)
all_d = np.concatenate([D[iu], np.zeros(n)])
all_c = np.concatenate([conn[iu], np.diag(conn)])
o = np.argsort(all_d)
cw = np.cumsum(all_c[o]) / all_c.sum()
summary["friend_distance_quantiles_mi"] = {
    str(q): round(float(all_d[o][np.searchsorted(cw, q)]), 1) for q in [0.25, 0.5, 0.75, 0.9]}
undirected_total = conn[iu].sum() + np.diag(conn).sum()
summary["share_friendships_same_county"] = round(float(np.diag(conn).sum() / undirected_total), 4)
summary["share_friendships_same_state"] = round(
    float((conn[iu][same_state[iu]].sum() + np.diag(conn).sum()) / undirected_total), 4)
bands = [(0, 25), (25, 50), (50, 100), (100, 250), (250, 500), (500, 1000), (1000, 99999)]
summary["friendship_mass_by_distance"] = {
    f"{lo}-{hi}": round(float(conn[iu][(D[iu] >= lo) & (D[iu] < hi)].sum() / (conn.sum() / 2 + np.diag(conn).sum() / 2)), 4)
    for lo, hi in bands}

# ---------------------------------------------------------------- county stats
def wquantile(vals, w, q):
    oo = np.argsort(vals)
    return vals[oo][np.searchsorted(np.cumsum(w[oo]), q * w.sum())]

popshare = popv / popv.sum()
county = pd.DataFrame({
    "fips": meta.GEOID, "name": meta.NAME, "state": st, "pop": popv,
    "lat": meta.INTPTLAT, "lon": meta.INTPTLONG,
    "self_share": np.diag(share),
    "instate_share": (share * same_state).sum(1),
    "within50": (share * (D <= 50)).sum(1),
    "over500": (share * (D > 500)).sum(1),
    "over1000": (share * (D > 1000)).sum(1),
    "med_friend_dist": [wquantile(D[i], share[i], 0.5) if valid[i] else np.nan for i in range(n)],
    "p90_friend_dist": [wquantile(D[i], share[i], 0.9) if valid[i] else np.nan for i in range(n)],
    "mean_friend_dist": (share * D).sum(1),
    "degree_proxy": W.sum(1) / 1e9,   # proportional to avg Facebook friends per user
    "inbound_percap": (share * popv[:, None]).sum(0) / popv,
    # geography of opportunity: where Americans actually live relative to i
    "opp_within500": (D <= 500) @ popshare,
    "growth2020_24": meta.growth2020_24, "netmig_rate": meta.netmig_rate,
    "dommig_rate": meta.dommig_rate, "intmig_rate": meta.intmig_rate,
})
county["exp_over500"] = 1 - county.opp_within500
county.loc[~valid, ["self_share", "instate_share", "within50", "over500", "over1000",
                    "mean_friend_dist"]] = np.nan

chr_ = pd.read_csv(RAW / "chr2025.csv", low_memory=False, usecols=[
    "5-digit FIPS Code", "Median Household Income raw value", "Some College raw value",
    "% Rural raw value", "% 65 and Older raw value", "Unemployment raw value"])
chr_ = chr_.rename(columns={
    "5-digit FIPS Code": "fips", "Median Household Income raw value": "income",
    "Some College raw value": "somecollege", "% Rural raw value": "rural",
    "% 65 and Older raw value": "over65", "Unemployment raw value": "unemp"})
chr_["fips"] = chr_["fips"].astype(str).str.zfill(5)
for c in chr_.columns[1:]:
    chr_[c] = pd.to_numeric(chr_[c], errors="coerce")
county = county.merge(chr_, on="fips", how="left")
county["logpop"] = np.log(county["pop"])
county["logdens"] = np.log(county["pop"] / meta.ALAND_SQMI.values)

# ------------------------------------------------------------- hub breadth/depth
sh = share.copy()
np.fill_diagonal(sh, 0)
hub = pd.DataFrame({"fips": meta.GEOID, "name": names, "pop": popv})
for k in [1, 5, 10, 20]:
    top = np.argpartition(-sh, k, axis=1)[:, :k]
    cnt = pd.Series(top[valid].ravel()).value_counts()
    hub[f"top{k}_counties"] = [int(cnt.get(i, 0)) for i in range(n)]
best = sh.argmax(1)
hub["best_friend_counties"] = [int((best[valid] == i).sum()) for i in range(n)]
hub["best_friend_pop_m"] = [round(float(popv[valid & (best == i)].sum()) / 1e6, 2) for i in range(n)]
hub = hub.sort_values("top10_counties", ascending=False)
hub.to_csv(DATA / "hubs.csv", index=False)
summary["hub_top10"] = hub.head(10)[["name", "pop", "top1_counties", "top5_counties",
                                     "top10_counties", "top20_counties"]].to_dict("records")
nyc = [idx[f] for f in ["36061", "36047", "36081", "36005", "36085"]]
top10 = np.argpartition(-sh, 10, axis=1)[:, :10]
summary["nyc_boroughs_any_top10"] = int(sum(any(j in nyc for j in row) for row in top10[valid]))
mari = idx["04013"]
has_mari = np.array([mari in row for row in top10])
summary["maricopa_top10_by_state"] = (pd.Series(st[valid & has_mari])
                                      .value_counts().head(12).to_dict())
summary["maricopa_top10_counties_pop_m"] = round(float(popv[valid & has_mari].sum()) / 1e6, 1)

# top destinations per county (for explorer + spot checks)
top_dest = {}
for i in range(n):
    if not valid[i]:
        continue
    oo = np.argsort(-share[i])[:8]
    top_dest[meta.GEOID[i]] = [
        {"name": names[j], "share": round(float(share[i, j]), 4), "dist": int(D[i, j])}
        for j in oo]
(DATA / "top_destinations.json").write_text(json.dumps(top_dest))

# ---------------------------------------------------------- distance + border tax
d, ss, sm = D[iu], S[iu], same_state[iu]
decay = []
bins = [0, 10, 25, 50, 75, 100, 150, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 6000]
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (d >= lo) & (d < hi) & (ss > 0)
    decay.append({"lo": lo, "hi": hi, "n_pairs": int(m.sum()),
                  "median_sci": float(np.median(ss[m]))})
pd.DataFrame(decay).to_csv(DATA / "distance_decay.csv", index=False)
summary["distance_decay"] = decay

border = []
for lo, hi in [(5, 50), (50, 100), (100, 200), (200, 400), (400, 1000)]:
    m = (d >= lo) & (d < hi) & (ss > 0)
    bb = np.array([lo, (lo + hi) / 2, hi])
    bidx = np.digitize(d[m], bb) - 1
    X = np.zeros((m.sum(), 3))
    X[np.arange(m.sum()), bidx] = 1
    X[:, -1] = sm[m]
    beta, *_ = np.linalg.lstsq(X, np.log(ss[m]), rcond=None)
    border.append({"lo": lo, "hi": hi, "n_pairs": int(m.sum()),
                   "same_state_multiplier": round(float(np.exp(beta[-1])), 2)})
summary["border_tax_by_band"] = border

elastic = {}
for lo, hi in [(10, 100), (25, 250), (100, 1000), (500, 3000)]:
    m = (d >= lo) & (d < hi) & (ss > 0)
    X = np.column_stack([np.ones(m.sum()), np.log(d[m]), sm[m]])
    beta, *_ = np.linalg.lstsq(X, np.log(ss[m]), rcond=None)
    elastic[f"{lo}-{hi}"] = {"elasticity": round(float(beta[1]), 2),
                             "same_state_multiplier": round(float(np.exp(beta[2])), 2)}
summary["elasticity"] = elastic
# distance-equivalent of a state line at neighbour scale (10-100mi)
e = elastic["10-100"]
summary["state_line_distance_multiplier"] = round(
    e["same_state_multiplier"] ** (1 / abs(e["elasticity"])), 2)

# ------------------------------------------------------- radius model (who is far?)
sub = county[(county["pop"] > 20000) & (~county.state.isin(["AK", "HI"]))].dropna(
    subset=["income", "somecollege", "rural", "over65", "growth2020_24", "over500"]).copy()
feats = ["exp_over500", "logpop", "logdens", "income", "somecollege", "rural",
         "over65", "growth2020_24", "intmig_rate"]
X = np.column_stack([np.ones(len(sub))]
                    + [(sub[f] - sub[f].mean()) / sub[f].std() for f in feats])
beta, *_ = np.linalg.lstsq(X, sub.over500.values, rcond=None)
sub["pred_over500"] = X @ beta
sub["resid_over500"] = sub.over500 - sub.pred_over500
r2 = 1 - ((sub.over500 - sub.pred_over500) ** 2).sum() / ((sub.over500 - sub.over500.mean()) ** 2).sum()
summary["radius_model"] = {
    "n": int(len(sub)), "r2": round(float(r2), 3),
    "std_coefs": {f: round(float(b), 4) for f, b in zip(feats, beta[1:])},
    "resid_top": sub.nlargest(15, "resid_over500")[["name", "state", "pop", "over500",
                                                    "pred_over500", "resid_over500"]]
                 .round(3).to_dict("records"),
    "resid_bottom": sub.nsmallest(15, "resid_over500")[["name", "state", "pop", "over500",
                                                         "pred_over500", "resid_over500"]]
                    .round(3).to_dict("records"),
}
county = county.merge(sub[["fips", "pred_over500", "resid_over500"]], on="fips", how="left")

# ------------------------------------------------------------- state aggregates
states = sorted(set(st))
si = {s: k for k, s in enumerate(states)}
state_idx = np.array([si[s] for s in st])
M = np.zeros((len(states), len(states)))
for A in range(len(states)):
    rows = state_idx == A
    M[A] = np.bincount(state_idx, weights=(share[rows] * popv[rows, None]).sum(0),
                       minlength=len(states))
Mshare = M / M.sum(1, keepdims=True)
Ms = Mshare.copy()
np.fill_diagonal(Ms, 0)
state_df = pd.DataFrame({
    "state": states, "instate_share": np.diag(Mshare),
    "best_external_state": [states[j] for j in Ms.argmax(1)],
    "best_external_share": Ms.max(1),
    "pop": [popv[st == s].sum() for s in states]})
state_df.to_csv(DATA / "state_stats.csv", index=False)
summary["state_instate_top"] = state_df.nlargest(6, "instate_share").round(3).to_dict("records")
summary["state_instate_bottom"] = state_df.nsmallest(8, "instate_share").round(3).to_dict("records")

# --------------------------------------------------------------- long corridors
bin_edges = np.array([0, 25, 50, 100, 200, 400, 700, 1000, 1500, 2500, 6000])
bi = np.digitize(d, bin_edges) - 1
med = np.array([np.median(ss[(bi == b) & (ss > 0)]) for b in range(len(bin_edges) - 1)])
ratio = ss / med[bi]
rows = []
m = (d > 500) & (popv[iu[0]] > 100000) & (popv[iu[1]] > 100000) & (ss > 0)
for k in np.where(m)[0][np.argsort(-ratio[m])[:30]]:
    i, j = iu[0][k], iu[1][k]
    rows.append({"a": names[i], "b": names[j], "dist_mi": int(d[k]), "sci": int(ss[k]),
                 "x_distance_median": round(float(ratio[k]), 1)})
pd.DataFrame(rows).to_csv(DATA / "long_corridors.csv", index=False)
summary["long_corridors_top"] = rows[:12]
m2 = (d > 750) & (popv[iu[0]] > 250000) & (popv[iu[1]] > 250000)
summary["strongest_long_pairs"] = [
    {"a": names[iu[0][k]], "b": names[iu[1][k]], "dist_mi": int(d[k]), "sci": int(ss[k])}
    for k in np.where(m2)[0][np.argsort(-ss[m2])[:10]]]

# ------------------------------------------------- friendship regions (Louvain)
def louvain(adj, resolution=1.0, seed=1, max_passes=50):
    """Greedy modularity maximisation (first Louvain phase). adj: list of dicts."""
    rng = np.random.default_rng(seed)
    nn = len(adj)
    deg = np.array([sum(adj[i].values()) for i in range(nn)])
    m2 = deg.sum()
    comm = np.arange(nn)
    tot = {i: deg[i] for i in range(nn)}
    for _ in range(max_passes):
        moved = 0
        for i in rng.permutation(nn):
            ci = comm[i]
            w_to = defaultdict(float)
            for j, w in adj[i].items():
                if j != i:
                    w_to[comm[j]] += w
            tot[ci] -= deg[i]
            best_c = ci
            best_gain = w_to.get(ci, 0.0) - resolution * deg[i] * tot[ci] / m2
            for c, w in w_to.items():
                if c == ci:
                    continue
                gain = w - resolution * deg[i] * tot[c] / m2
                if gain > best_gain + 1e-12:
                    best_gain, best_c = gain, c
            comm[i] = best_c
            tot[best_c] = tot.get(best_c, 0) + deg[i]
            moved += best_c != ci
        if moved == 0:
            break
    uniq = {c: k for k, c in enumerate(sorted(set(comm)))}
    return np.array([uniq[c] for c in comm])

vidx = np.where(valid)[0]
pos = {g: p for p, g in enumerate(vidx)}
adj = {i: {} for i in range(len(vidx))}
for p, i in enumerate(vidx):
    row = conn[i].copy()
    row[i] = 0
    for j in np.argpartition(-row, 15)[:15]:
        if j in pos and row[j] > 0:
            q = pos[j]
            w = float(row[j])
            adj[p][q] = max(adj[p].get(q, 0), w)
            adj[q][p] = max(adj[q].get(p, 0), w)
comm = louvain([adj[i] for i in range(len(vidx))], resolution=0.1, seed=1)
region = np.full(n, -1)
region[vidx] = comm
county["friendship_region"] = region
reg = county[county.friendship_region >= 0].groupby("friendship_region").apply(
    lambda g: pd.Series({
        "n_counties": len(g), "pop_m": g["pop"].sum() / 1e6,
        "anchor": g.loc[g["pop"].idxmax(), "name"] + ", " + g.loc[g["pop"].idxmax(), "state"],
        "top_states": ", ".join(
            f"{s} {v / g['pop'].sum():.0%}"
            for s, v in g.groupby("state")["pop"].sum().sort_values(ascending=False).head(3).items()),
        "modal_state_pop_share": g.groupby("state")["pop"].sum().max() / g["pop"].sum(),
    })).sort_values("pop_m", ascending=False)
reg.to_csv(DATA / "friendship_regions.csv")
summary["n_friendship_regions"] = int(len(reg))
summary["region_state_purity_popweighted"] = round(
    float((reg.modal_state_pop_share * reg.pop_m).sum() / reg.pop_m.sum()), 3)
summary["regions_top"] = reg.head(12).round(2).reset_index().to_dict("records")
# where do Phoenix / SF / LA land?
for fips in ["04013", "06075", "06037", "06085", "17031", "48201", "36061"]:
    r = int(region[idx[fips]])
    summary.setdefault("region_of", {})[names[idx[fips]]] = {
        "region": r, "anchor": reg.loc[r, "anchor"], "pop_m": round(float(reg.loc[r, "pop_m"]), 1),
        "top_states": reg.loc[r, "top_states"]}

county.to_csv(DATA / "county_stats.csv", index=False)
for fips in ["06075", "06001", "06085", "36061", "17031", "48201", "04013", "06037", "08031", "12086"]:
    r = county[county.fips == fips].iloc[0]
    summary.setdefault("spot_counties", {})[names[idx[fips]]] = {
        k: (round(float(r[k]), 3) if pd.notna(r[k]) else None)
        for k in ["pop", "self_share", "instate_share", "over500", "med_friend_dist",
                  "growth2020_24", "netmig_rate", "over65", "income"]}

# ------------------------------------------------------------------ Canada (GADM1)
# GADM 4.1 level-1 codes are alphabetical within country (DC included for USA).
CAN = {1: "Alberta", 2: "British Columbia", 3: "Manitoba", 4: "New Brunswick",
       5: "Newfoundland and Labrador", 6: "Northwest Territories", 7: "Nova Scotia",
       8: "Nunavut", 9: "Ontario", 10: "Prince Edward Island", 11: "Quebec",
       12: "Saskatchewan", 13: "Yukon"}
USA = {1: "Alabama", 2: "Alaska", 3: "Arizona", 4: "Arkansas", 5: "California",
       6: "Colorado", 7: "Connecticut", 8: "Delaware", 9: "District of Columbia",
       10: "Florida", 11: "Georgia", 12: "Hawaii", 13: "Idaho", 14: "Illinois",
       15: "Indiana", 16: "Iowa", 17: "Kansas", 18: "Kentucky", 19: "Louisiana",
       20: "Maine", 21: "Maryland", 22: "Massachusetts", 23: "Michigan",
       24: "Minnesota", 25: "Mississippi", 26: "Missouri", 27: "Montana",
       28: "Nebraska", 29: "Nevada", 30: "New Hampshire", 31: "New Jersey",
       32: "New Mexico", 33: "New York", 34: "North Carolina", 35: "North Dakota",
       36: "Ohio", 37: "Oklahoma", 38: "Oregon", 39: "Pennsylvania",
       40: "Rhode Island", 41: "South Carolina", 42: "South Dakota", 43: "Tennessee",
       44: "Texas", 45: "Utah", 46: "Vermont", 47: "Virginia", 48: "Washington",
       49: "West Virginia", 50: "Wisconsin", 51: "Wyoming"}
gadm_path = RAW / "gadm1_can_usa.csv"
first = open(gadm_path).readline()
gadm = pd.read_csv(gadm_path, header=0 if first.startswith("user_country") else None,
                   names=["uc", "fc", "ur", "fr", "sci"])
def code_num(c):
    return int(str(c).split(".")[1].split("_")[0])
def region_name(c):
    return (CAN if str(c).startswith("CAN") else USA)[code_num(c)]
can_rows = []
for prov in range(1, 14):
    code = f"CAN.{prov}_1"
    subp = gadm[gadm.ur == code]
    ca = subp[subp.fr.str.startswith("CAN")].copy()
    us_ = subp[subp.fr.str.startswith("USA")].copy()
    ca["name"] = ca.fr.map(region_name)
    us_["name"] = us_.fr.map(region_name)
    top_ca = ca[ca.fr != code].nlargest(3, "sci")
    top_us = us_.nlargest(3, "sci")
    can_rows.append({
        "province": CAN[prov],
        "self_sci": int(ca[ca.fr == code].sci.iloc[0]),
        "top_provinces": [(r["name"], int(r.sci)) for _, r in top_ca.iterrows()],
        "top_us_states": [(r["name"], int(r.sci)) for _, r in top_us.iterrows()],
    })
summary["canada_provinces"] = can_rows
# adjacent cross-border pairs vs adjacent within-Canada pairs (SCI, per-pair prob.)
def sci_pair(a, b):
    r = gadm[(gadm.ur == a) & (gadm.fr == b)]
    return int(r.sci.iloc[0]) if len(r) else None
summary["canada_border_pairs"] = {
    "Alberta-Montana": sci_pair("CAN.1_1", "USA.27_1"),
    "Alberta-British Columbia": sci_pair("CAN.1_1", "CAN.2_1"),
    "Alberta-Saskatchewan": sci_pair("CAN.1_1", "CAN.12_1"),
    "BC-Washington": sci_pair("CAN.2_1", "USA.48_1"),
    "Ontario-New York": sci_pair("CAN.9_1", "USA.33_1"),
    "Ontario-Quebec": sci_pair("CAN.9_1", "CAN.11_1"),
    "Ontario-Manitoba": sci_pair("CAN.9_1", "CAN.3_1"),
    "Manitoba-North Dakota": sci_pair("CAN.3_1", "USA.35_1"),
    "Saskatchewan-North Dakota": sci_pair("CAN.12_1", "USA.35_1"),
    "New Brunswick-Maine": sci_pair("CAN.4_1", "USA.20_1"),
    "New Brunswick-Nova Scotia": sci_pair("CAN.4_1", "CAN.7_1"),
    "Quebec-Vermont": sci_pair("CAN.11_1", "USA.46_1"),
    "Quebec-Ontario": sci_pair("CAN.11_1", "CAN.9_1"),
}
country = pd.read_csv(RAW / "country.csv")
us_partners = country[country.user_country == "US"].sort_values("scaled_sci", ascending=False)
summary["us_country_partners_top"] = us_partners.head(12)[["friend_country", "scaled_sci"]].to_dict("records")
summary["us_canada_sci"] = int(us_partners[us_partners.friend_country == "CA"].scaled_sci.iloc[0])
summary["us_mexico_sci"] = int(us_partners[us_partners.friend_country == "MX"].scaled_sci.iloc[0])
summary["us_internal_sci"] = int(us_partners[us_partners.friend_country == "US"].scaled_sci.iloc[0])

(DATA / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
print(json.dumps(summary, indent=1, default=str)[:6000])
print("wrote", sorted(p.name for p in DATA.glob("*") if p.is_file()))
