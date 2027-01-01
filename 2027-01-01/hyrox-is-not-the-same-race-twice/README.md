# Toronto Costs You Three Minutes

**Musing with Mike · daily build #114 · 2027-01-01 · topic: fitness**

HYROX sells one thing no other fitness race sells. Standardization. Same
8 km of running, same eight stations, same order, same loads, in every city
on earth. Your time in Toronto is supposed to mean the same thing as your
time in Miami. That is the whole product. It is why people chase PRs across
venues and compare age-group times across a season.

So I measured whether the building holds up its end of the deal. I pulled
the complete open-division results, every station split for every finisher,
from nine North American races in the 2025/26 season: Boston, Toronto,
Atlanta, Chicago, Phoenix, Washington DC, Houston, Miami and Ottawa.
23,960 clean athlete-races. Then I used the 2,124 athletes who raced at
least twice as their own controls. Same person, same season, different
city. Whatever moves is the venue.

The venue moves a lot. And it is not the part everyone blames.

## Why this would surprise someone who knows the field

Every HYROX athlete has a carpet theory. The sled feels glued down in one
city and glides in another, so the floor must be where venues differ.
Coaches literally tell you to train 10 to 15 percent heavy because of it.
Nobody had put a number on venue effects station by station, with the
athlete held fixed. When you do, the carpet turns out to be a rounding
error next to the floor plan. The run course and the Roxzone, the parts
HYROX treats as connective tissue, are where minutes hide.

## The headline: Toronto is a three-minute tax, and it is mostly geometry

Venue effects on finish time, repeat-athlete fixed effects, seconds versus
the average venue at the median finish (91 minutes men, 97 women):

| Venue | Men | Women |
|---|---|---|
| Toronto | **+158** | **+195** |
| Washington DC | +36 | -11 |
| Houston | +32 | -25 |
| Atlanta | +14 | -14 |
| Chicago | -2 | -96 |
| Ottawa | -41 | +61 |
| Phoenix | -56 | -17 |
| Miami | -60 | -51 |
| Boston | -78 | -38 |

Race Toronto instead of Miami and the same athlete finishes about 218
seconds slower as a man, 246 as a woman. Call it three and a half to four
minutes for changing the building. Toronto is slow for both sexes, by a
lot, with tight confidence intervals. Miami and Boston are fast for both.
Men and women often race on different days, so some venues split by sex
(Chicago women got a much faster Sunday than Chicago men got Saturday).
Toronto does not split. It is just slow.

![Venue effects](charts/venue_effect_total.png)

Where does Toronto's tax come from? Not the sled. Toronto's sled push
effect is +2 seconds for men and +13 for women. Basically average. The tax
is runs plus Roxzone: +93 seconds for men, +138 for women, against Miami's
-68 and -74. That one line explains most of the Toronto to Miami gap.
Wall balls add another +36 for Toronto men, which smells like judging or
target setup rather than fitness, since the same athletes throw fine
elsewhere.

![Venue spread by station](charts/venue_spread_by_station.png)

Across all nine venues, slowest minus fastest at the median split:

- Runs + Roxzone: 161s men, 213s women. The floor plan.
- Sled pull: 51s and 59s. Phoenix is the fast pull (-35, -30), Miami and
  Houston the sticky ones. The pull, not the push, is the carpet station.
- Wall balls: 64s men, 33s women. Judging is a venue effect.
- Sled push: 37s and 49s. Real, but a third of the geometry effect.
- SkiErg 19s and 26s, row 15s and 14s, farmers carry 6s and 21s. The
  calibrated machines and the dumb carries barely notice the building.

That last line is the control group. If repeat athletes were simply
fitter at some races, the ergs would move too. They mostly do not. The
parts of the race that are truly standardized behave like it. The parts
that depend on how a convention centre is taped out do not.

One honest caveat. Each race has one date, so venue and calendar cannot be
fully separated. I control for experience (which race number this is for
the athlete, the big first-to-second-race jump), but a pure seasonal
fitness trend would load onto venue. The station pattern is the defense:
fitness does not selectively spare the SkiErg and punish the Roxzone.

## What actually separates finishers is not what the content sells

Shapley variance shares, within race and sex. Share of finish-time
variance each component accounts for:

- Runs: 45% men, 47% women. It is a running race. It was always a running
  race.
- Wall balls: 13% and 11%, on only about 8% of the clock. The highest
  leverage station in the building.
- Roxzone: 11% and 10%. Transitions separate people almost as much as
  wall balls do, and nobody posts Roxzone content.
