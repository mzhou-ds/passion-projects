# Dance Music Rents Its Audience

**The median big dance act gets 8% of its Spotify streams from tracks where it is the only name on the credit. Rock gets 99%. Pop gets 62%. And the audience is just as rented as the catalog. A monthly listener of a dance act streams about a tenth of a song a day. A hip-hop listener streams more than twice that. Dance music is a marketplace with great liquidity and terrible retention. It rents the voice, and then it rents the listener.**

*Musing with Mike · 2026-12-20 · Topic: edm · Build #102*

## Why this would surprise someone who knows the field

Everyone in dance music knows DJs collaborate with vocalists. That is not the finding. The finding is the size of it, and what sits next to it.

I took 328 of the biggest acts in six genres and matched them against Kworb's Spotify tables: the top 3,000 artists by lifetime streams, with every artist's streams split into solo, co-lead, and as-feature, plus monthly listeners. 314 acts matched. The median dance act (63 acts, from Tiësto to John Summit) gets 7.8% of its lifetime streams from solo tracks. 67% comes from co-billed lead tracks. 23% comes from tracks where somebody else leads and the DJ is the feature. Pool all 505 billion dance streams in the roster and solo is still only 10.7%.

David Guetta is the extreme case of the biggest name. He has 46 billion streams, 1,051 tracks, and a solo share of 1.2%. Calvin Harris is at 17.8%. Martin Garrix is at 9.1%. Gryffin, Diplo, Jax Jones, Major Lazer, MEDUZA, Jonas Blue, and Topic are all under 1%.

Then the second half. Latin and hip-hop also collaborate a lot. Their median solo shares are 26% and 39%. But their audiences are deep: 0.253 and 0.235 daily streams per monthly listener. Dance is at 0.104, last of the six genres, well below pop (0.171), country (0.164), and rock (0.163). So collaboration alone does not explain a shallow audience. A feature verse in hip-hop is a peer showing up, and fans follow both names home. A dance vocal is usually a voice hired onto a track, and the listener follows the song, the playlist, or the workout. Not the DJ.

That is the mechanism hiding under the familiar stat. Monthly listeners make dance acts look like pop stars. Streams per listener say they are closer to a utility. The headliner fee is priced on the first number. The merch, the ticket repeat rate, and the fan club are priced on the second.

## What I built

| # | Question | Data | Script |
|---|----------|------|--------|
| 1 | Who owns the streams under an artist's name? | Kworb top 3,000 Spotify artists by streams, solo / co-lead / feature split, 314 matched roster acts in 6 genres | `src/01_fetch_kworb.py`, `src/03_analysis.py` |
| 2 | How deep is each genre's audience? | Kworb top 2,500 by monthly listeners; daily streams per monthly listener, catalog velocity, current vs peak listeners | `src/03_analysis.py` |
| 3 | Is the dance gap just size? | Streams-quintile tier matching plus OLS of log depth on genre with size controls | `src/03_analysis.py` |
| 4 | Does the solo catalog exist but not collect? | Kworb artist pages for all 314 acts: track counts by credit type, top-1/5/10 concentration | `src/02_fetch_artist_pages.py` |
| 5 | Is the new wave different? | Dance split into pioneer / peak-EDM / new-wave cohorts | `src/03_analysis.py` |
| 6 | Do the scene's own scoreboards see this audience? | DJ Mag Top 100 2026 and Beatport Top 100 (2026-12-02, build #84) matched to the streaming elite | `src/03_analysis.py` |
| 7 | What predicts audience depth at all? | OLS on 289 acts with drop-one R2 | `src/03_analysis.py` |

Reproduce: `python3 src/01_fetch_kworb.py && python3 src/02_fetch_artist_pages.py && python3 src/03_analysis.py && python3 src/04_charts.py`. The two Kworb table snapshots are saved under `data/raw/`. Artist pages are cached locally and parsed into `data/artist_pages.csv`, so the numbers in this README can be audited after Kworb updates. Rosters are curated in `src/rosters.py`. Definitions and caveats are in `data/PROVENANCE.md`.

## The findings

### 1. The DJ owns almost none of the catalog

Median artist, share of lifetime streams:

