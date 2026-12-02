# The Crown Never Changes Hands: EDM's Top Is a Closed Club

**Build #84 — 2026-12-02 — edm**

Every October, DJ Mag announces the world's No. 1 DJ, the press calls it a popularity contest, and everyone argues about whether the winner deserves it. The argument assumes the top of dance music turns over. It does not. I pulled every year of the poll since the public vote began, plus the full 2026 Top 100, plus three Beatport Top 100 charts as they stood on December 2, and measured the churn directly. Eleven DJs have held the No. 1 crown in thirty years. The top five admits fewer than one new face a year. Armin van Buuren spent twenty-two consecutive years in the top five. And the poll and the download chart, the two scoreboards the scene actually watches, barely share any names at all.

## Why this would surprise someone who knows the field

Ask anyone who works in dance music whether the DJ Mag poll is a fickle popularity contest and they will say yes, then argue about this year's winner. The poll's own coverage leans into the drama of climbers and new entries. Nobody had measured the turnover, and the turnover says the drama is a rounding error. Across 150 top-five slots from 1997 to 2026, only 25 DJs appear at all. Ten of the 29 year-to-year transitions had zero new faces. No year ever admitted more than two. The churn rate fell by almost half between the poll's first era and its second, from 21.7 percent to 12.9 percent. The club is not just closed. It is closing.

The second surprise is who owns the club now. The poll was invented in Britain, and British DJs held 48 percent of the top-five slots from 1997 to 2009. Since 2010 they hold 2 percent. No British DJ has been in the top five since Above & Beyond in 2011. The Dutch took the poll instead: 49 percent of all top-five slots since 2010, and 40 percent across the whole thirty years. But the Dutch dominance is a top-of-the-poll phenomenon, not a whole-poll one. The Dutch are only 17 percent of the full 2026 Top 100. The bottleneck is at the very top, which is exactly where headliner fees are set.

The third surprise is that the poll and the chart are two different games. Only six of the 25 DJs who have ever been top five appear anywhere in the three Beatport Top 100 charts. Only 23 of the 354 distinct artists on those charts are in the 2026 DJ Mag Top 100. The chart's stars are HUGEL, Prospa, Cloonee, John Summit, Mau P, names that sit in the poll's middle or only just entered it. The poll's crown holders mostly do not chart. One scoreboard rewards tenure and a fanbase built over decades. The other rewards a release from three weeks ago. Promoters price headliners off the poll. DJs actually get booked off the chart. The two prices are set by different markets, and nobody had put a number on how far apart they are.

## What I built

| # | Question | Data | Script |
|---|----------|------|--------|
| 1 | How many DJs have held the crown, and how long do reigns last? | DJ Mag Top 5 by year, 1997-2026, 150 slots (Wikipedia) | `src/01_fetch_djmag.py`, `src/02_analysis_djmag.py` |
| 2 | How fast does the top 5 turn over, and who stays? | Same panel: churn, spells, tenure, slot concentration | `src/02_analysis_djmag.py` |
| 3 | Which countries own the top 5, and has that changed? | Nationality per artist, era split 1997-2009 vs 2010-2026 | `src/02_analysis_djmag.py` |
| 4 | Is the DJ poll stickier than the club and festival polls? | DJ Mag Top 100 Clubs 2006-2026, Top 100 Festivals 2019-2026 | `src/01b_fetch_poll_tables.py`, `src/02_analysis_djmag.py` |
| 5 | How much of the whole Top 100 turns over in a year? | Full DJ Mag Top 100 DJs 2026 with 2025 positions | `src/01c_fetch_top100_2026.py`, `src/02b_analysis_top100_2026.py` |
| 6 | What predicts staying in the top 5? | Artist-year panel, n=145; gradient boosting + logistic regression, permutation importance | `src/03_model.py` |
| 7 | Who owns the download chart, artist by artist and label by label? | Beatport Top 100, Techno Top 100, House Top 100, snapshot 2026-12-02 (live browser read) | `src/02c_analysis_beatport.py` |
| 8 | How fast does the Beatport chart turn over? | Dec 2 snapshot vs the Nov 21 snapshot from build #75 | `src/02c_analysis_beatport.py` |

