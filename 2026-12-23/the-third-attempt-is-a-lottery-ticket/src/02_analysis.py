"""Price the risk on a powerlifting attempt sheet.

Universe: raw (unequipped), full-power (SBD) meet entries, 2010-2026,
from OpenPowerlifting. Failed attempts are stored as negative weights,
which is what makes attempt selection measurable at all.

Two data traps handled up front:
  * ~76k rows are the same lifter entered twice at one meet (Open +
    age division). Deduped on Name/Sex/Date/MeetName. Left in, they
    manufacture a fake "exactly 100% of your PR" success cliff.
  * "Prior PR" uses only meets >= 30 days earlier, for the same reason.
"""
import json, os, pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LIFTS = ["Squat", "Bench", "Deadlift"]
summary = {}


def load():
    env = os.environ.get("OPL_CSV")
    if env:
        path = pathlib.Path(env)
    else:
        path = sorted((DATA / "raw").rglob("openpowerlifting-*.csv"))[-1]
    cols = ["Name", "Sex", "Event", "Equipment", "Age", "BodyweightKg",
            "WeightClassKg", "TotalKg", "Place", "Dots", "Federation", "Division",
            "Date", "MeetName"] + \
           [f"{l}{a}Kg" for l in LIFTS for a in (1, 2, 3)] + \
           [f"Best3{l}Kg" for l in LIFTS]
    df = pd.read_csv(path, usecols=cols, low_memory=False)
    summary["rows_in_file"] = int(len(df))
    df = df[(df.Event == "SBD") & (df.Equipment == "Raw") &
            (df.Date >= "2010-01-01")].copy()
    df["Date"] = pd.to_datetime(df.Date)
    before = len(df)
    df = df.drop_duplicates(["Name", "Sex", "Date", "MeetName"]).copy()
    summary["duplicate_division_rows_removed"] = int(before - len(df))
    df = df.sort_values(["Name", "Sex", "Date"]).reset_index(drop=True)
    g = df.groupby(["Name", "Sex"], sort=False)
    df["meet_no"] = g.cumcount()
    df["days_since_prior"] = (df.Date - g.Date.shift()).dt.days
    for lift in LIFTS:
        best = df[f"Best3{lift}Kg"].where(df[f"Best3{lift}Kg"] > 0)
        cm = best.groupby([df.Name, df.Sex], sort=False).cummax()
        df[f"prior_{lift}"] = cm.groupby([df.Name, df.Sex], sort=False).shift()
    summary["entries"] = int(len(df))
    summary["lifters"] = int(df.groupby(["Name", "Sex"]).ngroups)
    att = [f"{l}{a}Kg" for l in LIFTS for a in (1, 2, 3)]
    summary["attempts_taken"] = int(((df[att].notna()) & (df[att] != 0)).sum().sum())
    return df


def taken(df, lift, a):
    s = df[f"{lift}{a}Kg"]
    return s.notna() & (s != 0)


def binned(x, succ, edges, extra=None):
    bins = pd.cut(x, edges)
    frame = {"bin": bins, "succ": succ.astype(float)}
    if extra:
        frame.update(extra)
    out = pd.DataFrame(frame).groupby("bin", observed=True).agg(
        n=("succ", "size"), success_pct=("succ", lambda v: round(100 * v.mean(), 1)))
    return out.reset_index()