| Genre | n | Solo | Co-lead | As feature | Depth (streams/listener/day) |
|---|---|---|---|---|---|
| Dance | 63 | **7.8%** | 67.2% | 23.1% | **0.104** |
| Latin | 50 | 26.2% | 29.8% | 41.6% | 0.253 |
| Hip-hop | 51 | 39.3% | 22.9% | 34.1% | 0.235 |
| Pop | 53 | 62.4% | 13.8% | 13.3% | 0.171 |
| Country | 49 | 77.1% | 11.0% | 8.6% | 0.164 |
| Rock | 48 | 99.0% | 0.4% | 0.1% | 0.163 |

Bootstrap 95% CI on the dance solo median is 4.1% to 12.2%. The next lowest genre, Latin, is 16.7% to 30.2%. They do not overlap. Medians of shares do not have to sum to 100, so the pooled version is in chart 1: dance solo 10.7%, co-lead 64.2%, feature 25.1% of 505 billion streams.

![Stream ownership](charts/01_stream_ownership.png)

It is not a size effect. Split the pooled roster into lifetime-streams quintiles and dance has the lowest solo share in every tier where at least five dance acts sit, from 11% in the smallest tier to 3% in the middle tier. The biggest dance acts are not more solo. Guetta and Calvin Harris are the two biggest streamers in the dance roster and they sit at 1.2% and 17.8%.

![Tier matched](charts/06_tier_matched.png)

### 2. The audience is wide and shallow

Depth is daily streams divided by monthly listeners. It is rough, but it separates a fan base from a playlist placement. The median dance listener accounts for 0.104 streams a day. That is about three streams a month. The median Latin listener accounts for 0.253 a day, hip-hop 0.235, pop 0.171.

![Audience depth](charts/02_audience_depth.png)

Controlling for catalog size and listener count in an OLS on log depth, Latin acts run about 81% deeper than dance, country 57%, hip-hop 54%, rock 25%, and pop 12%. The genre dummies and size controls explain 55% of the variance. Dance is the baseline everyone else beats.

Catalog velocity tells the same story from the other side. Daily streams as a share of lifetime streams: dance 0.023% a day, last again, against Latin 0.045% and rock 0.036%. And the median dance act sits at 74% of its peak monthly listeners, against 95% for Latin and 87% for rock. The audience arrives for a record and leaves with it.

### 3. Collaboration is not the cause. The kind of collaboration is.

Plot every act on solo share against depth and dance sits alone in the bottom-left corner. Latin and hip-hop prove you can share credits all day and still own a deep audience. Their collaborators are other artists with fans of their own. The dance collaborator is usually a vocalist whose name carries the emotional memory of the song, while the DJ's name carries the drop. When the next record comes, the listener has no strong reason to follow the DJ rather than the voice, or neither.

![Solo vs depth](charts/03_solo_vs_depth.png)

The exceptions prove the rule. RÜFÜS DU SOL is the deepest dance act in the roster at 0.205, and it is also the most solo at 86%. It behaves like a band, because it is one. FISHER is at 42% solo and Dom Dolla at 37%, both well above the dance median, and both built their names on records that sound like them without a hired voice on top. John Summit is the interesting middle case: 12% solo, but 0.189 depth, third deepest in dance. He has been building a fan identity on top of a rented catalog. That is exactly the asset this data says is scarce.

### 4. The solo catalog exists. It just does not collect.

The median dance act has 180 tracks in its Kworb catalog, and only 12% of them are solo. So this is not only a demand story. The supply is collaborative too. But the gap still widens on the stream side: 12% of tracks collect 8% of streams. For rock it is 95% of tracks and 99% of streams. For pop, 60% of tracks and 62% of streams. Dance is the genre where solo work underperforms its own shelf share.

![Solo tracks vs streams](charts/04_solo_tracks_vs_streams.png)

Concentration makes it worse. The median dance act gets 64% of its lifetime streams from its top 10 tracks, tied with rock for the highest of the six genres, against 38% for Latin and 41% for hip-hop. Across all 289 acts with full data, top-10 concentration is the single biggest predictor of depth in the model (dropping it costs 0.23 of R2, against 0.02 for solo share). A concentrated catalog normally means fans replaying the hits. Dance has the concentration without the depth. The hits are replayed, just not by people who count as the artist's listeners in any loyal sense. They are replayed by playlists.

Streams per track put a price on it. The median pop track in this roster carries 150 million lifetime streams. Latin 90 million, hip-hop 82 million, rock 49 million, dance and country 29 million. Dance releases into the most crowded shelf and each unit collects the least, which lines up with the release-glut finding from build #75.