Reproduce: `python3 src/01_fetch_djmag.py && python3 src/01b_fetch_poll_tables.py && python3 src/01c_fetch_top100_2026.py && python3 src/02_analysis_djmag.py && python3 src/02b_analysis_top100_2026.py && python3 src/02c_analysis_beatport.py && python3 src/03_model.py && python3 src/04_charts_djmag.py && python3 src/05_charts_beatport.py` (the Beatport snapshot in `data/raw/beatport_*_2026-12-02.txt` was read from beatport.com in a live browser on Dec 2; direct curl returns 403).

## The findings

### 1. Eleven DJs have held the crown in thirty years

David Guetta has six No. 1s, a record he set in October 2026. Armin van Buuren and Martin Garrix have five each. Tiesto has three. Paul Oakenfold, Paul van Dyk, Hardwell, and Dimitri Vegas and Like Mike have two each. Carl Cox, Sasha, and John Digweed have one each. That is the whole list. The longest consecutive reign is Armin's four years, 2007 to 2010. Nobody has ever held the crown for five straight years.

![The #1 crown by year](charts/01_crown_timeline.png)

### 2. The top five admits fewer than one new face a year

Mean churn is 16.6 percent, or 0.83 new artists per year. Ten of the 29 year-to-year transitions had zero new faces. No year ever had more than two. The churn rate fell from 21.7 percent in 1998-2009 to 12.9 percent in 2010-2026. Only 25 DJs have ever been in the top five. The top three artists by total slots, Armin, Tiesto, and Guetta, hold 36 percent of all 150 slots. The top five hold 53 percent.

The tenure distribution is two populations, not one. The median top-five spell lasts three years, but five spells last ten years or more, and eleven of the 29 spells last exactly one year. Either you get in and stay for a decade, or you visit once. Armin's run is the extreme: 22 consecutive years in the top five, 2002 to 2023, then a year out, then back in 2025 for a 23rd year. Tiesto ran 16 straight years, 2002 to 2017. Dimitri Vegas and Like Mike and Martin Garrix have both been in since 2014, thirteen straight years and counting.

![New faces in the top 5 by year](charts/02_churn_by_year.png)

![Years in the top 5](charts/03_years_in_top5.png)

### 3. The Dutch took the poll, and the British vanished from it

The Netherlands holds 60 of the 150 top-five slots, 40 percent. The UK holds 33, but 31 of those came before 2010. Split by era, the UK falls from 48 percent of slots in 1997-2009 to 2 percent in 2010-2026, while the Dutch rise from 28 percent to 49 percent. No British DJ has been in the top five since Above and Beyond in 2011. France, Belgium, and Brazil fill most of the rest of the modern top five. The Dutch dominance is concentrated at the very top: the Dutch are only 17 percent of the full 2026 Top 100, 20 percent of the top ten, and 25 percent of the top twenty. The bottleneck is the top five itself.

![The Dutch takeover](charts/04_dutch_takeover.png)

### 4. The DJ poll is stickier than the club poll, and the festival poll has one winner

The club poll turns over almost twice as fast as the DJ poll: mean churn 30.0 percent against 16.6 percent, with nine distinct No. 1 clubs in 21 years against eleven distinct No. 1 DJs in 30 years. The festival poll is the most concentrated of all: Tomorrowland has been No. 1 in all six polled years, 2019 and 2022-2026, and only eleven festivals have ever been in its top five. DJ Mag runs three popularity contests. The DJ one is the slowest moving, which is strange, because DJs are the most numerous and the most argued about.

### 5. The whole Top 100 turns over at the same slow rate, but the middle moves

The full 2026 Top 100 kept 85 of its 100 names from 2025: twelve new entries and three re-entries. The top ten kept nine of ten names; only Vintage Culture entered and only Afrojack left. But inside the list there is real movement. The median returning DJ moved seven places. John Summit, Mau P, and CHRIS STASSY each climbed 22 places. Vini Vici fell 39, Quintino 29, Above and Beyond 26, Eric Prydz 25. The Dutch cohort slid hardest in 2026, down 6.5 places on average against 0.8 for everyone else, driven by Hardwell down 14, Quintino down 29, Oliver Heldens down 13, and R3hab down 17. The old guard is not being pushed out of the poll. It is sliding down inside it.

### 6. What predicts staying in the top five: your rank, and your streak

The base rate is high: a top-five DJ returns next year 83.4 percent of the time. But the rate splits hard by rank. A No. 1 returns 29 times out of 29, a perfect record across the whole panel. A No. 5 returns 44.8 percent of the time. A debut year returns 64.3 percent of the time; a DJ with a streak of five or more years returns 89.9 percent of the time. A gradient boosting model and a logistic regression both predict return with cross-validated AUC around 0.82 to 0.84, and rank dominates the permutation importance. The logistic coefficients add a subtlety: conditional on the current streak, a longer total history slightly lowers the chance of returning. It is the streak that protects you, not the resume. The model gives the 2026 top five these chances of returning in 2027: Guetta 1.00, Garrix 1.00, Alok 0.99, Dimitri Vegas and Like Mike 0.77, Anyma 0.74. Anyma, the only debutant in the 2026 top five, is the one to watch.

### 7. The download chart has a different gatekeeper in every genre

The main Beatport Top 100 is wide open at the artist level: 168 distinct artists across 192 slots, the busiest artist (HUGEL) holds four slots, artist HHI is 68 on a 10,000 scale. The gate is the sound, not the name: median 130 BPM, 87 percent inside 124 to 136 BPM, 62 percent minor key, median track age 26 days, 54 percent released within the last month. Only three Mainstage tracks and two Techno tracks make the main chart at all. The sound of the chart is house and tech house: 28 House and 17 Tech House tracks, then Dance/Pop with nine.

The genre charts are owned. In the Techno Top 100, Drumcode holds 29 tracks, a 29 percent share with label HHI of 1,000, and Adam Beyer appears on nine of them. The top three labels hold 39 percent. In the House Top 100, LTF Records holds twelve tracks, and the top three labels hold 23 percent. House is also the old-soul chart: median age 47 days against 26 for the main and techno charts, 15 percent of its tracks are over a year old, and its oldest track is Junior Jack's "Stupidisco" from 2004. Techno's oldest is Delano Smith from 2008. The main chart's oldest is Stardust's "Music Sounds Better With You" from 2019, the same zombie that was in the November snapshot. One more contrast: techno is a major-key genre, only 21 percent minor, against 62 percent minor on the main chart and 82 percent minor in house.

![Label concentration by chart](charts/05_label_concentration.png)

![Track age by chart](charts/07_track_age.png)

### 8. Two games: the vote and the download

Only six of the 25 DJs who have ever been in the DJ Mag top five appear anywhere in the three Beatport charts: Armin van Buuren, David Guetta, Tiesto, Dimitri Vegas, Paul Oakenfold, and John Digweed. Only 23 of the 354 distinct artists on those charts are in the 2026 DJ Mag Top 100, 6.5 percent. The overlap is mostly the new guard: John Summit, HUGEL, Prospa, Cloonee, Mau P, Dom Dolla, PAWSA, Chris Stassy, Miss Monique, ARTBAT, Joseph Capriati, Charlotte de Witte, FISHER, Mochakk. The poll's crown holders mostly do not chart, and the chart's stars mostly do not poll. Joseph Capriati is the only artist with distinct tracks in all three Beatport charts.

The two scoreboards also forget at different speeds. The DJ Mag poll kept 85 percent of its names year to year. The Beatport Top 100 kept 65 percent of its titles over eleven days, 64 of 99, and the survivors moved a median of ten places in that window. The sound stayed put while the names churned: median BPM 129 to 130, the 124 to 136 share 92 to 87 percent, the minor share flat at 62 percent. The poll remembers for decades. The chart forgets in weeks.

![Two games](charts/06_two_games.png)

## The operator takeaway

There are two markets for a DJ's name, and they price different things. The poll market prices tenure, fanbase, and a streak: once you are in the top five, you return 83 percent of the time, and a No. 1 has never once dropped out the next year. That is why headliner fees behave like rent on a fixed asset. There are only about ten names that can headline a main stage, and the poll says the set barely changes. The chart market prices this month's release: median age 26 days, two-thirds of the chart gone in eleven days. A new DJ's realistic path is not the poll. It is the chart, and inside the chart the realistic path is a genre gatekeeper: Drumcode in techno, LTF in house, Defected and Toolroom behind them. For a promoter, the arbitrage is the gap between the two markets: the chart's stars (John Summit, HUGEL, Prospa, Cloonee) are the poll's middle, which means they are underpriced as headliners relative to where the crowd's ears already are. For a label, the lesson is the opposite: the main chart has no owner, but the genre charts do, and the owner takes a third of the shelf.

## Methods and caveats

- DJ Mag top-five tables come from Wikipedia's DJ Mag Top 100 DJs page, fetched Dec 2, 2026, and cross-checked against DJ Mag's own October 2026 results article (Guetta's record sixth No. 1, Garrix No. 2, Anyma up seven to No. 3). The 2026 poll was announced Oct 6, 2026 at UNVRS in Ibiza.
- Nationalities are as listed on each artist's Wikipedia page. Anyma is coded Italian (Matteo Milleri, born in Italy). Duos are coded by their shared home country.
- The full 2026 Top 100 comes from technoairlines.com's republication of DJ Mag's list, cross-checked position by position against an independent full list; the only difference was an ellipsis character in "Fred again..".
- Beatport charts were read from beatport.com in a live browser on Dec 2, 2026 (direct curl returns 403). Three charts, 100 tracks each, no parsing errors. The House chart is the real House Top 100 at beatport.com/genre/house/5/top-100; the /15 URL in the original task loads Progressive House, which was not used.
- The Nov 21 snapshot is from build #75 (2026-11-21/the-release-glut). Titles were matched after stripping version suffixes and parentheticals, with a token-prefix rule for remixer names wedged before "Remix" (e.g. "Street Player ESSED Remix"). All 64 matched pairs were eyeballed; the Nov 21 file contains two different versions of "Looking For You", so the base is 99 distinct titles.
- The return model uses 145 artist-years, 1997-2025. Small n, so treat the 2027 probabilities as a model's read, not a forecast. Cross-validation is 5-fold stratified; the gradient boosting and logistic models agree (AUC 0.82 and 0.84).
- DJ Mag is a public vote, not a measure of quality or of what DJs actually play. Beatport is a DJ download store, not a measure of what listeners stream. The build is about the two scoreboards, not about who is best.

## Sources

- DJ Mag Top 100 DJs history and club/festival polls: https://en.wikipedia.org/wiki/DJ_Mag_Top_100_DJs (accessed 2026-12-02)
- DJ Mag Top 100 DJs 2026 results: https://djmag.com/features/dj-mag-top-100-djs-2026-record-breaking-numbers-vote-our-annual-poll-of-worlds-top-djs (Oct 7, 2026)
- Full 2026 Top 100 list: https://www.technoairlines.com/blog/dj-mag-top-100-djs-2026-results
- Beatport Top 100, Techno Top 100, House Top 100: https://www.beatport.com/top-100 (snapshot 2026-12-02)
- Beatport Top 100, Nov 21 snapshot: build #75, `2026-11-21/the-release-glut/data/raw/beatport_top100_2026-11-21.csv`

## Files

- `src/01_fetch_djmag.py` — DJ Mag top 5 by year, 1997-2026
- `src/01b_fetch_poll_tables.py` — clubs and festivals top 5
- `src/01c_fetch_top100_2026.py` — full 2026 Top 100
- `src/02_analysis_djmag.py` — crown, churn, tenure, nationality, poll comparison
- `src/02b_analysis_top100_2026.py` — 2026 Top 100 turnover and Dutch share
- `src/02c_analysis_beatport.py` — Beatport concentration, overlap, 11-day turnover
- `src/03_model.py` — return-to-top-5 model (gradient boosting + logistic, SHAP-style permutation importance)
- `src/04_charts_djmag.py`, `src/05_charts_beatport.py` — charts
- `data/djmag_results.json`, `data/top100_2026_results.json`, `data/beatport_results.json`, `data/model_results.json` — all computed numbers
- `data/raw/` — source tables and Beatport snapshots as read
- `charts/` — 7 charts
