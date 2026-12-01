"""The Replacement Myth: nothing replaced your friends.

Consolidated analysis. Inputs (in data/):
  data/raw/gss_subset.pkl  -- GSS Cumulative 1972-2024, 22 variables, n=75,699
  data/atus_person_2019.pkl, data/atus_person_2024.pkl -- ATUS person-minutes
Outputs (in output/): headline tables as CSV.
See README.md for the argument; see src/explore*.py, src/model.py, src/atus.py
for the full exploration trail.
"""
import os
import numpy as np
import pandas as pd

EV = {1: 25.0, 2: 12.0, 3: 4.0, 4: 1.0, 5: 0.33, 6: 0.08, 7: 0.0}
ITEMS = ['socfrend', 'socrel', 'socommun', 'socbar']
LABELS = {'socfrend': 'friends', 'socrel': 'relatives', 'socommun': 'neighbors',
          'socbar': 'at a bar'}
AGEBANDS = [17, 24, 29, 39, 49, 59, 69, 89]
AGE_LABELS = ['18-24', '25-29', '30-39', '40-49', '50-59', '60-69', '70+']

os.makedirs('output', exist_ok=True)


def wmean(g, col, w):
    s = g[col].dropna()
    if len(s) == 0:
        return np.nan
    return float(np.average(s.values, weights=w.loc[s.index].values))


def ols_hc1(X, y, names):
    n, k = X.shape
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    meat = (X * (resid ** 2)[:, None]).T @ X
    bread = np.linalg.inv(X.T @ X)
    cov = bread @ meat @ bread * n / (n - k)
    se = np.sqrt(np.diag(cov))
    return pd.DataFrame({'coef': beta, 'se': se, 't': beta / se}, index=names)


def dummies(s, prefix):
    return pd.get_dummies(s, prefix=prefix, dummy_na=False, drop_first=True, dtype=float)


