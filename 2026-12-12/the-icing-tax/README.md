# The Icing Tax

**Everybody treats icing as a free reset. Blow the whistle, catch your breath, take the faceoff. It is not free. Across two NHL seasons, an icing cost the team that iced the puck about 0.008 net expected goals against the next-best stoppage, roughly a twenty-fourth of a minor penalty, every single time. Teams do it about 350 times a season. That adds up to about 2.9 expected goals a year, close to half a win, paid for a play coaches talk about like it costs nothing. And teams ice the puck most in exactly the spot where it hurts most: up one goal in the last five minutes, where the icing rate triples.**

*Musing with Mike · 2026-12-12 · Topic: sports-analytics · Build #94*

## Why this would surprise someone who knows the field

Hockey people know icing is not great. The no-change rule exists to punish it, and everyone has watched a tired unit get hemmed in after one. But nobody quotes a price. Ask a coach what an icing costs and you get a shrug, because the play feels like relief. You were trapped, now you are not.

The data gives a clean way to price it. A defensive-zone faceoff after an icing and a defensive-zone faceoff after a goalie freeze happen at the same dot, in the same zone, at the same strength. The only difference is the rule: after a freeze you can change, after an icing you cannot, and the same tired five stay out. So I compared the 60 seconds after each one, across 2,624 games. The gap between those two windows is the tax. It is bigger than I expected, it is almost all charged in the first 30 seconds, and it does not show up where you would think. The icing team does not get shelled. It gives up fewer shot attempts than the freeze team does. It just gives up better ones, and its own counterattack gets worse. The tax is a quality swap, not a shooting gallery.

## What I built

I pulled play-by-play for every regular-season game in 2023-24 and 2024-25 from the NHL's public API. That is 2,624 games, 833,749 events, and 22,383 icings, about 8.5 a game. For every faceoff I recorded what caused the stoppage, the score, the clock, and what happened in the next 30 and 60 seconds.

Shot quality comes from an expected-goals model I fit on 224,392 unblocked attempts, with distance, angle, shot type, rebound and rush flags, and strength state. I cross-fit it by season, training on one year and predicting the other, so no shot is scored by a model that saw it. Calibration is decent: shots the model prices at 0.07 go in about 7.4% of the time.

The headline comparison is 5v5 defensive-zone faceoffs only, both goalies in: 20,680 after an icing, 37,415 after a goalie freeze, 17,734 after other stoppages where a change is allowed, like the puck going into the netting. The regression version controls for score difference, period, clock, home ice, and fixed effects for both the defending and attacking team, with confidence intervals from a bootstrap that resamples whole games.

| # | Question | Method | Script |
|---|----------|--------|--------|
| 1 | What does an icing cost? | 60s window xG by stoppage context, OLS with team fixed effects, game-clustered bootstrap | `src/03_analysis.py` |
| 2 | How does the tax get charged? | Faceoff win rate, time to zone exit, repeat icings, attempt-rate hazard by second | `src/03_analysis.py` |
| 3 | When do teams ice? | Icing rate per 60 minutes of score-state exposure | `src/02_extract.py`, `src/03_analysis.py` |
| 4 | How big is it next to plays coaches fear? | Minor penalty and DZ giveaway priced the same way | `src/03_analysis.py` |
| 5 | Is icing a team style? | Score-adjusted icing rate by team-season | `src/03_analysis.py` |

## Findings

**1. The tax is about 0.008 net expected goals per icing.** In the 60 seconds after the faceoff, the icing team runs a net xG against of 0.020. The freeze team runs 0.012. The other-stoppage team runs 0.011, basically the same as the freeze, which is reassuring: it says the gap is about the no-change rule, not about which stoppage you pick as the baseline. Adjusted for score, clock, period, home ice, and both teams, the tax is 0.0084 net xG, with a 95% interval of 0.0064 to 0.0104. About two thirds of it is extra chances against (plus 0.0057 xG against) and one third is lost offence (minus 0.0026 xG for). The tired unit cannot get up the ice even when it does clear.

