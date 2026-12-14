# Fittest Is a Scoring Rule

**I re-scored all 32 CrossFit Games titles since 2011 under ten alternative scoring systems. The champion almost never changes when you change the points curve. Rank sum flips exactly one title. A flat curve flips two, a steep curve flips three. But judge the same weekends by who actually won the most events and 11 of 32 champions change. Seven champions won one event or none. Justin Medeiros won the 2022 Games without winning a single event. "Fittest on Earth" is not a measurement of who is best at the workouts. It is a measurement of who avoids disaster, priced by a points table where winning beats fifth place by 12 points and finishing 15th beats 30th by 36. The real fragility is not the scoring rule. It is the workout slate: remove one event and 10 of 32 titles change hands, and the median champion only wins about two thirds of resampled slates built from their own weekend.**

*Musing with Mike · 2026-12-14 · Topic: fitness · Build #96*

## Why this would surprise someone who knows the field

CrossFit fans argue about scoring every single year. The points table is too flat, or too steep, or the wrong events were worth half points, or a cut was unfair. The settled take in those arguments is that the format is constantly crowning the wrong person, and a better formula would fix it.

Nobody had actually run the counterfactual across the whole points era. So I did: every men's and women's title from 2011 to 2026, every event rank and point, from the official leaderboard API that powers games.crossfit.com. Then I re-scored each weekend ten other ways, deleted each event one at a time, and bootstrapped the workout slate 4,000 times per title.

The formula turns out to be nearly irrelevant. The slate is everything. That is the opposite of where the annual argument spends its energy, and it changes what an athlete should train: the table pays three times more for raising your floor than for raising your ceiling.

## What I built

Data: the public c3po leaderboard API (`c3po.crossfit.com/api/leaderboards/v2/competitions/games/{year}/leaderboards`), fetched for 2007 to 2026, both divisions. 1,912 athlete-seasons and 22,082 event scores. The analysis uses the points era, 2011 to 2026, which is 32 titles and 420 scoring events. Athletes are included in a re-score only if they have a rank in every event, so in cut years (2019, 2020, the early 2010s) the comparison set is the finalists, which is the set actually competing for the title. For 2020 only the in-person final counted toward the title, so the online stage events are excluded; I verified this by checking that final-stage points sum exactly to the official overall score, which holds for every other year too.

| # | Question | Method | Script |
|---|---|---|---|
| 1 | Does the champion survive other scoring rules? | 10 alternative systems per title | `src/02_analysis.py` |
| 2 | How much does one workout matter? | Leave-one-event-out deletion | `src/02_analysis.py` |
| 3 | How much does the slate matter? | Bootstrap resampling of events, 4,000 draws | `src/02_analysis.py` |
| 4 | Is there a curve steepness where titles flip? | Sweep points = exp(-k(rank-1)), k from 0.005 to 0.30 | `src/02_analysis.py` |
| 5 | Where is the winning margin earned? | Champion vs runner-up points by event-rank bucket | `src/02_analysis.py` |
| 6 | Who are champions, physically? | Age/height/weight medians vs field | `src/02_analysis.py` |

## Findings

**1. The points curve is not deciding anything. Winning is not deciding anything either.** Champion flips out of 32 titles: rank sum 1, flat curve 2, geometric mean rank 3, steep curve 3, drop your worst event 4, most top-5 finishes 6, winner-take-most curve 6, median rank 9, most event wins 11.

![Flip counts](charts/01_flip_counts.png)

Read that table from the top and the conclusion is boring in an interesting way. Almost any sane aggregation of event ranks crowns the same person, because the official table is already close to a rank sum in disguise. The systems that flip titles are the ones that ask a different question: who peaked most often (event wins), or what your typical event looked like (median). The Games do not ask either question. They ask whose worst moments were least bad, summed.

**2. A third of champions were not the weekend's best event winner.** The champion had the most event wins in only 21 of 32 titles. Seven champions won one event or zero: Camille Leblanc-Bazinet (2014, one win), Katrin Davidsdottir (2015, one), Mat Fraser (2016, one, while Brent Fikowski won four), Justin Medeiros (2021, one; 2022, zero), James Sprague (2024, one), Jayson Hopper (2025, one). The median champion's worst event rank is 21st. Every champion has a disaster on the card. The title goes to whoever's disaster was cheapest.

