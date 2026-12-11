# Dance Music Has Borders

**Dance music is supposed to be the borderless genre. No lyrics to translate, no language barrier, one global festival circuit. So I measured it. Across 48 countries, two dance top-100 charts share about 4 tracks. Pop shares more. Country music shares almost twice as many. The genre with no language barrier is one of the most local genres on earth.**

*Musing with Mike · 2026-12-11 · Topic: edm · Build #93*

## Why this would surprise someone who knows the field

Ask anyone in dance music and they will tell you it travels. A track that works in Berlin works in Toronto works in Bangkok. That is the founding myth of the genre, and it is why headliners can tour the same set on four continents.

Nobody had measured whether the charts agree. They do not. On the same 37 storefronts, measured the same way on the same day, the average pair of countries shares 4.2 of their top 100 dance tracks. Pop shares 5.5. The all-genre chart shares 5.4. Country, the genre everyone assumes is a purely American product, shares 7.9. Only hip-hop, at 2.6, is more local than dance.

The mechanism is the interesting part. Overlap is not really measuring taste. It is measuring local supply. Country looks global because there is one capital, Nashville, and most countries have no country industry of their own, so they all import the same catalog. Dance looks local because every country has its own scene, its own labels, and its own DJs buying tracks. A genre fragments exactly where it is healthy. The borderless genre is the one with a local industry everywhere.

## What I built

I pulled the iTunes top-songs chart (top 100) for 49 Apple storefronts, in five versions each: Dance, Pop, Hip-Hop/Rap, Country, and all genres. That is 4,428 dance chart slots and 3,364 distinct dance tracks on 2026-12-11. Korea has no iTunes dance chart, so 48 storefronts have one. As a streaming cross-check I also pulled Apple Music's most-played top 100 for every storefront.

Tracks are matched by Apple track ID, so the same recording counts as the same track everywhere. Different edits and remixes are different IDs, which if anything understates overlap. The core measure is the overlap coefficient: shared tracks divided by the size of the smaller chart. Genre comparisons use the 37 storefronts where every chart has at least 50 entries, so no genre wins by having deeper charts. Hip-hop charts are shallower (median about 43 entries), so hip-hop is measured on its own 43 storefronts and flagged wherever it appears.

| # | Question | Method | Script |
|---|----------|--------|--------|
| 1 | How borderless is each genre? | Pairwise chart overlap, 37 common storefronts, 666 pairs per genre | `src/02_analysis.py` |
| 2 | How far does a dance track travel? | Countries charted per track, 3,364 tracks | `src/02_analysis.py` |
| 3 | Which countries listen to themselves? | Local-only share of each dance top 100 | `src/02_analysis.py` |
| 4 | Is there a global core? | Graph of countries sharing 10+ tracks, connected components | `src/02_analysis.py` |
| 5 | Does geography or language explain the borders? | OLS on 1,128 country pairs, bootstrap CIs | `src/02_analysis.py` |
| 6 | Is Canada a test market for dance? | Canada vs US overlap by genre, closest partners | `src/02_analysis.py` |
| 7 | How old is what each country dances to? | Release dates, median track age by country and genre | `src/02_analysis.py` |

Reproduce: `python3 src/01_fetch_charts.py && python3 src/02_analysis.py && python3 src/03_charts.py` (raw responses are cached in `data/raw/`, so the fetch is a no-op on rerun).

## The findings

### 1. Dance is more local than pop, and far more local than country

![Overlap by genre](charts/01_overlap_by_genre.png)

Two random countries share 4.2 dance tracks per 100. The median pair shares 3.3. And 103 of the 1,128 country pairs share zero dance tracks at all.

Streaming is more global than downloading. The all-genre Apple Music most-played charts share 13.1 tracks per 100 across the same storefronts, against 5.4 for all-genre iTunes downloads. So the absolute levels here are download levels, and I am not claiming streaming dance charts would show 4.2. The claim is the ranking, measured inside one chart system: dance fragments more than pop and far more than country. There is no public per-country dance streaming chart to run the same test on, which is itself part of why nobody had measured this.