![Net xG against by stoppage context](charts/01_context_bars.png)

**2. Almost the whole tax is charged in the first 30 seconds.** The 30-second tax is 0.0082, nearly the same as the 60-second number. After that the icing team is just a normal team again. The attempt rate against runs about 20% hot for the first half minute and then converges. This makes sense if you think about what the rule actually does. It does not curse you for a minute. It strands one specific tired unit for one specific shift, and once that shift ends, so does the tax.

![Attempt rate against by seconds since faceoff](charts/02_hazard.png)

**3. The mechanism is quality, not volume.** This is the part I did not expect. Over the full 60 seconds, the icing team actually gives up *fewer* shot attempts than the freeze team, about 0.07 fewer after adjustment, and takes about 0.12 *more* attempts of its own. If you only counted attempts, icing would look fine, even good. But the attempts against are worth more: about 0.073 xG per attempt after an icing against 0.059 after a freeze. The tired unit collapses toward its own net, keeps the shot count down, and gives up the slot. Its own attempts are the mirror image, more of them and worse, because tired legs do not produce rush chances. They produce clears that turn into point shots.

The supporting numbers line up. The icing team wins the faceoff only 46.8% of the time, against 52.6% after a freeze, a gap of about 6 percentage points after adjustment. The puck takes a median of 26 seconds to leave the zone instead of 23. And 15.0% of icing windows contain another icing within the minute, against 14.0% after a freeze. The spiral is real, just small. It is also worth noting the tax is about the same whether the icing team wins or loses the faceoff (0.0069 vs 0.0072 raw). The faceoff is not the main channel. The legs are.

**4. Teams ice most when the tax hurts most.** Icing rate depends heavily on the score. Trailing teams ice 3.6 times per 60 minutes. Tied teams ice 4.1. Leading teams ice 5.1. And a team up one goal in the last five minutes ices at a rate of 12.2 per 60, triple the tied rate. Some of that is desperation, some of it is clock management, and some of it is the other team pressing with six skaters. But in the clean 5v5 slice of that exact spot, up one in the last five, the icing window still runs a worse net xG than the freeze window, 0.032 against 0.021, though the sample is small (206 and 303 windows) so I would not hang a strong claim on it. The second period is also where the tax runs highest, 0.0104 raw against 0.0072 in the first and third. That is the long change. The bench is far away, the tired unit is more tired, and the rule bites harder. Coaches already fear the long change. Now it has a number on it.

![Icing rate by score state](charts/03_icing_rate_by_state.png)

**5. Priced against plays coaches actually fear, icing is small but not nothing.** A minor penalty costs about 0.197 net xG over the two minutes, so one icing is about a twenty-fourth of a minor. A defensive-zone giveaway costs about 0.058 xG against over the next minute, so an icing is roughly a seventh of a DZ giveaway. An ordinary defensive-zone faceoff, the freeze kind, already costs 0.012 net xG on its own. The icing nearly doubles it. Per team, the average club ices about 350 times a season, so the tax adds up to about 2.9 expected goals a year. At the usual rule of thumb of six goals to a win, that is close to half a win, spent on a play that feels like relief. Half a win is a playoff spot some years.

![Benchmarks](charts/05_benchmarks.png)

**6. Icing is a style, and styles differ a lot.** Adjusting for how much time each team spends leading, tied, and trailing, the spread across team-seasons runs from Winnipeg in 2024-25 at 0.74 times the expected icing rate to Pittsburgh in 2023-24 at 1.29 times. Pittsburgh iced 452 times that year. Winnipeg iced 266. At 0.0084 a pop, that gap is about 1.6 expected goals over a season, a quarter of a win, between the most and least icing-happy teams. Edmonton, since I know someone is asking, ices about 16% less than expected given their score states in both seasons, 296 and 295 icings, a tax bill of about 2.5 expected goals. The McDavid effect is partly this: a team that carries the puck out does not have to ice it. Icing rate correlates minus 0.31 with points percentage across the 64 team-seasons, but I would not read that as causal. Bad teams ice more partly because they are pinned in their own end more. The score adjustment only fixes part of that.

