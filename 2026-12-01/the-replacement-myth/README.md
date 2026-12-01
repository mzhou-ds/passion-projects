# The Replacement Myth: Nothing Replaced Your Friends

**Build #83 — 2026-12-01 — relationships**

Everyone has a story for why you see your friends less after 30. The partner. The kids. The job. Family absorbs the hours, the story goes, and friendship is what gets cut to pay for it. This build tests that story directly, person by person, across 50 years of survey data and two waves of time diaries. The story fails. Family time does not move against friend time. It moves with it. When friendship fell off a cliff in the 2020s, every other tie fell with it, and the hours went to being alone.

## Why this would surprise someone who knows the field

The standard explanation for the friend cliff is reallocation. Sociologists call marriage and parenthood "greedy institutions" that absorb time, and the usual reading of the age curve is that hours flow from friends to family as life fills up. That reading has never actually been tested at the person level, because it needs a dataset that asks the same people about friends *and* relatives *and* neighbors over decades. The GSS has asked exactly that since 1974.

The test comes back the other way. In every age band and every decade, people who spend more evenings with relatives also spend more evenings with friends. The correlation is positive everywhere and it has gotten stronger, from 0.11 in the 1970s to 0.19 in the 2020s. Hold age, marital status, education, kids, and decade fixed in a regression and one extra evening with relatives predicts 0.07 *more* evenings with friends, not fewer (t = 17.6). One extra evening with neighbors predicts 0.12 more. The ties are complements, not substitutes. Social people are social everywhere; isolated people are isolated everywhere. There is no reallocation to find, because there was never a trade to make.

The second surprise is the shape of the 2020s. Social evenings were flat for 40 years, about 16 to 17 a month, then fell to 12.6. The 2021 trough (10.0) was COVID, but 2022 and 2024 are in-person survey years like 2018, and they still sit about 2 evenings a month below it. The share of Americans with essentially no social evenings of any kind, friends or relatives or neighbors or bar, doubled from 9% to 16% and stayed there. And the age gradient that defined social isolation for 45 years broke: before 2020, age was the single best predictor of being socially empty. In the 2020s it predicts nothing at all. The young closed most of the gap with the old. At 18 to 29, the socially empty share went from 2% to 8% in six years.

## What I built

1. **The 50-year portfolio.** GSS Cumulative File 1972-2024 (n = 75,699), items SOCFREND, SOCREL, SOCOMM, SOCBAR, coded to evenings per month and weighted with WTSSALL. Mean evenings by tie, by decade, and by age band.
2. **The substitution test.** Within-cell correlations (age band x decade) plus an OLS with HC1 standard errors: friend evenings on relative, neighbor, and bar evenings, controlling for age, sex, marital status, degree, kids, and decade (n = 44,290). Run again on the 2020s alone.
3. **The socially-empty measure.** Share of respondents at "several times a year" or less on *all four* items. Tracked by decade, by age band, and by year 2016-2024 to separate the COVID trough from the new normal.
4. **The composition check.** A gradient-boosting classifier for "socially empty" (HistGradientBoosting + permutation importance), trained pre-2020 and applied to 2020s respondents, to test whether the doubling is a different kind of person or the same people behaving differently.
5. **The diary cross-check.** ATUS 2019 vs 2024 microdata (activity + who + respondent + CPS files, n = 9,435 and 7,669), weighted with TUFINLWGT: minutes per day with friends, relatives, neighbors, spouse, and own children present, plus solo leisure. Cross-checked against BLS's own summary variables (TRTFRIEND, TRTFAMILY, TRTSPOUSE, TRTALONE).

## The findings

### 1. The 2020s broke a 40-year flat line, and it was not just COVID

