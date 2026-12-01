"""Exploration: GSS social-evening items, 1972-2024.

Questions:
1. How have evenings with friends / relatives / neighbors / parents / siblings
   / at a bar changed by age band and decade?
2. Substitution test: within age x decade cells, do relative-evenings move
   against friend-evenings (substitution) or with them (complementarity)?
3. What share of Americans have essentially no social evenings of any kind?
"""
import pandas as pd
import numpy as np

RAW = 'data/raw/gss_subset.pkl'

# GSS codes: 1 almost daily, 2 several times a week, 3 several times a month,
# 4 once a month, 5 several times a year, 6 once a year, 7 never.
# Map to evenings per month (Putnam-style midpoint coding).
EVENINGS_PER_MONTH = {1: 25.0, 2: 12.0, 3: 4.0, 4: 1.0, 5: 0.33, 6: 0.08, 7: 0.0}

ITEMS = ['socfrend', 'socrel', 'socommun', 'socbar', 'socpars', 'socsibs']
LABELS = {'socfrend': 'friends', 'socrel': 'relatives', 'socommun': 'neighbors',
          'socbar': 'at a bar', 'socpars': 'parents', 'socsibs': 'siblings'}


def load():
    df = pd.read_pickle(RAW)
    return df


def main():
    df = load()
    print('rows', len(df), 'years', df['year'].min(), df['year'].max())
    for v in ITEMS:
        df[v + '_pm'] = df[v].map(EVENINGS_PER_MONTH)

    # Coverage by decade
    df['decade'] = (df['year'] // 10 * 10).astype(int)
    print('\nNon-missing counts by decade:')
    print(df.groupby('decade')[ITEMS].count().T)

    # Weighted means by decade (wtssall; fall back to unweighted where missing)
    w = df['wtssall'].fillna(1.0)
    def wmean(g, col):
        s = g[col].dropna()
        if len(s) == 0:
            return np.nan
        return float(np.average(s.values, weights=w.loc[s.index].values))

    print('\nMean evenings/month by decade (weighted):')
    for v in ITEMS:
        m = df.groupby('decade').apply(lambda g: wmean(g, v + '_pm'))
        print(f'{LABELS[v]:10s}', ' '.join(f'{x:5.2f}' for x in m.values),
              ' decades:', list(m.index))

    # By age band x decade: friends vs relatives
    df['ageband'] = pd.cut(df['age'], [17, 24, 29, 39, 49, 59, 69, 89],
                           labels=['18-24', '25-29', '30-39', '40-49',
                                   '50-59', '60-69', '70+'])
    print('\nMean friend evenings/month by age band x decade:')
    piv = df.pivot_table(index='ageband', columns='decade', values='socfrend_pm',
                         aggfunc='mean', observed=True)
    print(piv.round(2).to_string())
    print('\nMean relative evenings/month by age band x decade:')
    piv = df.pivot_table(index='ageband', columns='decade', values='socrel_pm',
                         aggfunc='mean', observed=True)
    print(piv.round(2).to_string())
    print('\nMean parent evenings/month by age band x decade:')
    piv = df.pivot_table(index='ageband', columns='decade', values='socpars_pm',
                         aggfunc='mean', observed=True)
    print(piv.round(2).to_string())
    print('\nMean sibling evenings/month by age band x decade:')
    piv = df.pivot_table(index='ageband', columns='decade', values='socsibs_pm',
                         aggfunc='mean', observed=True)
    print(piv.round(2).to_string())

    # Substitution test: within ageband x decade, corr(friend, relative) etc.
    print('\nWithin ageband x decade correlations (raw person-level):')
    for (ab, dec), g in df.groupby(['ageband', 'decade'], observed=True):
        if len(g) > 200:
            c_fr = g[['socfrend_pm', 'socrel_pm']].corr().iloc[0, 1]
            c_fp = g[['socfrend_pm', 'socpars_pm']].corr().iloc[0, 1]
            c_fs = g[['socfrend_pm', 'socsibs_pm']].corr().iloc[0, 1]
            c_fn = g[['socfrend_pm', 'socommun_pm']].corr().iloc[0, 1]
            print(f'{ab:6s} {dec}: n={len(g):5d} r(friend,rel)={c_fr:+.2f} '
                  f'r(friend,par)={c_fp:+.2f} r(friend,sib)={c_fs:+.2f} '
                  f'r(friend,neigh)={c_fn:+.2f}')

    # Socially empty: all four core items (friends, relatives, neighbors, bar)
    # at 'several times a year' or less (>=5), i.e. <1 evening/month of each.
    core = ['socfrend', 'socrel', 'socommun', 'socbar']
    sub = df.dropna(subset=core).copy()
    sub['empty'] = (sub[core] >= 5).all(axis=1).astype(int)
    sub['total_pm'] = sub[[c + '_pm' for c in core]].sum(axis=1)
    print('\nSocially empty (<=several-times-a-year on ALL of friends/relatives/neighbors/bar):')
    print(sub.groupby('decade')['empty'].agg(['mean', 'count']).round(3).to_string())
    print('\nMean total social evenings/month by decade:')
    print(sub.groupby('decade')['total_pm'].mean().round(2).to_string())
    print('\nEmpty share by age band x decade:')
    print(sub.pivot_table(index='ageband', columns='decade', values='empty',
                          aggfunc='mean', observed=True).round(3).to_string())


if __name__ == '__main__':
    main()
