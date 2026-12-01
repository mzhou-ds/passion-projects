"""Follow-up: is the 2020s drop a COVID/mode artifact? Year-by-year 2016-2024,
plus the substitution test with controls (OLS with HC1 SEs, numpy only),
plus pooled correlations by decade."""
import pandas as pd
import numpy as np

EVENINGS_PER_MONTH = {1: 25.0, 2: 12.0, 3: 4.0, 4: 1.0, 5: 0.33, 6: 0.08, 7: 0.0}
ITEMS = ['socfrend', 'socrel', 'socommun', 'socbar']
LABELS = {'socfrend': 'friends', 'socrel': 'relatives', 'socommun': 'neighbors',
          'socbar': 'at a bar'}


def load():
    df = pd.read_pickle('data/raw/gss_subset.pkl')
    for v in ITEMS:
        df[v + '_pm'] = df[v].map(EVENINGS_PER_MONTH)
    return df


def wmean(g, col, w):
    s = g[col].dropna()
    if len(s) == 0:
        return np.nan
    return float(np.average(s.values, weights=w.loc[s.index].values))


def ols_hc1(X, y, names):
    """OLS with HC1 robust standard errors. Returns DataFrame of results."""
    n, k = X.shape
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    meat = (X * (resid ** 2)[:, None]).T @ X
    bread = np.linalg.inv(X.T @ X)
    cov = bread @ meat @ bread * n / (n - k)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    return pd.DataFrame({'coef': beta, 'se': se, 't': t}, index=names)


def dummies(s, prefix, drop_first=True):
    d = pd.get_dummies(s, prefix=prefix, dummy_na=False, drop_first=drop_first,
                       dtype=float)
    return d


def main():
    df = load()
    w = df['wtssall'].fillna(1.0)

    print('=== Year-by-year means, 2016-2024 (weighted) ===')
    recent = df[df['year'] >= 2016]
    for v in ITEMS:
        m = recent.groupby('year').apply(lambda g: wmean(g, v + '_pm', w))
        print(f'{LABELS[v]:10s}', ' '.join(f'{int(y)}:{x:.2f}' for y, x in m.items()),
              ' n:', dict(recent.groupby('year')[v].count()))

    print('\n=== Total social evenings/month by year 2016-2024 ===')
    recent = recent.copy()
    recent['total_pm'] = recent[[c + '_pm' for c in ITEMS]].sum(axis=1, min_count=4)
    print(recent.groupby('year').apply(lambda g: wmean(g, 'total_pm', w)).round(2).to_string())

    print('\n=== Socially-empty share by year 2016-2024 ===')
    sub = df.dropna(subset=ITEMS).copy()
    sub['empty'] = (sub[ITEMS] >= 5).all(axis=1).astype(int)
    print(sub[sub['year'] >= 2016].groupby('year')['empty'].agg(['mean', 'count']).round(3).to_string())

    print('\n=== Pooled within-decade correlations (person-level, all ages) ===')
    df['decade'] = (df['year'] // 10 * 10).astype(int)
    for dec, g in df.groupby('decade'):
        c = g[['socfrend_pm', 'socrel_pm', 'socommun_pm', 'socbar_pm']].corr()
        print(f"{dec}: r(friend,rel)={c.loc['socfrend_pm','socrel_pm']:+.3f} "
              f"r(friend,neigh)={c.loc['socfrend_pm','socommun_pm']:+.3f} "
              f"r(friend,bar)={c.loc['socfrend_pm','socbar_pm']:+.3f} "
              f"r(rel,neigh)={c.loc['socrel_pm','socommun_pm']:+.3f} n={len(g)}")

    print('\n=== OLS: friend evenings on other evenings + controls ===')
    d = df.dropna(subset=['socfrend_pm', 'socrel_pm', 'socommun_pm', 'socbar_pm',
                          'age', 'sex', 'marital', 'degree', 'childs']).copy()
    d['ageband'] = pd.cut(d['age'], [17, 24, 29, 39, 49, 59, 69, 89],
                          labels=['18-24', '25-29', '30-39', '40-49',
                                  '50-59', '60-69', '70+'])
    d = d.dropna(subset=['ageband'])
    X = pd.DataFrame({'const': 1.0, 'rel_pm': d['socrel_pm'].values,
                      'neigh_pm': d['socommun_pm'].values,
                      'bar_pm': d['socbar_pm'].values,
                      'age': d['age'].values,
                      'female': (d['sex'] == 2).astype(float).values,
                      'childs': d['childs'].values}, index=d.index)
    X = pd.concat([X, dummies(d['ageband'], 'ab'), dummies(d['marital'], 'mar'),
                   dummies(d['degree'], 'deg'), dummies(d['decade'], 'dec')],
                  axis=1)
    X = X.astype(float)
    y = d['socfrend_pm'].values
    res = ols_hc1(X.values, y, list(X.columns))
    print(res.loc[['rel_pm', 'neigh_pm', 'bar_pm', 'age', 'female', 'childs']].round(3).to_string())
    print('R^2 =', round(1 - ((y - X.values @ res['coef'].values) ** 2).sum() /
                          ((y - y.mean()) ** 2).sum(), 3), ' n =', len(d))

    print('\n=== Same OLS, 2020s only (2021/2022/2024) ===')
    d2 = d[d['year'] >= 2021]
    X2 = X.loc[d2.index].drop(columns=[c for c in X.columns if c.startswith('dec_')])
    y2 = d2['socfrend_pm'].values
    res2 = ols_hc1(X2.values, y2, list(X2.columns))
    print(res2.loc[['rel_pm', 'neigh_pm', 'bar_pm']].round(3).to_string())

    print('\n=== OLS: total social evenings on decade (age-band adjusted) ===')
    d3 = df.dropna(subset=['age', 'sex', 'marital', 'degree', 'childs']).copy()
    d3['total_pm'] = d3[[c + '_pm' for c in ITEMS]].sum(axis=1, min_count=4)
    d3 = d3.dropna(subset=['total_pm'])
    d3['ageband'] = pd.cut(d3['age'], [17, 24, 29, 39, 49, 59, 69, 89],
                           labels=['18-24', '25-29', '30-39', '40-49',
                                   '50-59', '60-69', '70+'])
    d3 = d3.dropna(subset=['ageband'])
    X3 = pd.DataFrame({'const': 1.0,
                       'female': (d3['sex'] == 2).astype(float).values,
                       'childs': d3['childs'].values}, index=d3.index)
    X3 = pd.concat([X3, dummies(d3['ageband'], 'ab'), dummies(d3['marital'], 'mar'),
                    dummies(d3['degree'], 'deg'), dummies(d3['decade'], 'dec')],
                   axis=1).astype(float)
    y3 = d3['total_pm'].values
    res3 = ols_hc1(X3.values, y3, list(X3.columns))
    dec_rows = [c for c in res3.index if c.startswith('dec_')]
    print(res3.loc[dec_rows].round(3).to_string())
    print('(decade coefficients are evenings/month vs the 1970s, age/marital/degree/childs held fixed)')


if __name__ == '__main__':
    main()