### 5. Three generations, same rental

Pioneers (15 matched of 17) sit at 8.0% solo and 0.115 depth. Peak-EDM (30 of 30) sits at 6.8% and 0.099. The new wave (18 matched of 28) sits at 12.6% and 0.109. The new wave is a bit more solo, which fits build #57's finding that it skipped the pop crossover. But its depth is no better. It swapped the pop vocalist for the club record and kept the rented audience.

![Dance cohorts](charts/05_dance_cohorts.png)

The missing names matter too. 12 of 75 dance roster acts are not in the streaming top 3,000 at all, including Peggy Gou, Anyma, Charlotte de Witte, Amelie Lens, Black Coffee, and Cloonee. Every pop, hip-hop, and Latin roster act matched. The club's current headliners are simply not in the streaming elite, which is the same two-scoreboards problem build #84 found with the DJ Mag poll.

### 6. The scene's scoreboards barely touch the streaming elite

Only 40 of the DJ Mag Top 100 DJs of 2026 are in Kworb's top 3,000 by streams, and the median matched DJ sits at streams rank 706. Anyma, Charlotte de Witte, Peggy Gou, Black Coffee, Carl Cox, and Solomun are all absent. On the Beatport Top 100 from December 2, 168 distinct artists are credited and only 17 are in the streaming top 3,000. Several of those 17 are not dance acts at all. They are Chicago, James Brown, Snoop Dogg, and Bone Thugs-n-Harmony, sampled or remixed into the chart.

So there are three markets pricing three different things. The poll prices tenure and fan voting. Beatport prices this month's club record. Spotify prices the rented audience. A promoter who reads monthly listeners as fan demand is reading the third market with the first market's assumptions.

## What this means if you run the business

I spent years on marketplaces, so here is the translation. A dance act is a two-sided platform. One side is voices and songs. The other side is listeners in contexts: gyms, parties, drives, pregames. The DJ matches them and takes a fee in attention. Liquidity is excellent. Retention is not, because neither side is loyal to the platform. The voice can record with anyone. The listener was never there for the DJ.

That model is great for reach and bad for pricing power. It explains why headliner fees keep rising on monthly listeners while so many dance acts cannot sell a second night in the same city, cannot move merch like a rock band with a third of the listeners, and age out fast when the context changes. It also says where the mispricing is. Acts with real depth at dance scale, like RÜFÜS DU SOL, Fred again.. (0.177 depth, 16% solo), John Summit, and FISHER, own an asset the market mostly prices as if it were rented. And a vocalist with a deep audience of her own is not a feature cost. She is the retention layer.

If I were signing or booking, I would put depth next to monthly listeners on every one-sheet, and I would pay for the ratio, not the reach.

## Limitations

The rosters are curated, not sampled. They are the biggest streaming acts in each genre plus, for dance, the club headliners who mostly fell below the cutoff. Genre calls are mine. Becky Hill is in dance, Post Malone and The Weeknd are in pop, and moving them does not change the medians in any material way. Dropping Becky Hill, RÜFÜS DU SOL, and Galantis from dance moves the solo median from 7.8% to 6.8% and leaves depth at 0.106.

Kworb aggregates Spotify's public counts. It is a third party, totals can lag, and credits follow Spotify metadata, including remix credits. A duo counts as one credited name, so a Chainsmokers-only track is solo here. That flatters dance, since dance has more duos. 12 dance acts and 12 country acts have no monthly-listener figure in the top 2,500 table, so depth is computed on 51 of 63 dance acts. Those missing acts are smaller, and there is no reason to think they are deeper.

Depth is a ratio of a daily flow to a monthly stock, measured on one day, December 20. Holiday listening could move it. It should not move it by genre in a way that flips a 2.4x gap. This is also a snapshot of lifetime catalogs, so older acts carry older collaboration habits. The cohort split is the check on that, and it does not rescue the story.

## Files

- `src/rosters.py` curated genre rosters with dance cohorts
- `src/01_fetch_kworb.py` Kworb tables to CSV, roster matching
- `src/02_fetch_artist_pages.py` artist pages, track counts, concentration
- `src/03_analysis.py` all results to `output/results.json`
- `src/04_charts.py` the six charts
- `data/PROVENANCE.md` sources and definitions
