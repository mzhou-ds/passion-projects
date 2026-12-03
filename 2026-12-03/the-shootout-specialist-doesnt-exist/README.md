# The Shootout Specialist Doesn't Exist (Mostly)

**Build #83 — sports analytics — Dec 3, 2026**

Every hockey fan can name a shootout specialist. T.J. Oshie at the Sochi Olympics. Frans Nielsen and his one-handed backhand. The guy your coach sends over the boards when the game is on the line because he is "clutch in the skills competition."

This build asks whether that player exists. Not as a story. As a measurement. Eleven seasons of NHL shootout data, 2015-16 through 2025-26, every skater and every goalie. Three separate tests of whether shootout skill repeats, a variance decomposition that splits signal from binomial noise, an empirical-Bayes ranking of every career shooter, and a Monte Carlo that prices what a specialist is actually worth in standings points.

## The short version

The shootout specialist is mostly a myth. Last season's shootout percentage predicts next season's at a correlation of **negative 0.01**. Split a shooter's career in half and the two halves correlate at **negative 0.01**. In a single season, about 2% of the spread between shooters is skill. The rest is luck.

But the story has a twist. The specialist is not fully fake. There is a tiny elite, about five players in a decade, whose edge survives every test. Everyone else's reputation is noise.

## What I found

**1. A shooter's season tells you nothing about his next season.**

Year-to-year correlation of shootout conversion, 492 shooter-season pairs with at least 3 attempts in each season: r = -0.01, p = 0.87. At a stricter 5-attempt cutoff (126 pairs): r = 0.12, p = 0.19, not significant. Split-half reliability across a shooter's own career, first half vs second half (117 shooters with 20+ attempts): r = -0.01, p = 0.91. A coin flip would predict as well.

![Year-to-year scatter](charts/yoy_scatter.png)
![Split-half scatter](charts/split_half.png)

**2. The spread you see is almost all noise.**

League conversion is 31.4% (2,126 goals on 6,773 attempts). The median shooter takes **2 attempts per season**. With samples that small, the observed spread in percentages is nearly identical to the spread pure binomial luck would produce. Decompose the variance: in a single season, only 2% of it is real skill (8+ attempt cutoff; 12% at a 5-attempt cutoff, still small). Over whole careers of 30+ attempts, 18% is skill, and the true-skill standard deviation is just 3.1 percentage points.

![Share of variance that is skill](charts/variance_skill_share.png)

**3. Shrinkage collapses the leaderboard.**

The raw career leaderboard looks dramatic. Trevor Zegras 57.1% (20 of 35). Tomas Plekanec 13.3% (4 of 30). A 44-point gap. After empirical-Bayes shrinkage against a beta prior fitted to the data, that gap collapses to 6 points: 38.4% at the top, 32.0% at the bottom. The 57% shooter and the 13% shooter are nearly the same player.

![Raw vs shrunk career percentages](charts/shrinkage_dumbbell.png)

**4. The elite is real, and it is five guys.**

Nineteen of 174 career shooters (30+ attempts) are significantly above the league average at 95% confidence. But the top of the shrunk ranking is a small, stable club: T.J. Oshie (47.1% raw, 104 attempts, posterior 38.6%), Jonathan Toews (46.4%, posterior 38.6%), Artemi Panarin (54.7% raw on 53 attempts, posterior 38.5%), Frans Nielsen (46.2%, posterior 38.4%), Jason Robertson (54.5% raw on 44 attempts, posterior 37.9%). The famous names check out in the direction you would expect, and the order is informative: Oshie and Nielsen really were that good. Patrick Kane sits 11th (41.2% raw). Sidney Crosby is 35th (37.7% raw, posterior 35.7%). Alex Ovechkin is 161st of 174 (28.9% raw), which is the single funniest line in the dataset: the greatest goal scorer alive is a below-average shootout shooter.

**5. Goalies don't repeat either.**

Year-to-year correlation of shootout save percentage: r = 0.10, p = 0.28 (124 pairs). Only 1.5% of the variance in a goalie's season save percentage is skill. Career-wise, 5 of 82 goalies (50+ shots against) are significantly above average and 2 below, about what chance predicts. Kevin Lankinen's 88.3% career save percentage (53 saves on 60 shots) is the biggest outlier in the data, and even it shrinks hard toward the mean. There is no shootout goalie either.

![Goalie year-to-year scatter](charts/goalie_yoy_scatter.png)