def main():
    df = load()
    print(summary)

    # ---- 1. success by lift x attempt, and 9-for-9 ----
    rows = []
    for lift in LIFTS:
        for a in (1, 2, 3):
            m = taken(df, lift, a)
            rows.append({"lift": lift, "attempt": a, "n": int(m.sum()),
                         "success_pct": round(100 * (df.loc[m, f"{lift}{a}Kg"] > 0).mean(), 1)})
    pd.DataFrame(rows).to_csv(DATA / "success_by_attempt.csv", index=False)
    summary["success_by_attempt"] = rows
    att = [f"{l}{a}Kg" for l in LIFTS for a in (1, 2, 3)]
    m9 = df[att].notna().all(axis=1) & (df[att] != 0).all(axis=1)
    makes = (df.loc[m9, att] > 0).sum(axis=1)
    summary["nine_for_nine_pct"] = round(100 * (makes == 9).mean(), 1)
    summary["median_makes_of_9"] = float(makes.median())
    summary["bomb_out_pct"] = {
        lift: round(100 * ((df[f"{lift}1Kg"] < 0) & (df[f"{lift}2Kg"] < 0) &
                           (df[f"{lift}3Kg"] < 0)).sum() / taken(df, lift, 1).sum(), 2)
        for lift in LIFTS}

    # ---- 2. third-attempt jump: success and expected kilos ----
    ev_frames = []
    for lift in LIFTS:
        a1, a2, a3 = (df[f"{lift}{a}Kg"] for a in (1, 2, 3))
        best12 = pd.concat([a1.where(a1 > 0), a2.where(a2 > 0)], axis=1).max(axis=1)
        m = best12.notna() & taken(df, lift, 3)
        jump_kg = (a3.abs() - best12)[m]
        jump_pct = 100 * jump_kg / best12[m]
        succ = (a3[m] > 0)
        out = binned(jump_pct, succ, [0, 1.5, 2.5, 3.5, 4.5, 5.5, 7, 9, 12, 100],
                     extra={"jump_kg": jump_kg.values,
                            "realized_gain": (jump_kg * succ).values})
        # redo with medians (binned() only carries success)
        bins = pd.cut(jump_pct, [0, 1.5, 2.5, 3.5, 4.5, 5.5, 7, 9, 12, 100])
        out = pd.DataFrame({"bin": bins, "succ": succ.astype(float),
                            "jump_kg": jump_kg.values,
                            "gain": (jump_kg * succ).values}).groupby(
            "bin", observed=True).agg(
            n=("succ", "size"),
            success_pct=("succ", lambda v: round(100 * v.mean(), 1)),
            jump_kg_median=("jump_kg", "median"),
            expected_gain_kg=("gain", "mean")).reset_index()
        out.insert(0, "lift", lift)
        ev_frames.append(out)
        summary[f"{lift.lower()}_third_jump_pct_median"] = round(float(jump_pct.median()), 2)
    pd.concat(ev_frames).to_csv(DATA / "third_attempt_jump_ev.csv", index=False)

    # ---- 3. the retake paradox: after a miss, same weight vs add ----
    rows = []
    for lift in LIFTS:
        for a, b in ((1, 2), (2, 3)):
            prev, cur = df[f"{lift}{a}Kg"], df[f"{lift}{b}Kg"]
            m = (prev < 0) & taken(df, lift, b)
            delta = (cur.abs() - prev.abs())[m]
            out = binned(delta, (cur[m] > 0), [-1, 0.1, 2.6, 5.1, 100])
            out.insert(0, "transition", f"{a}->{b}")
            out.insert(0, "lift", lift)
            rows.append(out)
    pd.concat(rows).to_csv(DATA / "retake_after_miss.csv", index=False)

    # ---- 4. thirds vs prior PR (meets 30-730 days after the previous one) ----
    sub = df[(df.days_since_prior >= 30) & (df.days_since_prior <= 730)]
    rows = []
    for lift in LIFTS:
        s = sub[f"{lift}3Kg"]
        m = taken(sub, lift, 3) & sub[f"prior_{lift}"].notna()
        ratio = (s.abs() / sub[f"prior_{lift}"] * 100)[m]
        out = binned(ratio, (s[m] > 0),
                     [0, 90, 95, 98, 99.9, 100.1, 101, 102, 104, 107, 200])
        out.insert(0, "lift", lift)
        rows.append(out)
        summary[f"{lift.lower()}_third_vs_prior_pr_median_pct"] = round(float(ratio.median()), 1)
        summary[f"{lift.lower()}_third_is_pr_attempt_pct"] = round(100 * (ratio > 100.1).mean(), 1)
    pd.concat(rows).to_csv(DATA / "third_vs_prior_pr.csv", index=False)

    # ---- 5. who gambles: Dots, experience, sex, era ----
    cuts = {}
    for name, col, edges in [
            ("dots", "Dots", [0, 250, 300, 350, 400, 450, 1000]),
            ("experience", "meet_no", [-1, 0, 1, 3, 7, 1000]),
            ("age", "Age", [0, 18, 23, 30, 40, 50, 100])]:
        frames = []
        for lift in LIFTS:
            s = df[f"{lift}3Kg"]
            m = taken(df, lift, 3) & df[col].notna()
            out = binned(df.loc[m, col], (s[m] > 0), edges)
            out.insert(0, "lift", lift)
            frames.append(out)
        cuts[name] = pd.concat(frames)
        cuts[name].to_csv(DATA / f"third_success_by_{name}.csv", index=False)
    summary["third_success_by_sex"] = {
        lift: df[taken(df, lift, 3)].groupby("Sex").apply(
            lambda g: round(100 * (g[f"{lift}3Kg"] > 0).mean(), 1),
            include_groups=False).to_dict() for lift in LIFTS}
    era = {}
    for lift in LIFTS:
        m = taken(df, lift, 3)
        era[lift] = df[m].groupby(df.Date.dt.year).apply(
            lambda g: round(100 * (g[f"{lift}3Kg"] > 0).mean(), 1),
            include_groups=False)
    pd.DataFrame(era).to_csv(DATA / "third_success_by_year.csv")

    # ---- 6. tournament deadlift: place at stake entering the final round ----
    d = df.copy()
    d["subtotal"] = d.Best3SquatKg.clip(lower=0) + d.Best3BenchKg.clip(lower=0)
    a1, a2, a3 = (d[f"Deadlift{a}Kg"] for a in (1, 2, 3))
    d["dl_best12"] = pd.concat([a1.where(a1 > 0), a2.where(a2 > 0)], axis=1).max(axis=1)
    d["total_before3"] = d.subtotal + d.dl_best12
    m = (d.total_before3.notna() & taken(d, "Deadlift", 3) & (d.TotalKg > 0) &
         d.WeightClassKg.notna() & (d.Best3SquatKg > 0) & (d.Best3BenchKg > 0))
    d = d[m].copy()
    key = ["MeetName", "Date", "Sex", "WeightClassKg", "Federation", "Division"]
    d["class_n"] = d.groupby(key).Name.transform("size")
    d = d[d.class_n >= 3].copy().reset_index(drop=True)
    d["code"] = d.groupby(key, sort=False).ngroup()
    # smallest rival total_before3 strictly above own (self excluded)
    values, before = d.total_before3.values, d.total_before3.values
    order = np.lexsort((values, d.code.values))
    dc, tot = d.code.values[order], values[order]
    starts = np.flatnonzero(np.r_[True, dc[1:] != dc[:-1]])
    ends = np.r_[starts[1:], len(dc)]
    next_rival = np.full(len(d), np.nan)
    for st, en in zip(starts, ends):
        ct, rows_idx = tot[st:en], order[st:en]
        idx = np.searchsorted(ct, before[rows_idx], side="right")
        idx = np.where(idx == np.arange(en - st), idx + 1, idx)
        next_rival[rows_idx] = np.where(
            idx < len(ct), ct[np.minimum(idx, len(ct) - 1)], np.nan)
    d["needed_kg"] = next_rival - d.total_before3
    d["jump_kg"] = d.Deadlift3Kg.abs() - d.dl_best12
    d["jump_pct"] = 100 * d.jump_kg / d.dl_best12
    d["excess_kg"] = d.jump_kg - d.needed_kg
    d["succ"] = (d.Deadlift3Kg > 0).astype(float)
    d["situation"] = np.select(
        [d.needed_kg.isna(), (d.needed_kg > 0) & (d.needed_kg <= 10),
         (d.needed_kg > 10) & (d.needed_kg <= 20), d.needed_kg > 20],
        ["already_ahead", "place_within_10kg", "place_10_20kg", "hopeless_over_20kg"],
        "other")
    sit = d.groupby("situation").agg(
        n=("succ", "size"),
        success_pct=("succ", lambda v: round(100 * v.mean(), 1)),
        jump_kg_median=("jump_kg", "median"),
        jump_pct_median=("jump_pct", "median")).round(2)
    sit.to_csv(DATA / "tournament_situation.csv")
    summary["tournament"] = sit.reset_index().to_dict("records")
    summary["tournament_n"] = int(len(d))
    r = d[(d.needed_kg >= 2.5) & (d.needed_kg <= 20)]
    excess = (r.excess_kg.round(1).value_counts().sort_index()
              .rename_axis("excess_kg").reset_index(name="n"))
    excess = excess[excess.excess_kg.between(-20, 25)]
    excess.to_csv(DATA / "tournament_excess.csv", index=False)
    for val in (-5.0, -2.5, 0.0, 2.5, 5.0):
        summary[f"excess_{val:+.1f}kg_n"] = int((np.abs(r.excess_kg - val) < 0.26).sum())
    summary["excess_exactly_needed_share_pct"] = round(
        100 * (np.abs(r.excess_kg) < 0.26).mean(), 1)

    # ---- 7. model: predict third-attempt success ----
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.inspection import permutation_importance
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    frames = []
    for lift in LIFTS:
        a1, a2, a3 = (df[f"{lift}{a}Kg"] for a in (1, 2, 3))
        best12 = pd.concat([a1.where(a1 > 0), a2.where(a2 > 0)], axis=1).max(axis=1)
        m = taken(df, lift, 3) & best12.notna()
        f = pd.DataFrame({
            "lift": lift,
            "jump_pct": (100 * (a3.abs() - best12) / best12)[m],
            "ratio_prior_pr": (100 * a3.abs() / df[f"prior_{lift}"])[m],
            "made_first": (a1[m] > 0).astype(float),
            "made_second": (a2[m] > 0).astype(float),
            "female": (df.Sex[m] == "F").astype(float),
            "age": df.Age[m], "bodyweight": df.BodyweightKg[m],
            "dots": df.Dots[m], "meet_no": df.meet_no[m].clip(upper=30),
            "year": df.Date.dt.year[m],
            "y": (a3[m] > 0).astype(int)})
        frames.append(f)
    X = pd.concat(frames)
    X = X[X.jump_pct.between(-1, 30)]
    feats = [c for c in X.columns if c not in ("lift", "y")]
    Xd = pd.get_dummies(X, columns=["lift"], drop_first=True)
    feat_cols = [c for c in Xd.columns if c != "y"]
    Xtr, Xte, ytr, yte = train_test_split(
        Xd[feat_cols], Xd.y, test_size=0.2, random_state=7)
    gbm = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.06, max_leaf_nodes=31, random_state=7)
    gbm.fit(Xtr, ytr)
    pred = gbm.predict_proba(Xte)[:, 1]
    logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
    logit.fit(Xtr.fillna(Xtr.median()), ytr)
    summary["model"] = {
        "n_third_attempts": int(len(X)),
        "gbm_auc": round(float(roc_auc_score(yte, pred)), 4),
        "logit_auc": round(float(roc_auc_score(
            yte, logit.predict_proba(Xte.fillna(Xte.median()))[:, 1])), 4),
        "base_rate_pct": round(100 * float(X.y.mean()), 1)}
    rng = np.random.default_rng(7)
    idx = rng.choice(len(Xte), size=min(60000, len(Xte)), replace=False)
    imp = permutation_importance(gbm, Xte.iloc[idx], yte.iloc[idx],
                                 n_repeats=3, random_state=7)
    pd.DataFrame({"feature": feat_cols,
                  "auc_drop": imp.importances_mean}).sort_values(
        "auc_drop", ascending=False).to_csv(DATA / "model_importance.csv", index=False)
    cal = pd.DataFrame({"pred": pred, "y": yte.values})
    cal["decile"] = pd.qcut(cal.pred, 10, duplicates="drop")
    cal.groupby("decile", observed=True).agg(
        n=("y", "size"), pred_mean=("pred", "mean"),
        actual=("y", "mean")).round(3).to_csv(DATA / "model_calibration.csv")

    (DATA / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
