"""Age structure of dance music's headliner class, vs other genres.

Questions:
 1. DJ Mag top 5, 1997-2026: how old is the crown, and how fast is it aging?
    (median/mean age by year, OLS slope of age on year, entrant vs incumbent
    age, share of slots held by 40+/50+ acts)
 2. DJ Mag Top 100 2026: age by rank band, under-30 / over-40 shares,
    are climbers younger than fallers?
 3. Cross-genre roster (build #102, Kworb streams): solo-person age and
    act age (birth or founding) by genre; unweighted, lifetime-stream-
    weighted and daily-stream-weighted medians; share of streams held by
    under-30 / 40+ / 50+ acts.
 4. Career clocks: age at work start (P2031), years active, by genre.
 5. Succession arithmetic: streams and Top-100 slots that must be replaced
    if the 50+ cohort stops, by genre; birth-decade cohort shares.
 6. What predicts current attention: OLS of log daily streams on age,
    career length and genre (solo acts with full data).

Age reference date: 2026-12-29. For groups, "person age" uses the mean
member birth year when Wikidata lists members with birth dates; "act age"
uses inception (founding) year. Solo-person comparisons use humans only.
"""
import json
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REF_YEAR = 2026.99  # 2026-12-29
rng = np.random.default_rng(42)


def year_of(s):
    if not isinstance(s, str):
        return np.nan
    m = re.match(r"\+?(\d{4})-(\d{2})-(\d{2})", s)
    if not m:
        return np.nan
    y, mo, d = (int(x) for x in m.groups())
    return y + (mo - 1) / 12 + (d - 1) / 365


def load_ages():
    df = pd.read_csv(os.path.join(BASE, "data/artist_ages.csv"))
    df["birth_year"] = df.dob.map(year_of)
    df["founded_year"] = df.inception.map(year_of)
    df["start_year"] = df.work_start.map(year_of)

    def member_birth_year(s):
        if not isinstance(s, str) or not s:
            return np.nan
        yrs = [year_of(x) for x in s.split(";")]
        yrs = [y for y in yrs if not np.isnan(y)]
        return float(np.mean(yrs)) if yrs else np.nan

    df["member_birth_year"] = df.member_dobs.map(member_birth_year)
    # person age: own birth year, else mean member birth year
    df["person_birth_year"] = df.birth_year.fillna(df.member_birth_year)
    df["person_age"] = REF_YEAR - df.person_birth_year
    # act age: birth for humans, founding for groups
    df["act_birth_year"] = np.where(df.is_human, df.birth_year, df.founded_year)
    df["act_age"] = REF_YEAR - df.act_birth_year
    df["career_years"] = REF_YEAR - df.start_year
    df["age_at_start"] = df.start_year - df.person_birth_year
    return df


def wmedian(values, weights):
    v = np.asarray(values, float)
    w = np.asarray(weights, float)
    ok = ~np.isnan(v) & ~np.isnan(w) & (w > 0)
    v, w = v[ok], w[ok]
    if len(v) == 0:
        return np.nan
    order = np.argsort(v)
    v, w = v[order], w[order]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])


def boot_median_ci(x, n=4000):
    x = np.asarray([v for v in x if not np.isnan(v)], float)
    if len(x) < 5:
        return [np.nan, np.nan]
    meds = [np.median(rng.choice(x, len(x), replace=True)) for _ in range(n)]
    return [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))]


def ols(y, X, names):
    X1 = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    dof = len(y) - X1.shape[1]
    sigma2 = (resid @ resid) / dof
    se = np.sqrt(np.diag(sigma2 * np.linalg.inv(X1.T @ X1)))
    t = beta / se
    p = 2 * stats.t.sf(np.abs(t), dof)
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - (resid @ resid) / ss_tot
    return {"n": int(len(y)), "r2": float(r2),
            "coef": {n: {"beta": float(b), "se": float(s), "p": float(pp)}
                     for n, b, s, pp in zip(["intercept"] + names, beta, se, p)}}


