# Half the Dots Are Rigged

**When two left-shot centers line up for a faceoff, the dot decides most of it before the puck drops. The center on his strong side wins 56.8% of those draws. The center on his weak side wins 43.2%. That 13.6 point swing is bigger than the skill gap between Sidney Crosby and an average center. And the league's rosters are built like nobody has priced it. Left-shot centers take defensive zone draws on their weak side half the time. A few teams basically do not employ a right-shot center at all. Dallas, which deploys for the dot better than anyone, takes 89% of its draws on the strong side. Washington takes 53%. That spread is a coaching and roster construction choice, and it is worth about a goal a season.**

*Musing with Mike · 2026-12-21 · Topic: sports-analytics · Build #103*

## Why this would surprise someone who knows the field

Every coach knows about strong-side draws. Broadcasters mention it on big defensive zone faceoffs. So the existence of an effect is not news.

The size is news. Faceoff skill is usually talked about as a player trait. A guy is a 55% faceoff man or a 47% faceoff man, full stop, and teams pay for the 55. But most of that number is geometry wearing a name tag. Connor McDavid wins 55.2% of his draws on his strong side and 43.1% on his weak side. He is an above average faceoff center and a bad one, depending on which dot the linesman walks to. Leon Draisaitl goes 59.8% and 46.8%. Tomas Hertl goes 63.0% and 43.5%. The only lefty in the league who does not care is Crosby, who wins 59.5% on his weak side and 58.1% on his strong side. He is the exception that shows what the rule costs everyone else.

The second surprise is that teams do not act like they know this. In the offensive zone they do. Lefties take 74% of offensive draws on their strong side, because the coach picks the line after he sees the dot and wants the set play. In the defensive zone, where a lost draw is a shot against in five seconds, lefties are at 51%. A coin flip. Right-shot centers, who are scarcer, get used like specialists. They take 78% of their defensive draws on their strong side and 86% of their penalty kill draws there. The league has figured out the trick for righties and not for the lefties who take most of the draws.

## What I built

I pulled play-by-play for every regular season game in 2023-24 and 2024-25 from the NHL's public API. That is 2,624 games and 148,484 faceoffs. For every draw I recorded who took it, who won it, where the dot was, the zone, the score, the strength state, and what stoppage caused it. Handedness comes from team rosters, plus player pages for the 144 takers who were missing from rosters because of trades and call-ups. Coverage ended up at 100%.

The geometry needs one definition. At any dot, both centers face their own attacking direction. The defending center faces up-ice. The attacking center faces the net. So each dot sits on a center's left or his right as he faces up-ice. A left-shot center's strong side is the dot on his left. A right-shot center's strong side is the dot on his right. When two centers shoot the same way, exactly one of them is on his strong side. When they shoot opposite ways, both are strong or both are weak. Center ice draws have no side at all, which makes them a clean placebo.

Three methods do the work. Raw win rates by matchup cell. A logistic regression with a skill rating for every center with 150 or more draws, so the geometry effect is measured holding the actual humans constant. And a simple expected goals model on 225,363 unblocked attempts, used to price the 30 seconds after a draw.

| # | Question | Method | Script |
|---|----------|--------|--------|
| 1 | How big is the strong-side effect? | Win rate by handedness matchup cell, center-ice placebo | `src/03_analysis.py` |
| 2 | Is it geometry or who takes the draw? | Logistic regression, player skill fixed effects, 105,495 draws | `src/03_analysis.py` |
| 3 | Does it hold within the same player? | Strong vs weak splits per center | `src/03_analysis.py` |
| 4 | Do coaches deploy for it? | Strong-side share by zone, stoppage type, game state | `src/03_analysis.py` |
| 5 | What is a weak-side draw worth? | Net xG in the 30s after won vs lost defensive draws | `src/02_extract.py`, `src/03_analysis.py` |
| 6 | Which rosters are exposed? | Right-shot draw share and weak-side share by team-season | `src/03_analysis.py` |

## Findings

**1. Same-handedness draws are close to rigged.** Left against left, the strong-side center wins 56.8% and the weak-side center wins 43.2%, across 53,107 draws each way. Right against right, it is 55.0% against 45.0%. When handedness differs, the effect mostly cancels, because both centers are strong or both are weak. Left against right with both strong, the lefty wins 51.0%. Both weak, the lefty wins 48.4%. At center ice, where there is no side, left against right is 50.5%. So this is not lefties being better. It is the dot.

![Matchup cells](charts/01_matchup_cells.png)

**2. It survives holding the players constant.** The obvious objection is selection. Coaches send their best center when the dot favors him, so raw splits might just be deployment. The fixed-effects model kills that story. With a skill rating for each of 240 centers, plus zone, strength, score, and period, the left against left swing is 0.56 in log-odds, about 13.9 percentage points at an even matchup. Right against right is 0.42, about 10.4 points. For scale, Crosby's skill rating in the same model is 0.43 above average. The dot is worth more than being Crosby. The best pure faceoff skill in the model belongs to Michael McLeod at 0.71, then Jeff Carter and Claude Giroux. The interquartile range of skill runs from about minus 0.16 to plus 0.16. Geometry moves a center further than the gap between a good and a bad faceoff man.

Two side results from the same model. The raw home edge on draws is 50.8%, and it basically vanishes once you control for who takes the draw and where. Home ice on faceoffs is mostly deployment, not the building. And defending centers win a bit more than attacking centers at the same dot, which fits the rule that the visiting center has to put his stick down first.

