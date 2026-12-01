"""Charts for The Replacement Myth. Reads output/*.csv (from src/analysis.py)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({
    'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'axes.grid.axis': 'y', 'grid.alpha': 0.3,
    'figure.dpi': 150, 'savefig.bbox': 'tight',
})
C = {'friends': '#2e6f9e', 'relatives': '#7fb069', 'neighbors': '#e07a5f',
     'bar': '#b7b7b7', 'empty': '#c0392b', 'pre': '#9db8c9', 'post': '#c0392b',
     '2019': '#2e6f9e', '2024': '#e07a5f'}
os.makedirs('charts', exist_ok=True)

# 1. The portfolio: stacked evenings/month by decade
t1 = pd.read_csv('output/table1_portfolio_by_decade.csv')
fig, ax = plt.subplots(figsize=(8, 4.6))
x = np.arange(len(t1))
bottom = np.zeros(len(t1))
for col, label in [('friends', 'Friends'), ('relatives', 'Relatives'),
                   ('neighbors', 'Neighbors'), ('at a bar', 'At a bar')]:
    ax.bar(x, t1[col], bottom=bottom, label=label, color=C[col.lower().split()[0]] if col != 'at a bar' else C['bar'])
    bottom += t1[col].values
for i, tot in enumerate(t1['total']):
    ax.text(i, tot + 0.4, f'{tot:.1f}', ha='center', fontsize=10, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels([f"{int(d)}s" for d in t1['decade']])
ax.set_ylabel('Social evenings per month')
ax.set_title('The social portfolio shrank everywhere at once — nothing took the slack',
             fontsize=12, fontweight='bold', loc='left')
ax.legend(frameon=False, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.12))
ax.set_ylim(0, 19.5)
fig.savefig('charts/chart1_portfolio.png')
plt.close(fig)

# 2. Socially empty: by decade, and by age band 2010s vs 2020s
t3 = pd.read_csv('output/table3_empty_by_decade.csv')
t3b = pd.read_csv('output/table3b_empty_by_age_decade.csv', index_col=0)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
ax = axes[0]
ax.plot(t3['decade'], t3['empty_share'] * 100, marker='o', color=C['empty'], lw=2.5)
for d, v in zip(t3['decade'], t3['empty_share']):
    ax.annotate(f'{v * 100:.1f}%', (d, v * 100), textcoords='offset points',
                xytext=(0, 8), ha='center', fontsize=10, fontweight='bold')
ax.set_xticks(t3['decade'])
ax.set_xticklabels([f"{int(d)}s" for d in t3['decade']])
ax.set_ylabel('% with essentially no social evenings')
ax.set_title('Socially empty: flat for 40 years,\nthen doubled in one decade', fontsize=11, fontweight='bold', loc='left')
ax.set_ylim(0, 20)
ax = axes[1]
ages = list(t3b.index)
x = np.arange(len(ages))
wdt = 0.38
ax.bar(x - wdt / 2, t3b['2010'] * 100, wdt, label='2010s', color=C['pre'])
ax.bar(x + wdt / 2, t3b['2020'] * 100, wdt, label='2020s', color=C['post'])
ax.set_xticks(x)
ax.set_xticklabels(ages, rotation=30, ha='right')
ax.set_ylabel('% socially empty')
ax.set_title('The young closed most of the gap\nwith the old', fontsize=11, fontweight='bold', loc='left')
ax.legend(frameon=False)
ax.set_ylim(0, 24)
fig.tight_layout()
fig.savefig('charts/chart2_empty.png')
plt.close(fig)

# 3. Substitution test: correlations by decade (all positive, rising)
t4 = pd.read_csv('output/table4_correlations_by_decade.csv')
fig, ax = plt.subplots(figsize=(8, 4.4))
x = np.arange(len(t4))
wdt = 0.25
for i, (col, label) in enumerate([('r_friend_rel', 'friends x relatives'),
                                  ('r_friend_neigh', 'friends x neighbors'),
                                  ('r_friend_bar', 'friends x bar')]):
    ax.bar(x + (i - 1) * wdt, t4[col], wdt, label=label,
           color=[C['friends'], C['neighbors'], C['bar']][i])
ax.axhline(0, color='black', lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels([f"{int(d)}s" for d in t4['decade']])
ax.set_ylabel('Correlation within age band x decade')
ax.set_title('If family replaced friends, these would be negative. They never are.',
             fontsize=12, fontweight='bold', loc='left')
ax.legend(frameon=False, loc='upper left')
ax.set_ylim(0, 0.32)
fig.savefig('charts/chart3_substitution.png')
plt.close(fig)

# 4. ATUS minutes: 2019 vs 2024
t7 = pd.read_csv('output/table7_atus_2019_2024.csv')
labels = ['friend', 'other_relative', 'neighbor', 'spouse', 'own_child', 'solo_social']
names = ['With friends', 'With other\nrelatives', 'With\nneighbors', 'With spouse', 'With own\nchildren', 'Solo leisure']
a = t7[t7['year'] == 2019].iloc[0]
b = t7[t7['year'] == 2024].iloc[0]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
x = np.arange(len(labels))
wdt = 0.38
ax.bar(x - wdt / 2, [a[c] for c in labels], wdt, label='2019', color=C['2019'])
ax.bar(x + wdt / 2, [b[c] for c in labels], wdt, label='2024', color=C['2024'])
for i, c in enumerate(labels):
    pct = (b[c] / a[c] - 1) * 100
    ax.text(i, max(a[c], b[c]) + 6, f'{pct:+.0f}%', ha='center', fontsize=10,
            fontweight='bold', color='#c0392b' if pct < 0 else '#2e7d32')
ax.set_xticks(x)
ax.set_xticklabels(names)
ax.set_ylabel('Minutes per day')
ax.set_title('Time diaries agree: friends and neighbors lost; spouse and kids flat;\nthe gap went to solo time',
             fontsize=12, fontweight='bold', loc='left')
ax.legend(frameon=False)
ax.set_ylim(0, 195)
fig.savefig('charts/chart4_atus.png')
plt.close(fig)
print('charts written')
