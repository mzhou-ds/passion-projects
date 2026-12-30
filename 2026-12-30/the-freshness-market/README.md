# Fresh Legs Are a Six-Goal Swing. Nobody Can Buy Them.

**At any moment in an NHL game, one team has fresher skaters than the other. Measure that gap in seconds of shift age and it prices like a star player. When your skaters are 30-plus seconds fresher on average, you outscore opponents by 3.15 goals per 60. When you are 30-plus seconds staler, you get outscored by 3.11 per 60. That is a 6.3 goal swing hiding in the bench. And here is the twist. The teams that run the freshest benches in the league do not win more. Edmonton ran the single stalest bench in hockey in 2023-24 and outscored teams anyway. Freshness is gold inside a game and a mirage across a roster, because the only way to buy it on average is to play your best players less.**

*Musing with Mike · 2026-12-30 · Topic: sports-analytics · Build #112*

## Why this would surprise someone who knows the field

Every coach talks about fresh legs and bad line changes. The folk model says changing on the fly is dangerous, that the shift after a change is when you get caught, and that short shifts are simply good.

The data says the opposite on the first point and something stranger on the last. The 10 seconds after a full line change are the safest 10 seconds in hockey. Goals against fall to 0.87 per 60, about a third of the 5v5 baseline of 2.50. Teams only change when it is safe, and the market for safe moments is efficient.

The freshness gap itself is the real asset, and nobody prices it in seconds. It is also not the same thing as a team trait. A team's average freshness edge persists year to year at r = 0.76, so it is a system, not luck. But its correlation with actually outscoring anyone is -0.03. Ottawa had the freshest bench in 2024-25 at +1.98 seconds and got outscored. Edmonton sat at -2.19 seconds in 2023-24, dead last, and posted a +0.62 net per 60. The within-game asset and the across-team trait are different goods with different prices, and conflating them is how a front office would waste money.

## What I built

I pulled shift charts and play-by-play for the 2023-24 and 2024-25 regular seasons from the NHL's public API. That is 2,567 games with usable shift data, 468,541 on-the-fly 5v5 change events, 140,897 full changes of three or more skaters, and 10,290 regulation 5v5 goals. The API returns empty shift charts for 57 games in April 2025, so coverage is 97.8% of the two seasons.

Three definitions do the work. A change event is a cluster of skater shift starts for one team, chained within three seconds, and it counts as on-the-fly when no faceoff sits within three seconds before it. Shift age is how long the skaters currently on the ice have been out there, averaged. The freshness differential is the opponent's mean shift age minus yours, so positive means your legs are fresher. Everything is regulation 5v5, sampled every five seconds of game clock, which gives about 2.95 million team observations in the panel.

| # | Question | Method | Script |
|---|----------|--------|--------|
| 1 | What happens right after a change? | Goal hazard by seconds since a full change vs 5v5 baseline | `src/03_analysis.py` |
| 2 | What is a freshness gap worth? | Net goals per 60 by shift-age differential, raw and by puck zone | `src/02_extract.py`, `src/03_analysis.py` |
| 3 | Is it just territorial siege? | OLS and logistic models with zone, score, period, and recent-attempt controls | `src/03_analysis.py` |
| 4 | Why does period 2 score more? | Goal rates and freshness distributions by period, reweighting decomposition | `src/03_analysis.py` |
| 5 | Do fresh teams win? | Team-season freshness vs net goals, year-to-year persistence | `src/03_analysis.py` |
| 6 | What is it worth in goals? | Controlled slope priced over a season, benchmarked to home ice | `src/03_analysis.py` |

## Finding 1: the line change is not dangerous. It is a safe harbor.

![Hazard after a change](charts/01_hazard_after_change.png)

In the first 10 seconds after a full on-the-fly change, goals against run at 0.87 per 60 against a 2.50 baseline. Goals for hold near baseline at 2.46. Over the first 20 seconds the changing team nets +0.96 goals per 60, and the edge decays to zero by about 45 seconds.

This is selection, and that is the point. Coaches and players already refuse the dangerous change. The puck gets dumped, the change happens on the backcheck or with possession deep, and the opponent rarely gets a look before the new unit is set. Anyone selling "fix your line changes" as a generic lever is selling something the league has already bought. The residual danger lives in specific pockets, and period 2 is the biggest one.

## Finding 2: freshness is a smooth 6.3 goal swing, and it is not just siege

![Freshness curve](charts/02_freshness_curve.png)

The curve is monotone across the whole range, which is rare for a hockey stat. At a differential under -30 seconds, net goals run -3.11 per 60. At over +30, +3.15. The middle is flat and the tails are steep, so the value concentrates in mismatches. One in three 5v5 goals, 31.6%, is scored by a team more than 10 seconds fresher than its opponent. The median 5v5 goal is scored by a team 3.1 seconds fresher, and 58.4% of 5v5 goals go to the fresher team.