def main():
    ages = load_ages()
    by_name = ages.set_index("name")
    F = {}

    # ---------- 1. DJ Mag top 5 panel ----------
    top5 = pd.read_csv(os.path.join(BASE, "data/inputs/djmag_top5_1997_2026.csv"))
    top5["person_birth_year"] = top5.artist.map(by_name.person_birth_year)
    top5["age"] = top5.year + 0.75 - top5.person_birth_year  # poll ~October
    yearly = top5.groupby("year").age.agg(["median", "mean", "min", "max"]).reset_index()
    yearly["share40"] = top5.assign(a40=top5.age >= 40).groupby("year").a40.mean().values
    yearly["share50"] = top5.assign(a50=top5.age >= 50).groupby("year").a50.mean().values
    yearly.to_csv(os.path.join(BASE, "output/top5_age_by_year.csv"), index=False)

    slot = top5.dropna(subset=["age"])
    slope = ols(slot.age.values, slot.year.values.reshape(-1, 1).astype(float), ["year"])
    med_slope = stats.linregress(yearly.year, yearly["median"])
    no1 = top5[top5["rank"] == 1].dropna(subset=["age"])
    # entrants: first year an artist appears in top5 (after 1997)
    first = top5.groupby("artist").year.min()
    entrants = top5[(top5.year == top5.artist.map(first)) & (top5.year > 1997)]
    incumbents = top5[(top5.year > top5.artist.map(first))]
    F["top5"] = {
        "slots": int(len(slot)), "artists": int(slot.artist.nunique()),
        "median_age_1997": float(yearly[yearly.year == 1997]["median"].iloc[0]),
        "median_age_2026": float(yearly[yearly.year == 2026]["median"].iloc[0]),
        "mean_age_1997": float(yearly[yearly.year == 1997]["mean"].iloc[0]),
        "mean_age_2026": float(yearly[yearly.year == 2026]["mean"].iloc[0]),
        "slot_age_slope_per_year": slope["coef"]["year"],
        "median_age_slope_per_year": {"beta": float(med_slope.slope),
                                      "p": float(med_slope.pvalue),
                                      "r2": float(med_slope.rvalue ** 2)},
        "share40_1997_2001": float(top5[top5.year <= 2001].age.ge(40).mean()),
        "share40_2022_2026": float(top5[top5.year >= 2022].age.ge(40).mean()),
        "share50_2022_2026": float(top5[top5.year >= 2022].age.ge(50).mean()),
        "no1_age_1997": float(no1[no1.year == 1997].age.iloc[0]),
        "no1_age_2026": float(no1[no1.year == 2026].age.iloc[0]),
        "no1_median_age_first_decade": float(no1[no1.year <= 2006].age.median()),
        "no1_median_age_last_decade": float(no1[no1.year >= 2017].age.median()),
        "entrant_median_age": float(entrants.age.median()),
        "entrant_n": int(len(entrants)),
        "entrant_median_age_pre2010": float(entrants[entrants.year < 2010].age.median()),
        "entrant_median_age_2010plus": float(entrants[entrants.year >= 2010].age.median()),
        "incumbent_median_age": float(incumbents.age.median()),
        "youngest_slot": slot.loc[slot.age.idxmin(), ["year", "artist", "age"]].to_dict(),
        "oldest_slot": slot.loc[slot.age.idxmax(), ["year", "artist", "age"]].to_dict(),
        "ages_2026": top5[top5.year == 2026][["rank", "artist", "age"]]
                     .round(1).to_dict("records"),
    }

    # ---------- 2. DJ Mag Top 100 2026 ----------
    top100 = pd.read_csv(os.path.join(BASE, "data/inputs/djmag_top100_2026.csv"))
    top100["person_age"] = top100.artist.map(by_name.person_age)
    top100["act_age"] = top100.artist.map(by_name.act_age)
    top100["is_human"] = top100.artist.map(by_name.is_human)
    top100.to_csv(os.path.join(BASE, "output/top100_2026_ages.csv"), index=False)
    t = top100.dropna(subset=["person_age"])
    bands = {}
    for lo, hi in [(1, 10), (11, 25), (26, 50), (51, 100)]:
        b = t[(t.rank_2026 >= lo) & (t.rank_2026 <= hi)]
        bands[f"{lo}-{hi}"] = {"n": int(len(b)),
                               "median_age": float(b.person_age.median()),
                               "share40": float((b.person_age >= 40).mean())}
    ret = t.dropna(subset=["move"])
    climbers = ret[ret.move > 0]
    fallers = ret[ret.move < 0]
    move_reg = ols(ret.move.values.astype(float),
                   ret.person_age.values.reshape(-1, 1), ["age"])
    F["top100"] = {
        "n_with_age": int(len(t)), "n_total": int(len(top100)),
        "median_age": float(t.person_age.median()),
        "median_age_ci": boot_median_ci(t.person_age),
        "mean_age": float(t.person_age.mean()),
        "share_under30": float((t.person_age < 30).mean()),
        "share_40plus": float((t.person_age >= 40).mean()),
        "share_50plus": float((t.person_age >= 50).mean()),
        "bands": bands,
        "youngest": t.nsmallest(5, "person_age")[["rank_2026", "artist", "person_age"]]
                     .round(1).to_dict("records"),
        "oldest": t.nlargest(5, "person_age")[["rank_2026", "artist", "person_age"]]
                    .round(1).to_dict("records"),
        "climber_median_age": float(climbers.person_age.median()),
        "faller_median_age": float(fallers.person_age.median()),
        "new_entry_median_age": float(
            t[t.status == "new entry"].person_age.median())
            if (t.status == "new entry").any() else None,
        "new_entry_n": int((t.status == "new entry").sum()),
        "move_on_age": move_reg,
    }

    # ---------- 3. Cross-genre roster ----------
    roster = pd.read_csv(os.path.join(BASE, "data/inputs/roster_matched_2026-12-20.csv"))
    roster["person_age"] = roster.roster_name.map(by_name.person_age)
    roster["act_age"] = roster.roster_name.map(by_name.act_age)
    roster["is_human"] = roster.roster_name.map(by_name.is_human)
    roster["career_years"] = roster.roster_name.map(by_name.career_years)
    roster["age_at_start"] = roster.roster_name.map(by_name.age_at_start)
    roster["birth_decade"] = (np.floor((REF_YEAR - roster.person_age) / 10) * 10)
    roster.to_csv(os.path.join(BASE, "output/roster_ages.csv"), index=False)

    genres = {}
    for genre, g in roster.groupby("genre"):
        solo = g[g.is_human == True].dropna(subset=["person_age"])  # noqa: E712
        solo_streams = solo.dropna(subset=["streams_m"])
        allact = g.dropna(subset=["act_age", "streams_m"])
        genres[genre] = {
            "roster_n": int(len(g)),
            "solo_n": int(len(solo)),
            "solo_median_age": float(solo.person_age.median()),
            "solo_median_age_ci": boot_median_ci(solo.person_age),
            "solo_mean_age": float(solo.person_age.mean()),
            "solo_share_under30": float((solo.person_age < 30).mean()),
            "solo_share_40plus": float((solo.person_age >= 40).mean()),
            "solo_share_50plus": float((solo.person_age >= 50).mean()),
            "stream_weighted_median_age_solo": wmedian(
                solo_streams.person_age, solo_streams.streams_m),
            "daily_weighted_median_age_solo": wmedian(
                solo_streams.person_age, solo_streams.daily_m),
            "listener_weighted_median_age_solo": wmedian(
                solo_streams.person_age, solo_streams.monthly_listeners),
            "streams_share_40plus_solo": float(
                solo_streams.loc[solo_streams.person_age >= 40, "streams_m"].sum()
                / solo_streams.streams_m.sum()),
            "streams_share_50plus_solo": float(
                solo_streams.loc[solo_streams.person_age >= 50, "streams_m"].sum()
                / solo_streams.streams_m.sum()),
            "streams_share_under30_solo": float(
                solo_streams.loc[solo_streams.person_age < 30, "streams_m"].sum()
                / solo_streams.streams_m.sum()),
            "daily_share_50plus_solo": float(
                solo_streams.loc[solo_streams.person_age >= 50, "daily_m"].sum()
                / solo_streams.daily_m.sum()),
            "act_median_age_all": float(g.act_age.median()),
            "act_stream_weighted_median_age": wmedian(allact.act_age, allact.streams_m),
            "median_career_years": float(g.career_years.median()),
            "median_age_at_start": float(g.age_at_start.median()),
            "share_career_20plus": float((g.career_years >= 20).mean()),
            "oldest_solo": solo.nlargest(3, "person_age")
                              [["roster_name", "person_age"]].round(1).to_dict("records"),
            "youngest_solo": solo.nsmallest(3, "person_age")
                                [["roster_name", "person_age"]].round(1).to_dict("records"),
        }
    F["genres"] = genres

    # dance cohorts + succession
    dance = roster[roster.genre == "dance"]
    cohorts = (dance.dropna(subset=["birth_decade"])
               .groupby("birth_decade")
               .agg(n=("roster_name", "count"), streams=("streams_m", "sum"),
                    daily=("daily_m", "sum")).reset_index())
    cohorts["streams_share"] = cohorts.streams / cohorts.streams.sum()
    cohorts["daily_share"] = cohorts.daily / cohorts.daily.sum()
    cohorts.to_csv(os.path.join(BASE, "output/dance_birth_cohorts.csv"), index=False)
    F["dance_cohorts"] = cohorts.round(3).to_dict("records")

    # dance cohort split from build #102 (pioneer / peak-edm / new-wave)
    if "cohort" in dance.columns:
        F["dance_cohorts_102"] = {
            c: {"n": int(len(g)), "median_age": float(g.person_age.median()),
                "streams_share": float(g.streams_m.sum() / dance.streams_m.sum()),
                "daily_share": float(g.daily_m.sum() / dance.daily_m.sum())}
            for c, g in dance.groupby("cohort")}

    # ---------- 4. attention model ----------
    m = roster[(roster.is_human == True)].dropna(  # noqa: E712
        subset=["person_age", "career_years", "daily_m"])
    m = m[m.daily_m > 0]
    dummies = pd.get_dummies(m.genre, drop_first=False)
    X = np.column_stack([m.person_age, m.career_years,
                         dummies.drop(columns=["pop"]).values.astype(float)])
    F["attention_model"] = ols(np.log(m.daily_m.values), X,
                               ["age", "career_years"] +
                               [f"genre_{c}" for c in dummies.columns if c != "pop"])

    # age vs depth (streams per listener) within dance
    dd = dance.dropna(subset=["person_age", "daily_m", "monthly_listeners"])
    dd = dd[dd.monthly_listeners > 0]
    if len(dd) > 10:
        depth = dd.daily_m * 1e6 / dd.monthly_listeners
        F["dance_age_depth_corr"] = {
            "n": int(len(dd)),
            "pearson_r": float(np.corrcoef(dd.person_age, depth)[0, 1]),
            "spearman_r": float(stats.spearmanr(dd.person_age, depth).statistic),
        }

    post2014 = yearly[yearly.year >= 2014]
    F["top5"]["median_slope_2014_2026"] = float(
        stats.linregress(post2014.year, post2014["median"]).slope)
    F["top5"]["median_age_2014"] = float(
        yearly[yearly.year == 2014]["median"].iloc[0])
    F["top5"]["median_age_2025"] = float(
        yearly[yearly.year == 2025]["median"].iloc[0])
    F["top5"]["age_spread_1997"] = float(
        yearly[yearly.year == 1997]["max"].iloc[0]
        - yearly[yearly.year == 1997]["min"].iloc[0])
    F["top5"]["age_spread_2026"] = float(
        yearly[yearly.year == 2026]["max"].iloc[0]
        - yearly[yearly.year == 2026]["min"].iloc[0])

    # sensitivity: top-100 median if the 15 acts without a person age
    # (mostly duos Wikidata does not break into members) were all young/old
    ages_known = t.person_age.values
    n_missing = int(top100.person_age.isna().sum())
    F["top100"]["median_sensitivity"] = {
        f"all_missing_age_{a}": float(np.median(
            np.concatenate([ages_known, [a] * n_missing])))
        for a in [25, 30, 35, 45]}
    F["top100"]["share_50plus_in_2036_if_same_100"] = float(
        (t.person_age + 10 >= 50).mean())

    # succession: share of today's daily streams from acts who will be
    # 50+ in 2036 (currently 40+), and from under-35 acts, by genre
    F["succession_2036"] = {}
    for genre, g in roster.groupby("genre"):
        s = g[g.is_human == True].dropna(subset=["person_age", "daily_m"])  # noqa: E712
        F["succession_2036"][genre] = {
            "daily_share_age40plus": float(
                s.loc[s.person_age >= 40, "daily_m"].sum() / s.daily_m.sum()),
            "daily_share_under35": float(
                s.loc[s.person_age < 35, "daily_m"].sum() / s.daily_m.sum()),
        }

    # named extremes for the write-up
    d_solo = dance[dance.is_human == True].dropna(subset=["person_age"])  # noqa: E712
    F["dance_under30_solo"] = d_solo[d_solo.person_age < 30][
        ["roster_name", "person_age", "daily_m"]].round(1).to_dict("records")
    F["dance_50plus_solo"] = d_solo[d_solo.person_age >= 50].sort_values(
        "daily_m", ascending=False)[
        ["roster_name", "person_age", "daily_m", "streams_m"]].round(1).to_dict("records")
    F["top5_era_median_age"] = {
        f"{lo}-{lo+4}": float(top5[(top5.year >= lo) & (top5.year <= lo + 4)].age.median())
        for lo in range(1997, 2023, 5)}

    # coverage audit
    F["coverage"] = {
        "names_total": int(len(ages)),
        "with_person_age": int(ages.person_age.notna().sum()),
        "with_act_age": int(ages.act_age.notna().sum()),
        "roster_with_age_by_genre": {
            g: int(roster[roster.genre == g].person_age.notna().sum())
            for g in roster.genre.unique()},
        "roster_n_by_genre": {g: int((roster.genre == g).sum())
                              for g in roster.genre.unique()},
    }

    out = os.path.join(BASE, "output/findings.json")
    json.dump(F, open(out, "w"), indent=2, default=str)
    print(json.dumps(F, indent=2, default=str))


if __name__ == "__main__":
    main()
