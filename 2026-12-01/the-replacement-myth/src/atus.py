"""ATUS triangulation (2019 vs 2024): minutes/day with friends / relatives /
neighbors / spouse present, from time diaries. Who-codes (2019 and 2024 files):
54 friends, 56 neighbors/acquaintances, 20 spouse, 21 unmarried partner,
22 own household child, 23 grandchild, 24 parent, 25 brother/sister,
26 other related person, 51 parents not in household, 52/53 other non-HH family.
Weights (TUFINLWGT) used when atuswgts files are present, else unweighted.
Demographics (TEAGE, TESEX, TEMARSTL) used when atusresp files are present.
"""
import os
import pandas as pd
import numpy as np

RAW = 'data/raw/atus'
REL_CHILD = [22]
REL_OTHER = [23, 24, 25, 26, 51, 52, 53]
REL = REL_CHILD + REL_OTHER
FRIEND = [54]
NEIGH = [56]
SPOUSE = [20, 21]


def load_year(year):
    act = pd.read_csv(f'{RAW}/atusact_{year}.dat')
    who = pd.read_csv(f'{RAW}/atuswho_{year}.dat')
    act = act[['TUCASEID', 'TUACTIVITY_N', 'TUACTDUR24', 'TRCODE']].copy()
    act['TRCODE'] = act['TRCODE'].astype(str).str.zfill(6)
    who = who[['TUCASEID', 'TUACTIVITY_N', 'TUWHO_CODE']].copy()
    return act, who


def person_minutes(act, who):
    """Per-person minutes by who-type, for all activities and for socializing
    activities only (TRCODE tier 12 = socializing/relaxing/leisure)."""
    m = act.merge(who, on=['TUCASEID', 'TUACTIVITY_N'], how='left')
    # An activity can list several people; minutes count once per who-type.
    m['is_social'] = m['TRCODE'].str.startswith('12')
    out = {}
    for label, codes in [('friend', FRIEND), ('relative', REL),
                         ('own_child', REL_CHILD), ('other_relative', REL_OTHER),
                         ('neighbor', NEIGH), ('spouse', SPOUSE)]:
        sub = m[m['TUWHO_CODE'].isin(codes)]
        g = sub.groupby('TUCASEID')['TUACTDUR24'].sum()
        out[label] = g
        gs = sub[sub['is_social']].groupby('TUCASEID')['TUACTDUR24'].sum()
        out[label + '_social'] = gs
    # Total socializing minutes (tier 12) regardless of who
    out['social_total'] = m[m['is_social']].groupby('TUCASEID')['TUACTDUR24'].sum()
    # Solo leisure: tier-12 activities with nobody (who 18/19) or no who row
    solo = m[m['is_social'] & (m['TUWHO_CODE'].isna() | m['TUWHO_CODE'].isin([18, 19]))]
    out['solo_social'] = solo.groupby('TUCASEID')['TUACTDUR24'].sum()
    cases = act['TUCASEID'].unique()
    df = pd.DataFrame({'TUCASEID': cases})
    for k, v in out.items():
        df[k] = df['TUCASEID'].map(v).fillna(0.0)
    return df


