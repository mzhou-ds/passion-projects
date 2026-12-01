"""Breakdowns: sex x decade, marital x decade, portfolio shares, young-adult detail."""
import pandas as pd
import numpy as np

EVENINGS_PER_MONTH = {1: 25.0, 2: 12.0, 3: 4.0, 4: 1.0, 5: 0.33, 6: 0.08, 7: 0.0}
ITEMS = ['socfrend', 'socrel', 'socommun', 'socbar']
LABELS = {'socfrend': 'friends', 'socrel': 'relatives', 'socommun': 'neighbors',
          'socbar': 'at a bar'}

df = pd.read_pickle('data/raw/gss_subset.pkl')
for v in ITEMS:
    df[v + '_pm'] = df[v].map(EVENINGS_PER_MONTH)
df['decade'] = (df['year'] // 10 * 10).astype(int)
df['total_pm'] = df[[c + '_pm' for c in ITEMS]].sum(axis=1, min_count=4)
w = df['wtssall'].fillna(1.0)


def wmean(g, col):
    s = g[col].dropna()
    return float(np.average(s.values, weights=w.loc[s.index].values)) if len(s) else np.nan


print('=== Friend share of total social evenings, by age band x decade ===')
df['ageband'] = pd.cut(df['age'], [17, 24, 29, 39, 49, 59, 69, 89],
                       labels=['18-24', '25-29', '30-39', '40-49',
                               '50-59', '60-69', '70+'])
share = df.groupby(['ageband', 'decade'], observed=True).apply(
    lambda g: wmean(g, 'socfrend_pm') / wmean(g, 'total_pm'))
print(share.unstack().round(3).to_string())

print('\n=== Total social evenings/month by sex x decade ===')
print(df.groupby(['sex', 'decade'], observed=True).apply(
    lambda g: wmean(g, 'total_pm')).unstack().round(2).to_string())
print('\n=== Friend evenings/month by sex x decade ===')
print(df.groupby(['sex', 'decade'], observed=True).apply(
    lambda g: wmean(g, 'socfrend_pm')).unstack().round(2).to_string())

print('\n=== Socially-empty share by sex x decade ===')
sub = df.dropna(subset=ITEMS).copy()
sub['empty'] = (sub[ITEMS] >= 5).all(axis=1).astype(int)
print(sub.groupby(['sex', 'decade'], observed=True)['empty'].mean().unstack().round(3).to_string())

print('\n=== Socially-empty share by marital status x decade ===')
print(sub.groupby(['marital', 'decade'], observed=True)['empty'].mean().unstack().round(3).to_string())
print('marital codes: 1 married, 2 widowed, 3 divorced, 4 separated, 5 never married')

print('\n=== Friend evenings by marital x decade (ages 25-54 only) ===')
m = df[(df['age'] >= 25) & (df['age'] <= 54)]
print(m.groupby(['marital', 'decade'], observed=True).apply(
    lambda g: wmean(g, 'socfrend_pm')).unstack().round(2).to_string())

print('\n=== Young adults (18-29): item means 2010s vs 2020s, and 2018 vs 2022 vs 2024 ===')
y = df[df['age'] <= 29]
for v in ITEMS:
    a = y[y['decade'] == 2010].groupby('year').apply(lambda g: wmean(g, v + '_pm'))
    b = y[y['decade'] == 2020].groupby('year').apply(lambda g: wmean(g, v + '_pm'))
    print(f"{LABELS[v]:10s} 2010s mean={wmean(y[y['decade']==2010], v+'_pm'):.2f} "
          f"2020s mean={wmean(y[y['decade']==2020], v+'_pm'):.2f} | "
          + ' '.join(f"{int(k)}:{val:.2f}" for k, val in list(a.items())[-2:] + list(b.items())))
print('empty share 18-29:', sub[sub['age'] <= 29].groupby('decade')['empty'].mean().round(3).to_dict())
print('empty share 18-29 by year 2016+:', sub[(sub['age'] <= 29) & (sub['year'] >= 2016)].groupby('year')['empty'].mean().round(3).to_dict())

print('\n=== Degree split: total evenings by degree x decade ===')
print(df.groupby(['degree', 'decade'], observed=True).apply(
    lambda g: wmean(g, 'total_pm')).unstack().round(2).to_string())
print('degree codes: 0 <HS, 1 HS, 2 junior college, 3 bachelor, 4 graduate')

print('\n=== Distribution of friend evenings, 2018 vs 2024 (share at each response) ===')
for yr in [2018, 2022, 2024]:
    s = df[df['year'] == yr]['socfrend'].value_counts(normalize=True).sort_index()
    print(yr, {int(k): round(v, 3) for k, v in s.items()}, 'n=', int(df[df['year'] == yr]['socfrend'].count()))
print('codes: 1 almost daily, 2 several/wk, 3 several/mo, 4 once/mo, 5 several/yr, 6 once/yr, 7 never')