**3. Within the same player, the split is enormous, and Crosby is the only immune lefty.** Among lefties with 1,200 or more sided draws, the median strong-minus-weak gap is 10.5 points. Hertl is at 19.5. Nico Hischier is at 16.7. Draisaitl 13.0, McDavid 12.1. Crosby is at minus 1.4. He wins his weak-side draws at 59.5%, a rate nobody else touches. Auston Matthews is the closest thing to a second exception at 52.8% weak and 57.2% strong. Everyone else is two different players. If you are scouting a center's faceoff number off a stats page, you are mostly reading his deployment mix.

![Within-player splits](charts/02_within_player.png)

**4. Coaches deploy for the dot on offense and forget on defense.** Strong-side share by zone tells the story. Offensive zone: lefties 74%, righties 77%. Neutral zone: 56% and 64%. Defensive zone: lefties 51%, righties 78%. On the penalty kill it is starker. Righties take 86% of their defensive draws on their strong side. Lefties take 49%. Late in a close game, last five minutes of the third, one-goal game, defensive zone: righties 81% strong, lefties 51%.

Part of this is structural. The defensive coach does not always get to choose. After an icing he cannot change. The dot side is also not a coin flip, which is finding 5. But the offensive numbers prove coaches can and do match handedness to the dot when they want the draw. They want it more when a set play might score than when a loss might get scored on. That is backwards if anything. A lost defensive draw against a set formation is the most dangerous faceoff outcome in the sport.

![Deployment by zone](charts/03_deployment.png)

**5. The dots themselves are not 50/50.** Only 40.8% of defensive zone dots sit on the lefty-strong side. After an icing it is 26.8%. After a penalty, 25.2%. After a goalie freeze it is 48.8%, and after a puck frozen by the goalie it is actually 53.6%. The absolute geography of the rink is balanced. The skew is relative to the defending team, so it comes from how play flows and how the rulebook picks the dot. Most of the league shoots left. Offensive play builds on the attacking team's left, stoppages follow the puck, and icing and penalty faceoffs get placed by where the play died. The result is that the most common defensive draw in hockey is a lefty center on his weak side, which is exactly the worst cell in the matrix. The system is tilted against the majority handedness, and rosters have not adjusted.

![Dot geography](charts/05_dot_geography.png)

**6. It is worth about a goal a season, and the right-shot fourth-line center is mispriced.** Winning a defensive draw instead of losing it swings the next 30 seconds by about 0.021 expected goals at 5-on-5. A weak-side left against left draw gives back about 14 points of win probability against the strong-side version, so each one costs roughly 0.003 expected goals. That sounds tiny until you count them. The average team takes about 640 weak-side defensive draws a season. Priced at half the full geometry penalty, since not every weak draw is same-handedness, that is about 0.95 expected goals a season. Calgary in 2024-25, Vancouver, and Toronto sit near 1.5. Dallas sits near 0.3.

The team spread is the tell. Strong-side share across team-seasons runs from 53% to 89%. Dallas is at the top both years, 89% and 87%, with a balanced center group and obvious discipline about who takes which dot. Ottawa and Boston are next. Washington, Vancouver, and Philadelphia are at the bottom. Vancouver and Philadelphia barely use a right-shot center at all, 3% and 6% of draws. On defensive draws in 2024-25, Calgary's right-shot share was 1% and Toronto's was 3%. Edmonton is at 13%, with McDavid, Draisaitl, and Ryan Nugent-Hopkins all shooting left, and the Oilers' weak-side share of defensive draws jumped from 39% to 50% between the two seasons as their right-shot usage fell. Their defensive zone win rate fell with it, from 53.7% to 49.8%. That is not all geometry, but some of it is.

Correlation between a team's right-shot share of defensive draws and its weak-side share is minus 0.83. This is mostly a roster input, not a coaching mood. A right-shot center who can kill penalties and take defensive draws on his strong side is doing a job that half the league's centers are structurally bad at. The market prices faceoff percentage as a player stat. It should price handedness mix as a roster stat.

![Team deployment](charts/04_team_deployment.png)

## Caveats

The fixed-effects model assumes each center has one skill number and the geometry effect is the same for everyone. Crosby alone proves the second part is false. The model also cannot see linesmen, and linesmen differ in how they drop the puck. It cannot see who got waved out of the circle, which means some of these draws were taken by wingers after the center was tossed. That is in the data as-is, since the taker is whoever the league recorded.

The goal pricing is an upper bound in one direction and a lower bound in another. It only counts 30 seconds, and a lost defensive draw can pin a team for a full shift. It also assumes the counterfactual center wins at the strong-side rate, when in reality swapping takers changes the matchup and the skill. Treat the goal a season as the right order of magnitude, not a precise invoice.

One more honesty check. Coaches may know something the model does not. A lefty center on his weak side might still be the right choice if he is the best defensive forward on the bench for the 40 seconds after the draw. The draw is one second. The shift is forty. But that argument cuts less than it used to, because the data says the one second is worth 14 points of possession in the most dangerous spot on the ice.

## Reproduce

```bash
python3 src/01_fetch.py    # NHL API: play-by-play, rosters, player pages (cached)
python3 src/02_extract.py  # faceoffs + shots, xG model, 30s windows
python3 src/03_analysis.py # matchup cells, fixed effects, deployment, charts
```

Data: NHL public API (api-web.nhle.com), 2023-24 and 2024-25 regular seasons.
Extracted tables in `data/`, headline numbers in `data/summary.json`.