**6. Teams don't repeat either, and the prize is small.**

Team shootout win percentage, year to year: r = 0.16, p = 0.06. Weak and not significant. And the prize is smaller than the debate assumes. Teams play about 5.4 shootout games a season (93 shootout games league-wide). Monte Carlo simulation of the shootout format (3 rounds, then sudden death) says a trio of true 45% shooters beats league-average shooters often enough to be worth **+0.9 standings points per season**. The best real shooter alive, at a shrunk 38.6%, is worth about **+0.5 points**. A 55% shooter would be worth +1.5 points. Nobody is one.

![What a specialist is worth](charts/specialist_value.png)

## The Oilers angle

Connor McDavid is the Oilers' best shootout shooter and it is not close. Career: 19 goals on 42 attempts, 45.2% raw, 36.3% after shrinkage, ranked 22nd of 174 career shooters. Ryan Nugent-Hopkins is next at 35.3% (18 of 51). Leon Draisaitl is dead league average: 31.6% (12 of 38), ranked 93rd. The reputation says Draisaitl is the clutch one. The data says McDavid should be taking the big attempts, and Draisaitl is a coin flip like everyone else.

## So what

Three things a smart operator takes from this.

First, stop picking shooters by last season's percentage. It has zero predictive value. Pick by career numbers with shrinkage, or by practice data, or by who has a move that actually beats goalies. Last year's 4-for-5 is a story, not a signal.

Second, stop paying for shootout skill. It barely exists, and where it does exist it belongs to five players who are all stars you would pay for anyway. Nobody has ever traded for a shootout specialist and gotten their money's worth, because the thing they bought was mostly luck.

Third, the shootout is a lottery that decides about five games a season per team, and the lottery is fair. That is the real finding. The NHL added the shootout to manufacture drama, and the drama is real, but the skill gap inside it is about 3 percentage points wide. The most interesting player in the building during a shootout is the one everyone already knows is great at everything else.

## Methods

**Data:** NHL Stats API, public endpoints `/en/skater/shootout` and `/en/goalie/shootout`, seasons 2015-16 through 2025-26 (11 seasons, fetched Dec 3, 2026). 9,723 deduplicated skater-seasons, 716 goalie-seasons. Career totals in the API are all-time, so career rankings include pre-2015 attempts. Current Oilers roster from the NHL API roster endpoint for 2025-26.

**Data quirk worth knowing:** the API returns a phantom all-zero row alongside the real row for many player-seasons. Deduplication keeps the row with the most season attempts per (player, season), tie-broken by career attempts. Without this fix the league totals double-count and career leaders read as zero. The fetch script documents it.

**Tests:** (1) year-to-year Pearson/Spearman correlation of conversion, min 3 and 5 attempts; (2) split-half reliability, career split by season order, min 20 attempts and 4 seasons; (3) beta-binomial variance decomposition at season and career level; (4) empirical-Bayes shrinkage with a method-of-moments beta prior (alpha 78.8, beta 149.6); (5) same tests for goalie save percentage; (6) team shootout win percentage persistence; (7) Monte Carlo shootout simulation (300,000 replications per conversion level) to price a specialist in standings points.

**Reproduce:** `python3 src/fetch.py` pulls the data, `python3 src/analysis.py` runs every test and writes `output/summary.json`, `python3 src/charts.py` regenerates all six charts.

## Files

- `src/fetch.py` — pulls 11 seasons of skater + goalie shootout data from the NHL Stats API
- `src/analysis.py` — persistence tests, variance decomposition, shrinkage ranking, simulation
- `src/charts.py` — all six charts
- `data/` — raw API responses (skater + goalie, 2015-16 to 2025-26)
- `output/summary.json` — every number in this README
- `output/career_shooters_shrunk.csv` — all 174 career shooters, raw vs shrunk
- `output/career_goalies.csv` — all 82 career goalies (50+ shots against)
- `output/shooter_yoy_pairs.csv`, `output/split_half_shooters.csv`, `output/goalie_yoy_pairs.csv`, `output/team_yoy_pairs.csv` — the test datasets
- `output/oilers_current_roster_shootout.csv` — current Oilers career shootout numbers
- `charts/` — six charts

## Sources

- NHL Stats API (`api.nhle.com/stats/rest`), skater and goalie shootout reports, seasons 2015-16 to 2025-26
- NHL API (`api-web.nhle.com`), Edmonton Oilers 2025-26 roster
