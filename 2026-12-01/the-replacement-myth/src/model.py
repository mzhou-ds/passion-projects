"""Model: what predicts being socially empty? Gradient boosting + permutation
importance, trained pre-2020 vs in the 2020s, plus a regression model for total
social evenings. Uses the venv sklearn."""
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, r2_score

EVENINGS_PER_MONTH = {1: 25.0, 2: 12.0, 3: 4.0, 4: 1.0, 5: 0.33, 6: 0.08, 7: 0.0}
ITEMS = ['socfrend', 'socrel', 'socommun', 'socbar']

df = pd.read_pickle('data/raw/gss_subset.pkl')
for v in ITEMS:
    df[v + '_pm'] = df[v].map(EVENINGS_PER_MONTH)
df['decade'] = (df['year'] // 10 * 10).astype(int)
df['total_pm'] = df[[c + '_pm' for c in ITEMS]].sum(axis=1, min_count=4)
sub = df.dropna(subset=ITEMS).copy()
sub['empty'] = (sub[ITEMS] >= 5).all(axis=1).astype(int)

# Features: demographics + work + life circumstances. All pre-existing GSS vars.
FEATS = ['age', 'sex', 'marital', 'degree', 'childs', 'sibs', 'wrkstat',
         'hrs1', 'realinc', 'region', 'happy', 'health']
d = sub.dropna(subset=FEATS + ['total_pm']).copy()
print('model rows:', len(d), ' empty rate:', round(d['empty'].mean(), 3))
X = d[FEATS].copy()
X['sex'] = (X['sex'] == 2).astype(int)
# categorical codes as-is (trees handle ordinal-ish codes; degree/marital/region/wrkstat/happy/health are ordered or nominal)
for c in FEATS:
    X[c] = pd.to_numeric(X[c], errors='coerce')
X = X.fillna(X.median(numeric_only=True))

d['era'] = np.where(d['year'] >= 2021, '2020s', 'pre-2020')


def run_classifier(mask, label):
    dd = d[mask]
    Xd, yd = X.loc[dd.index], dd['empty'].values
    Xtr, Xte, ytr, yte = train_test_split(Xd, yd, test_size=0.25, random_state=7)
    clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06,
                                         max_leaf_nodes=31, random_state=7)
    clf.fit(Xtr, ytr)
    auc = roc_auc_score(yte, clf.predict_proba(Xte)[:, 1])
    pi = permutation_importance(clf, Xte, yte, n_repeats=5, random_state=7,
                                scoring='roc_auc')
    imp = pd.Series(pi.importances_mean, index=Xd.columns).sort_values(ascending=False)
    print(f'\n[{label}] n={len(dd)} empty={yd.mean():.3f} AUC={auc:.3f}')
    print(imp.round(3).to_string())
    return clf, imp


clf_all, imp_all = run_classifier(np.ones(len(d), dtype=bool), 'all years')
clf_pre, imp_pre = run_classifier(d['era'] == 'pre-2020', 'pre-2020')
clf_20s, imp_20s = run_classifier(d['era'] == '2020s', '2020s')

print('\n=== Importance rank change: pre-2020 vs 2020s ===')
cmp = pd.DataFrame({'pre2020': imp_pre, 'y2020s': imp_20s}).fillna(0)
cmp['delta'] = cmp['y2020s'] - cmp['pre2020']
print(cmp.sort_values('y2020s', ascending=False).round(3).to_string())

# Regression: total social evenings
print('\n=== Regression: total social evenings/month ===')
yd = d['total_pm'].values
Xtr, Xte, ytr, yte = train_test_split(X, yd, test_size=0.25, random_state=7)
reg = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06,
                                    max_leaf_nodes=31, random_state=7)
reg.fit(Xtr, ytr)
print('R2 =', round(r2_score(yte, reg.predict(Xte)), 3))
pi = permutation_importance(reg, Xte, yte, n_repeats=5, random_state=7)
imp = pd.Series(pi.importances_mean, index=X.columns).sort_values(ascending=False)
print(imp.round(3).to_string())

# Partial dependence, by hand: mean predicted total_pm by age band, holding others
print('\n=== Predicted total evenings by age band (model, all else as observed) ===')
d['pred_total'] = reg.predict(X)
d['ageband'] = pd.cut(d['age'], [17, 24, 29, 39, 49, 59, 69, 89],
                      labels=['18-24', '25-29', '30-39', '40-49',
                              '50-59', '60-69', '70+'])
print(d.groupby(['era', 'ageband'], observed=True)['pred_total'].mean().unstack(0).round(2).to_string())
print('\n=== Observed total evenings by age band x era ===')
print(d.groupby(['era', 'ageband'], observed=True)['total_pm'].mean().unstack(0).round(2).to_string())
print('\n=== Observed empty share by age band x era ===')
print(d.groupby(['era', 'ageband'], observed=True)['empty'].mean().unstack(0).round(3).to_string())

# How much of the 2020s drop is composition? Counterfactual: apply the pre-2020
# model to 2020s respondents and compare predicted vs observed.
print('\n=== Composition check: pre-2020 classifier applied to 2020s respondents ===')
d20 = d[d['era'] == '2020s']
pred_empty_rate = clf_pre.predict_proba(X.loc[d20.index])[:, 1].mean()
print(f"predicted empty rate for 2020s people using pre-2020 patterns: {pred_empty_rate:.3f}")
print(f"observed empty rate in the 2020s: {d20['empty'].mean():.3f}")
print(f"observed empty rate pre-2020: {d[d['era']=='pre-2020']['empty'].mean():.3f}")
print('Interpretation: if the predicted rate is close to the pre-2020 rate, the '
      '2020s jump is a behavior change, not a composition change.')
