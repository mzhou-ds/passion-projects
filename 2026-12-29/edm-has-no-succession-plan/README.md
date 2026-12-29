# EDM Has No Succession Plan

**The median DJ in the DJ Mag Top 100 is 39. Only 3 of the 85 acts I could age are under 30, and 40 percent are over 40. Dance is the only genre that is old twice: old in the catalog and old in what people streamed today. The daily-stream-weighted age of a dance act is 39.4, the oldest of any genre I measured, and 48 percent of today's dance streams come from acts who will be over 50 in 2036. The headliner class is not being replaced. It is aging in place, and the pipeline underneath it is the same age as the top.**

*Musing with Mike · 2026-12-29 · Topic: edm · Build #111*

## Why this would surprise someone who knows the field

Everyone in dance music can name the young wave. John Summit is 32, Mau P is 30, Mochakk is 27. The story the scene tells itself is that the kids are taking over. I went looking for the kids in the numbers and they are mostly not there.

Start with the crown. Build #84 showed the DJ Mag top five is a closed club. This build puts birthdays on it. In 1997 the median top-five DJ was 34 and nobody in the top five was over 40. By 2022 to 2026, 48 percent of top-five slots are held by acts over 40 and 20 percent by acts over 50. The No. 1 DJ in 1997 was Carl Cox at 35. The No. 1 DJ in 2026 is David Guetta at 59, the oldest top-five slot in the thirty years of the poll. The youngest slot ever was Martin Garrix at 18 in 2014, and that year is the hinge: the median top-five age bottomed at 31 in 2014 and then climbed at 0.86 years per calendar year to 42 in 2025, easing to 38 in 2026 when Anyma and Alok rotated in. A healthy succession would age the median at roughly zero. This one aged at nearly a year a year for a decade.

Then the part nobody had measured. Country looks older than dance if you only count heads: median solo country act 42, median solo dance act 38. But country's old acts are catalog. Weight by what people actually streamed today and country gets younger, from a stream-weighted median age of 39.0 on lifetime streams to 36.8 on daily streams. Dance does not get younger. It goes from 39.3 to 39.4, the oldest daily number of the five solo genres, ahead of hip-hop at 37.0, country at 36.8, pop at 35.9 and Latin at 34.0. Twenty-one percent of today's dance streams go to acts over 50. In pop it is 3 percent. In Latin it is 6. The old guys in dance are not a legacy act on the side of the business. On a Tuesday in December, they are a fifth of the business.

And there is almost nobody underneath them. Two of the 58 solo dance acts in the roster are under 30: Whethan at 28 and Alan Walker at 29. That is 3 percent, against 30 percent in hip-hop, 30 percent in Latin and 19 percent in pop. There is not one act born in the 2000s in the dance roster. Acts born in the 1960s, three of them, still collect 17 percent of daily dance streams. When this cohort stops touring, there is no bench of 25-year-olds with comparable draw waiting. There is a bench of 38-year-olds, because the bottom half of the Top 100 has the same median age as the top ten.

## What I built

I took three snapshots already committed in this repo and put a birth date on every name. The DJ Mag top-five panel 1997 to 2026 and the full Top 100 for 2026 come from build #84. The cross-genre roster, 328 big acts in six genres with Kworb Spotify lifetime streams, daily streams and monthly listeners, comes from build #102. For each of the 397 unique names I resolved a Wikidata entity and pulled birth date (P569), founding date for groups (P571), career start (P2031) and members (P527), so a duo's age is the mean of its members where Wikidata lists them. 387 of 397 names got a birth or founding date, 364 got a person age. Every match, with its QID, description and score, is in `data/artist_ages.csv` for audit. Sixteen names needed a manual override after I read the audit rows (Wikidata thinks Drake is a French botanist if you let it), and one birth date, Honey Dijon's, is corrected against her Wikipedia article.

| # | Question | Data | Script |
|---|----------|------|--------|
| 1 | How old is the crown, and how fast is it aging? | DJ Mag top 5 by year, 1997–2026, 150 slots, 25 artists, birth dates | `src/02_analysis.py` |
| 2 | Is the pipeline younger than the top? | DJ Mag Top 100 2026 ages by rank band, climbers vs fallers, new entries | `src/02_analysis.py` |
| 3 | How old is a headline act in each genre? | 328-act roster, 6 genres, solo-person age, bootstrap CIs | `src/02_analysis.py` |
| 4 | How old is the act behind the stream, lifetime vs today? | Kworb lifetime and daily streams, stream-weighted median age | `src/02_analysis.py` |
| 5 | Which birth cohorts hold dance, and what must be replaced by 2036? | Birth-decade shares, daily streams from acts 40+ today | `src/02_analysis.py` |
| 6 | Do dance acts start younger or last longer? | Career start year and years active by genre | `src/02_analysis.py` |
| 7 | Does age predict current attention? | OLS of log daily streams on age, career length, genre | `src/02_analysis.py` |