Total social evenings per month: 17.3 in the 1970s, 16.9 in the 2010s, 12.6 in the 2020s. Year by year: 16.8 in 2016, 16.2 in 2018, 10.0 in the 2021 COVID trough, then 14.2 in 2022 and 14.0 in 2024. The 2021 survey was self-administered online while the others were in-person, so the honest comparison is 2018 against 2022 and 2024, both in-person years. That gap is still about 2 evenings a month, and it survives controls for age, marital status, education, and kids (2022: -2.14, t = -4.9; 2024: -1.97, t = -4.4, vs 2016). Half the COVID collapse came back. Half of it stayed gone.

![The social portfolio by decade](charts/chart1_portfolio.png)

### 2. Nothing replaced your friends, because nothing could

The friend share of the total social portfolio barely moved in 50 years. At 30 to 39, friends were 24% of social evenings in the 1970s and 25% in the 2020s. At 18 to 24, 29% then and 31% now. If family had absorbed the friend hours, that share would have fallen. It did not. The mix held; the level fell. Every tie lost at once: friends 4.10 to 3.06 evenings a month, relatives 7.62 to 5.70, neighbors 3.71 to 2.73, bar 1.42 to 1.09, 2010s to 2020s.

The time diaries say the same thing in minutes. Between 2019 and 2024, time with friends fell 27% (35.5 to 25.8 minutes a day; BLS's own TRTFRIEND measure agrees, down 25%). Time with neighbors fell 42% (9.5 to 5.5). Time with other relatives fell 10%. Time with a spouse was flat (-1%), time with own children was flat (-3%), and total leisure time fell only 4%. The freed minutes went to solo leisure (+6%) and to time alone overall (+18 minutes a day). The spouse did not absorb the friend hours. The kids did not absorb them. Being alone did.

![ATUS minutes 2019 vs 2024](charts/chart4_atus.png)

### 3. The ties move together, and more so every decade

The correlation between friend evenings and relative evenings, computed within each age band and decade, is positive in all 42 cells and has risen from 0.11 in the 1970s to 0.19 in the 2020s. Friends x neighbors rose from 0.20 to 0.27; relatives x neighbors from 0.15 to 0.21. The regression agrees: with controls, relative evenings, neighbor evenings, and bar evenings all predict *more* friend evenings, and the coefficients are larger in the 2020s alone than in the full sample. Social life is increasingly all or nothing. The practical read is that a friend evening and a family evening are not two ways to spend the same slot. They are two signs of the same thing: a week with social slots in it at all.

![Substitution test correlations](charts/chart3_substitution.png)

### 4. The socially empty doubled, and the young got hit hardest

The share of Americans with essentially no social evenings of any kind went from 7.7% in the 1970s to 9.5% in the 2010s, then 17.6% in the 2020s. By year: 8.8% in 2018, 14.3% in 2022, 16.0% in 2024. Adjusted for demographics, the 2024 rate is 7.2 points above 2016 (t = 7.0). The rise hit every age band, but the young moved most: at 18 to 29 the share went from 2.3% in the 2010s to 9.6% in the 2020s, a fourfold rise, while at 70+ it went from 14.5% to 21.0%. Young adults also lost the most friend evenings (7.67 to 5.39 a month, -30%) and the most neighbor evenings (5.80 to 3.19, -45%). In the diaries, the share of 18 to 24 year olds with zero friend minutes on the diary day rose from 67% to 78%, and their friend minutes fell 31%.

![Socially empty](charts/chart2_empty.png)

### 5. Age stopped predicting who is socially empty

Before 2020, a gradient-boosting model could predict social emptiness modestly well (AUC 0.65), and age was by far the most important feature (permutation importance 0.10, next best was marital status at 0.02). In the 2020s the same model is barely better than chance (AUC 0.54) and age importance falls to zero. Emptiness used to be an old-person story. It is now spread evenly enough that demographics cannot find it. The composition check confirms it is behavior, not a different population: apply the pre-2020 model to 2020s respondents and it predicts 6.8% empty, against 14.8% observed. Same kinds of people, different social lives.

## The operator takeaway

Friendship is a complement good, not a substitute good, and that changes what fixes it. Anything that adds family time will not restore friend time, because the two were never trading off. The scarce resource is a social slot in the week, and the bottleneck is coordination: the cheapest tie in the portfolio, the neighbor, collapsed fastest (-42% of minutes, -45% of evenings for the young), which is what you would expect if the binding constraint is friction, not desire. The product implication is unglamorous and large: the winner is whatever lowers the cost of a standing, low-stakes, in-person slot, a third place with a default time and no planning thread. And the growth market is the young. Their emptiness rate quadrupled in one decade, and they are the cohort whose habits are still forming.

## Methods and caveats

- **Evenings per month** maps the GSS 7-point frequency scale to midpoints (almost daily = 25, several times a week = 12, several times a month = 4, once a month = 1, several times a year = 0.33, once a year = 0.08, never = 0). The conclusions do not depend on the mapping: the raw response distribution moved the same way (2018 to 2024, "never" with friends 10.1% to 12.5%, "several times a week" 15.7% to 14.0%).
- **2021 mode change.** The 2021 GSS was self-administered (web/mail) while other years were in-person interviews. 2021 is reported as the COVID trough and every headline comparison uses 2018 vs 2022/2024, which share the in-person mode.
- **Evenings only.** The GSS items ask about evenings. They miss daytime socializing, texts, and calls. The ATUS diaries cover the full day and agree, which is the point of including them.
- **ATUS is two cross-sections**, 2019 and 2024, not a panel. Weights adjust for demographics, and the GSS composition check (finding 5) finds the change is behavioral rather than compositional.
- **The ML model uses complete cases only** (n = 15,534) because happiness, health, and income have substantial missingness. AUCs are modest (0.65 pre-2020, 0.54 in the 2020s); the drop in AUC is itself a finding, not a modeling failure.
- **"Socially empty"** is my label for scoring "several times a year" or less on all four items. It means almost no in-person evening socializing, not zero human contact of any kind.
- **Relation to earlier builds.** Build #72 (The Friend Recession) found the age-30 friend cliff in ATUS and showed the partner, not the kids or the job, explains it. Build #73 (The Friendless Day) found the share of days with zero friend minutes. This build asks the question both left open, what filled the gap, and answers it with a second dataset: nothing did.

## Reproduce it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/analysis.py   # GSS headline tables -> output/
.venv/bin/python src/atus.py       # ATUS person-minutes -> data/atus_person_*.pkl
.venv/bin/python src/model.py      # gradient boosting + permutation importance
.venv/bin/python src/charts.py     # figures -> charts/
```

Data: GSS Cumulative File 1972-2024 from NORC (`https://gss.norc.org`, file `gss7224_r3a.dta`; the 22-variable subset used here is `data/raw/gss_subset.pkl`, rebuildable with `src/prepare_gss.py`). ATUS 2019 and 2024 microdata from BLS (`https://www.bls.gov/tus/data/datafiles-2019.htm`, `.../datafiles-2024.htm`: activity, who, respondent, and CPS files). Raw ATUS .dat files are in `data/raw/atus/`; the CPS files are stored as respondent-only slim extracts (`atuscps_YYYY_slim.csv`: TUCASEID, TULINENO, PRTAGE, PESEX, PEMARITL) because the full files are 65 MB each of mostly unused household-member rows. The GSS .dta is not committed (600 MB) and can be re-downloaded from NORC.

## Sources

- NORC General Social Survey, Cumulative File 1972-2024 (release R3a). Items SOCFREND, SOCREL, SOCOMM, SOCBAR; weight WTSSALL.
- U.S. Bureau of Labor Statistics, American Time Use Survey 2019 and 2024 microdata: ATUS activity, who, respondent, and CPS files. Weights TUFINLWGT; summary variables TRTFRIEND, TRTFAMILY, TRTSPOUSE, TRTALONE used as cross-checks.
- Background: Putnam (2000) on the long decline in social evenings; Gerstel and Sarkisian on greedy institutions; McPherson, Smith-Lovin, and Brashears (2006) on confidant networks.
