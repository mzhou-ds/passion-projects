"""Analysis leg 3: what predicts staying in the DJ Mag top 5?

Panel: every artist-year in the top 5, 1997-2025 (2026 has no t+1 yet).
Target: artist is in the top 5 again in year t+1.
Model: HistGradientBoostingClassifier + permutation importance, with a
logistic-regression cross-check. Honest about n=145.
Outputs: data/model_results.json
"""
import json, os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

long = pd.read_csv(os.path.join(DATA, "djmag_long.csv"))
long = long.sort_values(["artist", "year"])

rows = []
for artist, g in long.groupby("artist"):
    g = g.reset_index(drop=True)
    years = g["year"].tolist()
    for i, r in g.iterrows():
        y = int(r["year"])
        if y >= 2026:
            continue
        # consecutive tenure through year y
        tenure = 1
        j = i - 1
        while j >= 0 and int(g.loc[j, "year"]) == int(g.loc[j + 1, "year"]) - 1:
            tenure += 1
            j -= 1
        prev_rank = int(g.loc[i - 1, "rank"]) if i > 0 and int(g.loc[i - 1, "year"]) == y - 1 else None
        rows.append({
            "artist": artist, "year": y, "rank": int(r["rank"]),
            "years_in_top5_so_far": int(i + 1),
            "tenure_so_far": tenure,
            "ever_no1_so_far": int((g.loc[:i, "rank"] == 1).any()),
            "rank_change": (int(r["rank"]) - prev_rank) if prev_rank is not None else 0,
            "debut": int(prev_rank is None),
            "dutch": int(r["country"] == "Netherlands"),
            "modern_era": int(y >= 2010),
            "returned_next_year": int(y + 1 in years),
        })
panel = pd.DataFrame(rows)
panel.to_csv(os.path.join(DATA, "panel_return.csv"), index=False)

FEATS = ["rank", "years_in_top5_so_far", "tenure_so_far", "ever_no1_so_far",
         "rank_change", "debut", "dutch", "modern_era"]
X, y = panel[FEATS], panel["returned_next_year"]
res = {"n": len(panel), "base_rate_return": float(y.mean()),
       "n_artists": int(panel["artist"].nunique())}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=7)
gb = HistGradientBoostingClassifier(random_state=7, max_iter=200, learning_rate=0.08,
                                    max_leaf_nodes=7)
pred = cross_val_predict(gb, X, y, cv=cv, method="predict_proba")[:, 1]
res["gb_auc_cv"] = float(roc_auc_score(y, pred))
res["gb_accuracy_cv"] = float(accuracy_score(y, pred > 0.5))
gb.fit(X, y)
pi = permutation_importance(gb, X, y, n_repeats=30, random_state=7)
res["gb_permutation_importance"] = {f: round(float(v), 3) for f, v in
    sorted(zip(FEATS, pi.importances_mean), key=lambda t: -t[1])}
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
pred_lr = cross_val_predict(lr, X, y, cv=cv, method="predict_proba")[:, 1]
res["lr_auc_cv"] = float(roc_auc_score(y, pred_lr))
lr.fit(X, y)
res["lr_coefs"] = {f: round(float(c), 3) for f, c in
                   zip(FEATS, lr[-1].coef_[0])}

# raw conditional return rates (the interpretable core)
def rate(mask, label):
    sub = panel[mask]
    res[f"return_rate_{label}"] = {"n": int(len(sub)), "rate": float(sub["returned_next_year"].mean()) if len(sub) else None}
rate(panel["rank"] == 1, "rank1")
rate(panel["rank"] == 5, "rank5")
rate(panel["tenure_so_far"] >= 5, "tenure_ge5")
rate(panel["tenure_so_far"] <= 1, "tenure_le1")
rate(panel["debut"] == 1, "debut")
rate(panel["debut"] == 0, "non_debut")
rate(panel["ever_no1_so_far"] == 1, "ever_no1")
rate(panel["ever_no1_so_far"] == 0, "never_no1")
rate(panel["modern_era"] == 1, "modern_era")
rate(panel["modern_era"] == 0, "early_era")
# 2026 top 5: model-implied return probabilities (trained on all data)
cur = long[long["year"] == 2026].copy()
probs = []
for _, r in cur.iterrows():
    g = long[long["artist"] == r["artist"]].sort_values("year")
    yrs = g["year"].tolist()
    tenure = 1
    for k in range(len(yrs) - 2, -1, -1):
        if yrs[k + 1] - yrs[k] == 1:
            tenure += 1
        else:
            break
    prev = g[g["year"] == 2025]
    feat = pd.DataFrame([{
        "rank": int(r["rank"]), "years_in_top5_so_far": len(yrs),
        "tenure_so_far": tenure,
        "ever_no1_so_far": int((g["rank"] == 1).any()),
        "rank_change": int(r["rank"]) - int(prev["rank"].iloc[0]) if len(prev) else 0,
        "debut": int(len(prev) == 0), "dutch": int(r["country"] == "Netherlands"),
        "modern_era": 1}])
    probs.append({"artist": r["artist"], "rank_2026": int(r["rank"]),
                  "p_return_2027": round(float(gb.predict_proba(feat)[0, 1]), 2)})
res["p_return_2027_for_2026_top5"] = probs

json.dump(res, open(os.path.join(DATA, "model_results.json"), "w"), indent=2)
print(json.dumps(res, indent=2))