![Team icing style](charts/04_team_icing_style.png)

## The honest caveat: the tax shows in chances, not yet in goals

Here is the part that should keep me humble. Over the same 60-second windows, actual goals do not show the tax. Adjusted goals against after an icing are, if anything, a hair *lower* than after a freeze (minus 0.0015, interval minus 0.0046 to plus 0.0016), and goals for are a bit higher. The xG model says the chances against get better after an icing. The scoreboard, over one minute, does not agree yet.

A few things could explain that. The goalie is set after any stoppage, icing or freeze, and set goalies save slot shots at rates a location model may not fully credit. The model also cannot see screens, which cuts the other way. And goals are rare enough that even 20,680 icing windows leave the goals estimate noisy, though the interval does exclude the full xG point estimate, so noise alone is probably not the whole story. My read: the tax is real as a chance cost, the goals version is probably smaller than 0.008, and anyone quoting a number should say which one they mean. I would rather show you both than pick the scarier one.

Selection is the other worry. Teams do not ice at random. They ice when they are trapped, which might mean the comparison flatters the freeze. Two checks push back on that. First, in the 60 seconds *before* the faceoff, icing teams were actually under less shot pressure than freeze teams (net xG against of 0.016 against 0.065), partly because a freeze follows a shot on goal by construction. Second, controlling for that pre-window pressure barely moves the tax, 0.0083 against 0.0084. The estimate is also positive in each season separately (0.0057 in 2023-24, 0.0111 in 2024-25) and slightly larger when I drop the last five minutes entirely (0.0089), so it is not just a late-game artifact.

## What I would do with this

If I ran a bench, I would stop treating the icing as the safe play late. Up one with three minutes left, the choice is usually between a hard clear that might ice it and a soft chip to the neutral zone that gives the puck away at the red line. The chip feels worse. It probably is not. The icing buys you a stoppage and sells you a tired-unit defensive-zone faceoff at a moment when the other team has its best six skaters out. Price both honestly and the chip wins more often than instinct says.

For a front office, the team table is the interesting part. Icing rate, adjusted for score state, is a cheap proxy for how a team exits its zone, and it is stable enough to be a style fingerprint. A team at 1.29 times expected is telling you something about its defence corps and its system that shot share alone does not. Whether you can coach it down without giving the chances back somewhere else is the open question. Winnipeg suggests the low end exists without obviously paying for it elsewhere.

## Reproduce

```
python3 src/01_fetch.py     # NHL play-by-play, 2023-24 + 2024-25 (cached in data/raw, gitignored)
python3 src/02_extract.py   # events, shots, faceoff windows, icings, team-game tables
python3 src/03_analysis.py  # xG model, tax estimates, benchmarks, team table, charts
```

Data: NHL public API (`api-web.nhle.com`), regular season only. Key outputs: `data/summary.json` (every number in this README), `data/team_table.csv`, `charts/`.

## Limitations

- The comparison is observational. Icing is a choice made under pressure, and no control set fully removes that. The pre-window and other-stoppage checks help, they do not settle it.
- The xG model is location, angle, type, rebound, rush, and strength. It cannot see screens, pre-shot movement, or goalie positioning, all of which may differ after an icing.
- Window outcomes count everything in the 60 seconds, including play after later stoppages. That is the right definition for a total cost, but it blends the stranded shift with what follows.
- Zone exit time is inferred from the first located event past the blue line, since play-by-play does not track the puck continuously.
- The goals-based estimate does not confirm the xG-based one. Both are reported above.