Reproduce: `python3 src/01_fetch_wikidata.py && python3 src/02_analysis.py && python3 src/03_charts.py`. The fetch caches raw API responses under `data/raw/` (not committed, 123 MB of JSON) and is a no-op on rerun once cached. The committed `data/artist_ages.csv` is the snapshot used here. Definitions and caveats are in `data/PROVENANCE.md`.

## The findings

### 1. The crown aged a year a year for a decade

![Top 5 median age](charts/01_top5_median_age.png)

Median top-five age by era: 34 in 1997 to 2001, 34 in 2002 to 2006, 37 in 2007 to 2011, 33 in 2012 to 2016, 36 in 2017 to 2021, 40 in 2022 to 2026. Across all 150 slots, age rises 0.23 years per calendar year (p = 0.001), and the mean top-five age rose from 34 in 1997 to 41 in 2026. The 2014 dip is the Garrix and Hardwell moment, the last time the poll genuinely got younger. Since then the median climbed from 31 to 42 in 2025 before the 2026 rotation pulled it back to 38. The age spread inside the top five more than doubled, from 12 years in 1997 (Sasha at 28 to Carl Cox at 35, roughly) to 29 years in 2026 (Garrix at 30 to Guetta at 59). It is not a generation anymore. It is two generations sharing a podium, and the older one holds the top step.

Entrants are not the problem. The 20 acts who first entered the top five after 1997 did so at a median age of 32, and entrants since 2010 are younger, median 29, than entrants before it, median 34. The problem is volume and exit. Build #84 counted fewer than one new top-five face a year, and the incumbents do not leave, they just get older in the slot. Guetta first hit the top five in his forties and holds No. 1 at 59. Succession in dance music works like succession in a family business where the founder keeps the corner office.

### 2. The pipeline is the same age as the top

![Top 100 age](charts/04_top100_age.png)

The 2026 Top 100 median age is 39 (85 acts aged, bootstrap CI 37 to 40; if all 15 unaged acts, mostly duos Wikidata does not break into members, were 30, the median would be 37, and if they were all 45 it would be 39). Mean age is 41. Three acts are under 30: Mochakk at 27, Lilly Palmer at 28 and Alan Walker at 29. Forty percent are 40 or older and 15 percent are 50 or older, led by Carl Cox at 64, still ranked No. 23.

The rank bands are the tell. Median age is 39 in the top 10, 39 at ranks 11 to 25, 37 at ranks 26 to 50 and 39 at ranks 51 to 100. In a normal talent market the bottom of the list is where the young acts queue. Here the queue is the same age as the stage. Climbers are a little younger than fallers, median 36 against 39, and each extra year of age is associated with about 0.17 places of fall, though that is not significant (p = 0.24). Even the new entries are not young: the seven of twelve new entries I could age have a median age of 41, including a 52-year-old priest, Padre Guilherme, and Shimza at 43. New to the list is not new to the world. If the same 100 acts held their places for a decade, 40 percent of the list would be over 50 in 2036.

### 3. Dance is the second-oldest genre by heads, the oldest by today's streams

![Solo median age by genre](charts/02_solo_median_age_by_genre.png)

Median solo-act age: country 42 (n = 44), dance 38 (n = 58, CI 36 to 39), pop 34 (n = 47), hip-hop 34 (n = 50), Latin 33 (n = 44). Rock is left out of the solo charts because its roster has only four solo acts; on an act-age basis, counting founding years for bands, rock's stream-weighted act age is 42, the oldest of all, which is its own story about bands as durable firms.

![Stream-weighted age](charts/03_stream_weighted_age.png)

Weighting by streams is where dance separates. Lifetime-stream-weighted median age: dance 39.3, country 39.0, hip-hop 37.0, pop 35.9, Latin 34.0. Daily-stream-weighted, which is today: dance 39.4, hip-hop 37.0, country 36.8, pop 35.9, Latin 34.0. Every other genre's present is younger than or equal to its catalog. Dance's present is older than its catalog. That is the signature of a genre whose current hit-makers are the same people who made the catalog, still releasing, still touring, still collecting the daily number.

The tails say the same thing. Acts over 50 hold 18 percent of solo dance lifetime streams and 21 percent of daily streams. Under-30 acts hold 5 percent of lifetime streams. In Latin, under-30 acts hold 18 percent and over-50 acts hold 6. Hip-hop is 16 and 8. Pop is 14 and 2. Dance and country are the only genres where the 50-plus tail outweighs the under-30 tail, and country at least has Bailey Zimmerman, Ella Langley and Megan Moroney coming up underneath. Dance's entire under-30 bench, at headline scale, is Alan Walker and Whethan.

### 4. The 1980s cohort is the business, and the 1960s cohort has not left

![Dance birth cohorts](charts/05_dance_birth_cohorts.png)