- Burpee broad jump 9% and 11%, sandbag lunges 8% and 8%, sled pull 6%
  and 6%.
- Sled push: 3% and 2%. The most obsessed-over station in HYROX decides
  almost nothing between finishers, because almost everyone is bad at it
  in the same way.
- SkiErg, row and farmers carry combined: about 5%.

![Variance shares](charts/variance_shares.png)

The training market sells sled work because the sled is photogenic and
miserable. The variance says buy wall ball capacity, burpee economy and
transition discipline. Boring. True.

## Your second race is a different sport

Venue-adjusted, first race to second race, median change is -155 seconds
for men and -146 for women, about four months apart. Two thirds improve.
The gains are not fitness in the erg sense. SkiErg barely moves (-1s men).
The money is in wall balls (-23s, -17s), lunges (-16s, -14s), burpees,
Roxzone and the runs. Experience in HYROX is mostly learning where the
race actually leaks time. It leaks at the end, and between stations.

## Aging is not one curve

Median split by age group versus 30 to 34, same race and sex. At 60 to 64:

- Wall balls +46%, sandbag lunges +33%, burpee broad jump +26%
- Sled push +24%, sled pull +22%, farmers carry +17%
- Runs +12%, Roxzone +12%, row +9%, SkiErg +7%

![Age curves](charts/age_curves.png)

The aerobic machines forgive. Power under fatigue, at the end of the race,
does not. If you are aging into this sport, the wall ball is your
retirement account. Fund it early.

## The load scaling has one mispriced station

Open women carry lighter loads and it mostly works. Median women are
faster than median men at sled push (165s vs 179s on 102 kg vs 152 kg),
wall balls (412s vs 451s) and lunges (319s vs 325s). Then there is the
sled pull. Women pull 78 kg to the men's 103 kg and are still much slower,
362s vs 318s. Burpee broad jump (+16%) and SkiErg (+15%) are the other
big gaps, and those have no load to blame. If HYROX wanted the pull to
price like the push, the women's pull load is where the spreadsheet is
wrong, or the technique constraint, anchoring your bodyweight against the
rope, is doing something the load table does not capture.

## The business read

HYROX is a marketplace selling comparability. Venue effects this size are
a tax on the core promise, and they create arbitrage. A Toronto athlete
chasing an age-group podium or a PR is racing uphill against a Miami
athlete with the same fitness. Canadians feel this most. Toronto and
Ottawa fields are 78% and 81% Canadian. The US races are 1 to 4%
Canadian. The home crowd in the slowest building in North America is
Canadian, and their times travel badly on paper.

The fix is not mysterious. Marathon majors live with course effects by
being honest about them. HYROX could publish venue-adjusted times, or
standardize the two things that actually vary: run lap geometry and
Roxzone layout. Until then, venue shopping is a rational strategy, and
the fastest PR in North America is partly a plane ticket to Miami or
Boston.

## Methods and data

- Source: official results at results.hyrox.com, season 8 (2025/26),
  open singles, nine North American races. The list view can be ranked by
  any split, so I fetched every ranking and joined on entry id to rebuild
  full split sheets: 3,512 pages, zero failures. Day-level division codes,
  because the "Overall" lists are unreliable (Boston's is empty, Chicago's
  holds a subset) and some day lists duplicate every athlete.
- Clean sample: 23,960 athlete-races with complete splits, plausible
  totals and Roxzone between 60 and 1,500 seconds. Roxzone is derived as
  total minus runs minus stations, so it absorbs penalties.
- Athletes linked across races by hashed name, nation and sex. Names never
  leave the local cache. The committed dataset is anonymised.
- Venue effects: pairwise differences between races by the same athlete,
  log split on venue effects (sum-to-zero) plus log race order for
  experience. Cluster bootstrap by athlete, 300 reps. 1,668 men's pairs,
  1,128 women's.
- Variance shares: Cov(component, total) / Var(total), exact Shapley for
  a sum, demeaned within race-sex cells.
- Loads cited from the HYROX rulebook summaries for 2026/27, unchanged in
  structure from 2025/26: open men push 152 kg, pull 103 kg, carry
  2x24 kg, lunge 20 kg, wall ball 6 kg to 3.00 m. Open women 102, 78,
  2x16, 10, 4 kg to 2.70 m.

Reproduce: `python3 src/collect.py && python3 src/build_dataset.py &&
python3 src/analyze.py`. Collection caches every page, so reruns are
cheap. Numbers land in `data/summary.json`, charts in `charts/`.