### 2. The global dance hit barely exists

![Track reach](charts/06_track_reach.png)

87 percent of the 3,364 dance tracks chart in exactly one country. Only 19 tracks chart in ten or more. Only two chart in twenty or more, and they are two versions of the same record: "BAD TIMES" by Imael Angel & Cali Bee, in 31 countries, and its long version, in 24. It sits at a median rank of 6 where it charts. I had never heard of it. Neither, I suspect, have you.

That is the download chart talking. In 2026 a download chart moves on small absolute numbers, and a record can top dance charts on several continents without being a hit anyone can hum. Treat every number in this build as purchases, not listening. The people still buying dance tracks one at a time are disproportionately DJs, and DJs buy for their local floor. That is probably part of the mechanism, not just a caveat.

The familiar names are catalog. David Guetta holds the most dance slots overall, 69 across 30 countries. Second is Avicii, 60 slots across 32 countries, eight years after his death. "The Nights" alone charts in 19 countries. The closest thing dance has to a global repertoire is a decade old.

### 3. Every country's dance chart is mostly its own

![Local-only share by country](charts/03_local_only_by_country.png)

Israel's dance top 100 is 88 percent tracks found in no other country. South Africa is 84 percent, Colombia 81, Finland 81. Hong Kong, Singapore, Greece, Brazil, and the UAE are all above 75.

The United States is the least local chart on earth at 31 percent, which is what being the exporter looks like. Canada and the UK are next at 38. Then Kenya, Australia, and Germany, all near 42. The Netherlands, the supposed capital of dance music, sits at 52 percent local-only, more self-contained than Germany. Dutch dance is an export industry with a domestic market that mostly buys Dutch.

Asia is local everywhere. Japan 71 percent local-only, Indonesia 72, India 73, Vietnam 74, Hong Kong 78, Singapore 76. Taiwan is the most open Asian chart at 65. And the Asian charts do not point at each other. Japan, Taiwan, Singapore, and the Philippines each have the United States as their closest dance partner, and even then the overlap is 8 or 9 tracks per 100. Indonesia, Thailand, Vietnam, and India have Kenya as their closest partner, which says less about Kenya and more about how thin the shared layer is. When the global repertoire is four tracks deep, your nearest neighbor is noise.

### 4. There is a core, and half the world is not in it

Connect two countries when they share at least 10 dance tracks. You get one core of 23 countries: the US, Canada, the UK, Australia, New Zealand, Germany, the Netherlands, Belgium, Austria, Switzerland, Denmark, Spain, Italy, Poland, plus Argentina, Peru, Egypt, Saudi Arabia, Kenya, Nigeria, India, Malaysia, and Vietnam. The other 25 countries share 10 tracks with nobody. France is an isolate. So are Sweden, Norway, Ireland, Portugal, Brazil, Mexico, and Japan.

Drop the bar to 5 shared tracks and almost everyone connects. Only Finland and Israel stay isolated. So the structure is a thin global film over local charts, not separate blocs. The dendrogram and heatmap are in `charts/` if you want to see how weak the clustering is. Taste blocs are mostly a story we tell about a 4-track overlap.

![Overlap heatmap](charts/05_overlap_heatmap.png)

### 5. Geography and language explain almost none of it

Regress pairwise dance overlap on same region, same primary language, and both-English, across all 1,128 pairs. Same region adds 1.8 shared tracks per 100. Both-English adds 3.0. Same language adds 1.1, with a confidence interval that crosses zero. Together they explain 10 percent of the variance.

That is the second surprise. If dance borders were language borders, the language term would carry the model. It does not. The borders are scene borders. Each country's chart is filled by its own producers, labels, radio, and club circuit, and those do not line up neatly with region or language. Finland and Israel are not isolated because of Finnish and Hebrew. They are isolated because they have strong local scenes and small populations.