By birth decade, solo and group-mean ages combined: acts born in the 1960s are 3 acts holding 15 percent of lifetime streams and 17 percent of daily streams. That is mostly Guetta, Tiësto and Bob Sinclar, still pulling 15.5, 4.2 and 2.0 million streams a day. The 1970s cohort holds 8 percent lifetime and 6 percent daily. The 1980s cohort is the core: 29 acts, 45 percent of lifetime streams, 47 percent of daily. The 1990s cohort is 27 acts with 33 percent lifetime and 30 percent daily, so the younger cohort is not gaining share in the present tense, it is losing a little. The 2000s cohort does not exist in this roster.

Split by the cohorts from build #102, the 17 pioneer acts have a median age of 47 and collect 42 percent of daily dance streams. The 30 peak-EDM acts, median 36, collect 36 percent. The 28 new-wave acts, median 35, collect 22 percent. Note the new wave's median age is 35, with a median career already 15 years long. The new wave is not young. It is just newer.

That last point is in the career clocks. Dance acts start at a median age of 18, same as hip-hop and Latin, younger than country at 23 and older than pop at 16. Median years active for a headline dance act is 18, and 37 percent have been active 20 years or more. The genre does not produce older stars by starting people late. It produces them by never replacing people who started young. A DJ who started at 18 in 2008 is 36 now and counts as the new wave. A DJ who started at 18 in 1998 is 46 and still headlines. Both are in the data. The 18-year-old who started in 2024 is not.

### 5. Age is not hurting them yet, which is exactly the risk

In an OLS of log daily streams on age, career length and genre across 226 solo acts, age carries a small negative coefficient, about 2.6 percent fewer daily streams per year of age, not significant (p = 0.11), while career length is positive and significant, about 3.6 percent more per year (p = 0.02). Within dance, age and audience depth are basically uncorrelated (Spearman r = 0.04). Read that as the market's current pricing: tenure is an asset and age is not yet a liability. That is why nobody is forced to plan succession. The fees clear, the streams clear, the festival poster prints.

The exposure is concentrated, though. Forty-eight percent of today's daily dance streams come from acts aged 40 and up, the highest share of any genre, ahead of hip-hop at 44, country at 40, rock at 40, Latin at 24 and pop at 20. Only 26 percent come from acts under 35, the lowest share. So the replacement problem is not gradual. When the 1960s and 1970s cohorts stop, roughly a quarter of daily demand has to be re-earned by somebody else, in a genre where build #102 showed the audience follows the song and the playlist more than the DJ. The catalog will keep streaming. The headliner fee is the part with no heir.

## What I would do with this

For promoters and festivals, the headliner market is a key-person risk register with no succession line. The acts who can close a main stage are a fixed, aging set, the poll that prices them admits fewer than one new face a year, and the bench is 39 years old. The mispricing is in the middle: acts in their early thirties with real daily streams, the Anyma and Alok profile, are the only credible heirs, and there are few enough of them that their fees should behave like scarce assets, not like the next name on a poster.

For labels and managers, the under-30 vacuum is the opportunity. Every other genre has a visible under-30 bench holding 14 to 18 percent of streams. Dance has 5 percent and two names. Whoever signs and develops the first genuinely young headline act, someone born after 2000 with daily streams at Alan Walker scale, owns a category the genre currently does not have. The catch from earlier builds still applies: the audience rents, so the act needs a voice and a catalog, not just a drop.

For the acts themselves, the data says keep going. Age is not priced against you yet and tenure pays. Carl Cox at 64 is ranked 23rd in the world. The rational career move in dance music is to never retire, which is precisely why the genre-level problem will not fix itself.

## Caveats

The roster is 328 big acts curated in build #102, not a census of working DJs. It measures the headline class, which is the class succession applies to, but a 24-year-old playing clubs in Toronto is invisible here until she is big. Ages come from Wikidata birth dates, which are usually right and occasionally wrong; I corrected the one clear error I found and the full audit file is committed. Fifteen Top 100 acts, mostly duos, have no person age because Wikidata does not list their members; the sensitivity bounds put the Top 100 median between 37 and 39 either way. Group ages are mean member ages where members are listed, founding years otherwise, and the two are never mixed inside one statistic. Kworb streams are a third-party snapshot from 2026-12-20. Daily streams are one day's number and move around, but the genre gaps here are years wide, not noise wide. Deceased acts stay in the roster where their catalog still streams, which mostly affects country, and if anything flatters the dance comparison.

## Files

- `src/01_fetch_wikidata.py` resolves names to Wikidata entities and writes `data/artist_ages.csv`
- `src/02_analysis.py` writes `output/findings.json` and the CSVs behind the charts
- `src/03_charts.py` writes `charts/`
- `data/inputs/` holds the three snapshots from builds #84 and #102
- `data/PROVENANCE.md` documents sources, definitions and match quality