**3. The table prices disaster insurance at 3x the price of glory.** On the standard 40-athlete table (2022): 1st is 100 points, 5th is 88, 15th is 58, 30th is 22. Winning an event instead of finishing fifth gains 12 points. Finishing 15th instead of 30th gains 36. One bad event costs as much as three event wins over a fifth-place rival.

![Points table](charts/03_points_table.png)

The margin decomposition says the same thing from the other side. Across all 32 titles, champions built +3,240 points of margin over the runner-up in events they won and +2,423 in events they finished 2nd to 5th, then gave back 344 points in 6th-to-10th finishes, 825 in 11th-to-20th, and 805 in events where they finished 21st or worse. The average champion's 21st-or-worse event cost them 40 points against the runner-up. That is more than three event wins, gone in one workout.

![Margin decomposition](charts/04_margin_decomposition.png)

For an athlete allocating a training year, this is the whole strategy in one number. Turning a 30th-place weakness into a 15th is worth three times turning a 5th-place strength into a win. The market for coaching sells ceiling. The table pays for floor.

**4. The slate is the fragile part.** Delete a single event from the weekend and the champion changes in 10 of 32 titles. Across all 420 events, 34 deletions flip a title. Some titles are one workout deep: Tia-Clair Toomey's first title in 2017 was decided by 2 points, and removing 8 of the 13 events crowns someone else. Katrin Davidsdottir's 2016 title flips if you remove 7 of 15 events. Jayson Hopper's 2025 title flips on 5 of 10.

The bootstrap version is blunter. Resample each weekend's events with replacement, same slate size, 4,000 times, and ask how often the champion still wins. The median champion wins 67% of resampled slates. Six champions win less than half. Only 10 of 32 win more than 90%.

![Bootstrap](charts/02_bootstrap.png)

**5. Dynasties are real. Everything else is a coin weighted by programming.** The 13 titles won by Fraser and Toomey have a median bootstrap win share of 96%. The other 19 titles sit at 62%. That gap is the cleanest dominance measure I have seen for this sport, because it does not care about margin size or field strength. It asks: was this person better than the field at the kind of thing the weekend tested, robustly enough that re-drawing the test does not matter? For Fraser and Toomey, yes. For almost everyone else, the specific workouts that happened to be programmed are part of why they have a title. That is not an insult. It is what a 10-to-15-event sample of a deliberately varied test produces.

**6. Event weighting is the one scoring lever that actually bites.** The single rank-sum flip is 2026 men's, where Dallin Pepper had the better rank sum (149 to James Sprague's 153) but lost the title, because 6 of the 20 events were worth half points and Pepper's best work landed in the discounted events. Half-point events also appear in 2012, 2014, and 2015. Davidsdottir's 2015 title is the extreme case: no pure rank-based curve at any steepness reproduces it, because the official result depends on which events were weighted, not just where anyone finished. If you run this sport and want to change outcomes, do not touch the points table. Change which workouts count double. Or, more honestly, admit that programming the slate is the scoring decision, and everything after is arithmetic.

**7. Champions are younger and slightly smaller than the field.** Median champion age is 25.5 in both divisions, against 27 (men) and 28 (women) for the full field. Median men's champion is 5'9" against a 5'10" field, at the same listed 195 lb. Women's champions list around 5'4" against a 5'5" field. Height and weight here are self-reported profile data and some listings are stale, so treat the body numbers as directional. The age gap is the sturdier signal: in a sport that markets longevity, the title still belongs to people in their mid-twenties.

## Caveats

Ranks ignore margins within an event. Winning by one second and winning by two minutes are the same 100 points, and every alternative system here inherits that blindness because the API's per-event score formats vary too much to normalize cleanly across 16 years. Athletes also compete strategically under the actual rules, so a re-scored weekend is not the weekend that would have happened under different rules. The bootstrap resamples the same workouts, so it measures sensitivity to slate composition, not the probability of winning a genuinely different Games. Cut years compare finalists only, which is right for the title question and wrong for questions about the full field. And 2026 is included as published; if CrossFit revises anything after drug testing, the 2026 rows move.

## Reproduce

```bash
python3 src/01_fetch.py     # official leaderboard API -> data/athletes.csv, data/event_scores.csv
python3 src/02_analysis.py  # re-scores, LOEO, bootstrap -> data/titles_rescored.csv, data/summary.json
python3 src/03_charts.py    # charts/
```

Data snapshots used for this build are committed under `data/` so the analysis reruns offline.