def main():
    df = pd.read_pickle('data/raw/gss_subset.pkl')
    for v in ITEMS:
        df[v + '_pm'] = df[v].map(EV)
    df['decade'] = (df['year'] // 10 * 10).astype(int)
    df['total_pm'] = df[[c + '_pm' for c in ITEMS]].sum(axis=1, min_count=4)
    df['ageband'] = pd.cut(df['age'], AGEBANDS, labels=AGE_LABELS)
    w = df['wtssall'].fillna(1.0)

    # 1. Portfolio by decade (weighted means)
    rows = []
    for dec, g in df.groupby('decade'):
        row = {'decade': dec}
        for v in ITEMS:
            row[LABELS[v]] = wmean(g, v + '_pm', w)
        row['total'] = wmean(g, 'total_pm', w)
        rows.append(row)
    t1 = pd.DataFrame(rows)
    t1.to_csv('output/table1_portfolio_by_decade.csv', index=False)
    print(t1.round(2).to_string(index=False))

    # 2. Portfolio by age band x decade (friends + total)
    t2 = df.groupby(['ageband', 'decade'], observed=True).apply(
        lambda g: pd.Series({'friend_pm': wmean(g, 'socfrend_pm', w),
                             'total_pm': wmean(g, 'total_pm', w)}))
    t2.to_csv('output/table2_portfolio_by_age_decade.csv')
    print('\n', t2.round(2).to_string())

    # 3. Socially-empty share by decade and by age band x decade
    sub = df.dropna(subset=ITEMS).copy()
    sub['empty'] = (sub[ITEMS] >= 5).all(axis=1).astype(int)
    t3 = sub.groupby('decade')['empty'].agg(['mean', 'count']).reset_index()
    t3.columns = ['decade', 'empty_share', 'n']
    t3.to_csv('output/table3_empty_by_decade.csv', index=False)
    t3b = sub.pivot_table(index='ageband', columns='decade', values='empty',
                          aggfunc='mean', observed=True)
    t3b.to_csv('output/table3b_empty_by_age_decade.csv')
    print('\n', t3.round(3).to_string(index=False))
    print('\n', t3b.round(3).to_string())

    # 4. Substitution test: pooled correlations by decade
    rows = []
    for dec, g in df.groupby('decade'):
        c = g[['socfrend_pm', 'socrel_pm', 'socommun_pm', 'socbar_pm']].corr()
        rows.append({'decade': dec,
                     'r_friend_rel': c.loc['socfrend_pm', 'socrel_pm'],
                     'r_friend_neigh': c.loc['socfrend_pm', 'socommun_pm'],
                     'r_friend_bar': c.loc['socfrend_pm', 'socbar_pm'],
                     'r_rel_neigh': c.loc['socrel_pm', 'socommun_pm'],
                     'n': len(g)})
    t4 = pd.DataFrame(rows)
    t4.to_csv('output/table4_correlations_by_decade.csv', index=False)
    print('\n', t4.round(3).to_string(index=False))

    # 5. OLS with controls: friend evenings on other evenings
    d = df.dropna(subset=['socfrend_pm', 'socrel_pm', 'socommun_pm', 'socbar_pm',
                          'age', 'sex', 'marital', 'degree', 'childs', 'ageband']).copy()
    X = pd.DataFrame({'const': 1.0, 'rel_pm': d['socrel_pm'].values,
                      'neigh_pm': d['socommun_pm'].values,
                      'bar_pm': d['socbar_pm'].values,
                      'age': d['age'].values,
                      'female': (d['sex'] == 2).astype(float).values,
                      'childs': d['childs'].values}, index=d.index)
    X = pd.concat([X, dummies(d['ageband'], 'ab'), dummies(d['marital'], 'mar'),
                   dummies(d['degree'], 'deg'), dummies(d['decade'], 'dec')], axis=1).astype(float)
    res = ols_hc1(X.values, d['socfrend_pm'].values, list(X.columns))
    res.loc[['rel_pm', 'neigh_pm', 'bar_pm', 'age', 'female', 'childs']].to_csv(
        'output/table5_substitution_ols.csv')
    print('\nSubstitution OLS (key coefs):')
    print(res.loc[['rel_pm', 'neigh_pm', 'bar_pm', 'age', 'female', 'childs']].round(3).to_string())
    d2 = d[d['year'] >= 2021]
    X2 = X.loc[d2.index].drop(columns=[c for c in X.columns if c.startswith('dec_')])
    res2 = ols_hc1(X2.values, d2['socfrend_pm'].values, list(X2.columns))
    res2.loc[['rel_pm', 'neigh_pm', 'bar_pm']].to_csv('output/table5b_substitution_ols_2020s.csv')
    print('\n2020s only:')
    print(res2.loc[['rel_pm', 'neigh_pm', 'bar_pm']].round(3).to_string())

    # 6. Year-level 2016-2024 (the COVID/mode check)
    rec = df[df['year'] >= 2016]
    rows = []
    for yr, g in rec.groupby('year'):
        row = {'year': yr}
        for v in ITEMS:
            row[LABELS[v]] = wmean(g, v + '_pm', w)
        row['total'] = wmean(g, 'total_pm', w)
        row['empty'] = sub[(sub['year'] == yr)]['empty'].mean()
        rows.append(row)
    t6 = pd.DataFrame(rows)
    t6.to_csv('output/table6_recent_years.csv', index=False)
    print('\n', t6.round(2).to_string(index=False))

    # 7. ATUS summary (from person-level files built by src/atus.py)
    rows = []
    for year in [2019, 2024]:
        pm = pd.read_pickle(f'data/atus_person_{year}.pkl')
        wt = pm['w'].fillna(1.0)
        row = {'year': year, 'n': len(pm)}
        for c in ['friend', 'own_child', 'other_relative', 'neighbor', 'spouse',
                  'friend_social', 'solo_social', 'social_total']:
            row[c] = float(np.average(pm[c], weights=wt))
        row['zero_friend_day'] = float((pm['friend'] == 0).mean())
        row['zero_neighbor_day'] = float((pm['neighbor'] == 0).mean())
        rows.append(row)
    t7 = pd.DataFrame(rows)
    t7.to_csv('output/table7_atus_2019_2024.csv', index=False)
    print('\n', t7.round(2).to_string(index=False))
    print('\nAll tables written to output/.')


if __name__ == '__main__':
    main()