The obvious objection is that tired lines are tired because they are trapped. A team pinned in its zone cannot change, so shift age partly measures siege rather than legs. That is real, and it is why the right panel matters. Holding puck zone fixed, the curve survives everywhere. In your own zone, going from 20-plus seconds staler to 20-plus fresher moves you from -3.09 to +0.98 net per 60. In the offensive zone the same move goes from -0.97 to +3.13. A full model with puck zone, score, period, home ice, and shot attempts in the prior 30 seconds prices 10 seconds of freshness at 0.61 net goals per 60, only 14% below the raw slope of 0.72. In logistic terms, 10 seconds of freshness raises your odds of scoring in the next 20 seconds by 13% and cuts your odds of conceding by 11%. Siege explains a slice. Legs explain the rest.

## Finding 3: period 2 is a different sport, and the long change is why

![Period 2](charts/03_period2.png)

Period 2 produces 5.47 total 5v5 goals per 60 against 4.78 in period 1 and 4.79 in period 3. That is 14% more scoring, every night, built into the rink geometry. Benches sit far from the defensive zone in the second period, so full changes drop from 10.6 per team per period in the first to 7.1 in the second. Mean shift age rises from 25.7 seconds to 29.2, and the typical freshness mismatch widens from 9.6 seconds to 12.9.

Here is the part I did not expect. Reweighting period 2 to period 1's freshness distribution explains only 6% of the excess goals. The rest is hazard at the same freshness. A full change in period 2 concedes 1.83 goals per 60 in the next 20 seconds, against 1.30 in period 1 and 1.20 in period 3, and it also scores more, 3.27 against about 2.0. The long change does not just make shifts older. It makes the act of changing itself riskier and more rewarding, because skaters cross more ice to reach the bench and the game opens up while they do. If a coaching staff wants one period to drill bench discipline, the return is concentrated in the second.

## Finding 4: teams that buy freshness get nothing for it

![Team freshness](charts/04_team_freshness.png)

Across 64 team-seasons, mean freshness differential correlates with 5v5 net goals at -0.03. Zero. The freshest benches belong to Ottawa, Utah, Calgary, and Vancouver. The stalest belong to Columbus, Minnesota, Montreal, and Edmonton. Edmonton is the cleanest case. In 2023-24 the Oilers were last in the league at -2.19 seconds, with the second-oldest mean shift age that season at 29.3 seconds, and they still outscored teams by 0.62 per 60 at 5v5. In 2024-25 they were 27th at -1.19 seconds. That is what a roster built around Connor McDavid and Leon Draisaitl looks like in shift data. Their minutes are long because they are worth it.

The mechanism is arithmetic. Freshness on average is bought by shortening your best players' shifts and spreading minutes to your fourth line. The freshness you gain is worth real goals. The talent you sit is worth more. Inside a single game the story flips. When a team wins the freshness battle on a given night relative to its own norm, it outscores, with a within-team correlation of 0.11 across 5,134 team-games. Timing is the asset. Average shift length is not.

## What it is worth, and what I would do with it

Priced at the controlled slope, one standard deviation of team freshness, 1.11 seconds, would be worth about 4.5 goals over a season if it were free. Home ice at 5v5 is worth about 14.9 goals a season by the same arithmetic, so a free standard deviation of freshness is roughly a third of home ice. It is not free at the roster level, which is exactly why the cross-team correlation is zero. The market has already priced it against star minutes.

The unpriced part is timing, because timing does not require sitting anyone. Three levers follow from the numbers. Change into a tired opponent rather than on a fixed rotation, since the payoff lives in the differential, not your own clock. Treat period 2 changes as a distinct skill, because that is where post-change goals against jump 40%. And measure your bench on the share of time spent 10-plus seconds staler than the opponent, not on average shift length. Edmonton spent 26% of 5v5 time in that stale tail in 2023-24. Some of that is McDavid being McDavid. The part that is trapped third pairs and failed clears is the part worth coaching.

## Caveats

Shift charts are recorded to the second, so very short mismatches are measured with noise. Puck zone comes from the last located play-by-play event, and the zone chart only uses seconds where that event is at most 10 seconds old. Freshness is still partly endogenous even with controls, because good possession both traps opponents and creates chances, so treat the controlled slope as an upper bound on pure legs. The panel samples every five seconds and covers regulation 5v5 only. Overtime and special teams change for different reasons and deserve their own pricing. Fifty-seven games from April 2025 have no shift data in the API and are excluded.

## Reproduce

```bash
python3 src/01_fetch.py     # NHL API shift charts + play-by-play, cached in data/raw/
python3 src/02_extract.py   # change events, panel sample, goal context
python3 src/03_analysis.py  # charts, team table, summary.json
```

Data: NHL public API (`api.nhle.com` shift charts, `api-web.nhle.com` play-by-play), 2023-24 and 2024-25 regular seasons. Processed outputs in `data/`: `changes.csv.gz`, `panel_sample.csv.gz`, `goals.csv`, `team_table.csv`, `summary.json`.