### 6. Canada is a worse test market for dance than for pop

Canada and the US share 29 dance tracks, 32 percent of the smaller chart. That is the closest pair involving either country, and it still means two thirds of Canada's dance top 100 is not on the US chart. In pop they share 36. In the all-genre download chart, 42. In Apple Music streams, 51.

Canada's next closest dance partners are the UK at 19 shared, Australia at 13, and Germany at 12. The standard industry move of testing a record in Canada before the US rests on Canada being a smaller, similar market. For dance it is similar in the way a cousin is similar. A track breaking in Toronto tells you less about Chicago than a pop track would.

### 7. Some countries dance to this month. Some dance to 2014.

![Median track age by country](charts/07_median_age_by_country.png)

The median dance track on these charts is 3.8 years old. 44 percent of dance slots are tracks over five years old, and a third are over ten. Only 14 percent are under 90 days. Dance is still fresher than pop, whose median charting track is 10.9 years old, because download pop is now mostly catalog and Christmas.

The spread by country is enormous. Germany's median dance track is 206 days old. Romania's is under a year, South Africa's about a year, the US about two. Argentina's median is 12.7 years. Japan's is 8.2, Denmark's 11.9, Kenya's 11.4. Germany buys new dance music. Much of the world buys the dance music it already knows.

Two smaller markers of how dance is built differently. Remixes are 11.7 percent of dance slots, against 1.3 percent of pop. Collaborations are 31 percent of dance slots, against 11 percent of pop. The unit of dance is not the song. It is the version.

## What this means if you work in it

A global headliner is not evidence of a global repertoire. The festival circuit tours the same names because promoters book names, but the tracks underneath are local. That has a price implication. A headliner's fee assumes their music is already in the market. In most markets, measured by what people buy, it is not. The local support act is not decoration. In Israel, South Africa, Colombia, or Finland, the local act is most of the chart.

For labels and managers, the 87 percent single-country figure is the planning number. A dance record breaking at home has, on this evidence, almost no mechanical carry to the next market. Each market is a separate launch with a separate local scene to win. Pop economics, where one global push compounds, do not transfer.

And for anyone using charts to read demand: download charts in 2026 measure a thin, DJ-heavy slice of buying. They are still real money and still the only per-country genre charts Apple publishes. But the most global dance record on earth right now is one nobody can hum, and that should discipline how much weight any single chart gets.

## Caveats

- One day, 2026-12-11. Chart overlap on a single day is a snapshot. A different week would move the levels some. The genre ranking would need a very strange week to flip.
- Downloads, not streams. Streaming overlap is roughly 2.4x download overlap on the all-genre chart. If a per-country dance streaming chart existed, dance would look more global than 4.2 per 100. Whether it would pass pop is unmeasured.
- iTunes genre tags are Apple's. "Dance" includes phonk and other sounds a Beatport chart would file elsewhere. That is consistent across countries, so the comparison holds, but the genre boundary is Apple's, not the scene's.
- Track IDs split edits and remixes. Two countries charting different mixes of the same song count as not sharing it. This understates overlap for dance more than for pop, since dance has more versions. It does not explain a gap this size, but it is in there.
- Korea has no iTunes dance chart and is missing. China is not an Apple storefront for this chart either. Asia here means the ten storefronts listed.
- Region and language coding is one primary language per storefront, deliberately coarse. It is a test of blocs, not linguistics.

## Data

- iTunes top-songs RSS, top 100 per storefront per genre, fetched 2026-12-11: `data/raw/itunes_{genre}_{cc}.json`
- Apple Music most-played top 100 per storefront: `data/raw/applemusic_all_{cc}.json`
- Parsed long table: `data/charts_long.csv` · Pairwise overlaps: `data/pairs_*.csv`
- Country stats: `data/dance_country_stats.csv` · Track reach: `data/dance_track_reach.csv`
- All headline numbers: `data/findings.json` · Provenance: `data/PROVENANCE.md`