def main():
    rows = {}
    for year in [2019, 2024]:
        act, who = load_year(year)
        print(f'{year}: {len(act):,} activities, {act["TUCASEID"].nunique():,} respondents, '
              f'{len(who):,} who-rows')
        print('  who-code counts:', who['TUWHO_CODE'].value_counts().head(12).to_dict())
        pm = person_minutes(act, who)
        # weights + demographics from the respondent file (TUFINLWGT is the
        # final weight; TRTFRIEND etc. are BLS's own summary measures)
        rpath = f'{RAW}/atusresp_{year}.dat'
        if os.path.exists(rpath):
            r = pd.read_csv(rpath)
            keep = [c for c in ['TUCASEID', 'TULINENO', 'TUFINLWGT', 'TRTFRIEND', 'TRTFAMILY',
                                'TRTSPOUSE', 'TRTALONE', 'TRTCC', 'TUDIARYDAY']
                    if c in r.columns]
            pm = pm.merge(r[keep], on='TUCASEID', how='left')
            pm['w'] = pm['TUFINLWGT'].fillna(1.0)
        else:
            pm['w'] = 1.0
        cpath = f'{RAW}/atuscps_{year}_slim.csv'
        if os.path.exists(cpath):
            # Slim extract (respondent rows only): TUCASEID, TULINENO, PRTAGE,
            # PESEX, PEMARITL. Built from the full ATUS-CPS file; see README.
            c = pd.read_csv(cpath)
            keep = [x for x in ['TUCASEID', 'TULINENO', 'PRTAGE', 'PESEX', 'PEMARITL']
                    if x in c.columns]
            pm = pm.merge(c[keep], on=['TUCASEID', 'TULINENO'], how='left')
            pm = pm.rename(columns={'PRTAGE': 'TEAGE', 'PESEX': 'TESEX',
                                    'PEMARITL': 'TEMARSTL'})
        rows[year] = pm
        pm.to_pickle(f'data/atus_person_{year}.pkl')

    for year, pm in rows.items():
        w = pm['w'].fillna(1.0)
        print(f'\n=== {year} (n={len(pm):,}) weighted mean minutes/day ===')
        for c in ['friend', 'own_child', 'other_relative', 'relative', 'neighbor',
                  'spouse', 'friend_social', 'other_relative_social', 'solo_social',
                  'social_total']:
            print(f'  {c:22s} {np.average(pm[c], weights=w):6.1f}')
        if 'TRTFRIEND' in pm.columns:
            print('  --- BLS summary-variable cross-check ---')
            for c in ['TRTFRIEND', 'TRTFAMILY', 'TRTSPOUSE', 'TRTALONE']:
                print(f'  {c:22s} {np.average(pm[c], weights=w):6.1f}')
        for c in ['friend', 'relative', 'neighbor']:
            print(f'  share with zero {c} minutes: {(pm[c] == 0).mean():.3f}')
        print(f'  share with zero social minutes of any kind: {(pm["social_total"] == 0).mean():.3f}')

    print('\n=== 2019 -> 2024 change (weighted) ===')
    for c in ['friend', 'own_child', 'other_relative', 'relative', 'neighbor',
              'spouse', 'friend_social', 'other_relative_social', 'solo_social',
              'social_total']:
        a = np.average(rows[2019][c], weights=rows[2019]['w'].fillna(1.0))
        b = np.average(rows[2024][c], weights=rows[2024]['w'].fillna(1.0))
        print(f'  {c:22s} {a:6.1f} -> {b:6.1f}  ({(b - a):+6.1f} min, {(b / a - 1) * 100:+.1f}%)')
    if 'TRTFRIEND' in rows[2019].columns:
        print('  --- BLS summary vars ---')
        for c in ['TRTFRIEND', 'TRTFAMILY', 'TRTSPOUSE', 'TRTALONE']:
            a = np.average(rows[2019][c], weights=rows[2019]['w'].fillna(1.0))
            b = np.average(rows[2024][c], weights=rows[2024]['w'].fillna(1.0))
            print(f'  {c:22s} {a:6.1f} -> {b:6.1f}  ({(b - a):+6.1f} min, {(b / a - 1) * 100:+.1f}%)')

    if 'TEAGE' in rows[2019].columns:
        print('\n=== Friend minutes by age band ===')
        for year, pm in rows.items():
            pm = pm.copy()
            pm['ageband'] = pd.cut(pm['TEAGE'], [14, 24, 29, 39, 49, 59, 69, 89],
                                   labels=['18-24', '25-29', '30-39', '40-49',
                                           '50-59', '60-69', '70+'])
            g = pm.groupby('ageband', observed=True).apply(
                lambda x: np.average(x['friend'], weights=x['w'].fillna(1.0)))
            print(f'{year}:', {str(k): round(v, 1) for k, v in g.items()})
        print('\n=== Zero-friend-day share by age band ===')
        for year, pm in rows.items():
            pm = pm.copy()
            pm['ageband'] = pd.cut(pm['TEAGE'], [14, 24, 29, 39, 49, 59, 69, 89],
                                   labels=['18-24', '25-29', '30-39', '40-49',
                                           '50-59', '60-69', '70+'])
            g = pm.groupby('ageband', observed=True).apply(lambda x: (x['friend'] == 0).mean())
            print(f'{year}:', {str(k): round(v, 3) for k, v in g.items()})


if __name__ == '__main__':
    main()
