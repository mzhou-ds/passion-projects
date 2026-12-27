# Build #109: Canada's Netflix Twin Is Iceland. America's Is Canada.

**Topic:** culture (Canada vs US) · **Date:** 2026-12-27 · Musing with Mike

I grew up in Edmonton and live in San Francisco. The standard story, the
one I believed, is that Canada and the US are one culture with a border
drawn through it, and if you measured what the two countries actually
watch, they would be each other's closest match by a mile.

Netflix publishes the data to test that. Every week since July 2021 it
has released the Top 10 Films and Top 10 TV lists for 94 countries. I
took all 286 weeks through December 20, 2026, and computed, for every
pair of countries, how many titles their Top 10s share on average. Then
I asked the nearest-neighbour question: whose chart looks most like
yours?

Canada's answer is Iceland. America's answer is Canada. And not one
country on Earth has America as its nearest neighbour.

## Findings

**1. The twinship only runs one way.** Canada shares an average of 5.66
of 10 titles per list with Iceland, 5.54 with Australia, and 5.48 with
the United States, which puts America third for Canada. Flip it around
and Canada is America's closest chart by a wide margin, 5.48 against
4.83 for second-place Australia. Among all 4,278 country pairs, the
Canada-US pair ranks only 730th in similarity. The pairs at the top are
the ones you would guess once you see them: Austria-Germany at 8.98,
the Central American cluster around 8.8 to 9.0, UK-Ireland at 8.21,
Australia-New Zealand at 7.55. There are 22 mutual nearest-neighbour
pairs in the data. Canada and the US are not one of them, because
Canada points at Iceland. Exactly one country points at Canada, and it
is the United States. Zero countries point at the United States.

![Canada's nearest neighbours](charts/canada_nearest_neighbours.png)

**2. It is entirely a film story. On TV, the border barely exists.**
Canada and the US share 7.23 of 10 TV titles in a typical week, they
have the same #1 show 80% of weeks, and each is the other's nearest TV
neighbour. Films are a different country: 3.73 of 10 shared, same #1
only 54% of weeks, and America ranks 32nd among Canada's film-chart
partners, behind Iceland, Estonia, Malta, Sweden, Norway, Slovenia,
Lithuania and Finland. Canada is still America's closest film partner.
So the two countries watch the same television and different movies.

![Overlap over time](charts/ca_us_overlap_over_time.png)

**3. The mechanism is licensing geography, and you can measure it with
one variable: breadth.** For every title in every week, count how many
countries have it in their Top 10 at the same time. A global day-and-date
release charts in 40 to 90 countries. A territorial licensed library
title charts in one to five. The median title in America's film Top 10
has a breadth of 2. Fifty-eight percent of US film chart slots are
titles charting in five or fewer countries. Canada's median film
breadth is 14, in line with the UK at 13 and Australia at 17. Only
South Korea and Japan, with deep domestic film industries, run more
territorial film charts than the United States. America is the outlier
here, not Canada. Canada behaves like a normal English-language market
that mostly watches the global catalog. America has a second, private
catalog layered on top.

![Breadth scatter](charts/breadth_scatter.png)

**4. Global titles cross the border. Territorial titles do not.** When a
Canadian film chart title is also charting in 41 or more countries, it
is in the US Top 10 that same week 79% of the time. When it charts in
one or two countries, that falls to 4%. From the American side the
gradient is steeper: 94% for global titles, 3% for narrow ones. I
reweighted the TV overlap to the film breadth mix to see how much of
the TV-versus-film gap is just composition. It explains about 46% of
it. The rest is real too: at the same breadth, a TV title still crosses
the border more easily than a film, because TV on Netflix is mostly
originals released everywhere at once, while film is where the old
territorial rights map still lives. A logistic model on 8,304
title-weeks that charted in at least one of the two countries gets an
AUC of 0.94 from breadth, category and rank alone. For a #5-ranked film
charting nowhere else, the model puts the chance it also charts across
the border at 1.3%. At breadth 40, 55%.

![Conditional overlap](charts/conditional_overlap_by_breadth.png)

**5. The skewed titles are rights windows wearing a trench coat.** The
most Canadian-skewed title in five and a half years is WWE SmackDown:
59 weeks in Canada's Top 10, zero in America's, because Netflix holds
all Canadian WWE rights while SmackDown in the US sits on USA Network.
The two Grinch movies have 56 Canadian chart weeks between them against
3 American ones, every November and December. The American skew is a
kids' library: Ms. Rachel at 84 US weeks to 26 Canadian, CoComelon Lane
at 58 to 0, Sing 2 at 32 to 5, Shrek at 24 to 2, plus Suits at 29 to 0.
That is the Universal animation deal at work. Netflix has exclusive US
windows for Illumination and DreamWorks films, the exact franchises
that fill the American chart, and those windows do not run in Canada on
the same schedule. None of this is taste. Canadian kids do not dislike
Shrek. The catalogs are simply different products that happen to share
a logo.

![Title skew](charts/title_skew.png)

**6. Canada also watches more of the non-English world.** Among chart
slots whose language I could identify from Netflix's global lists,
11.3% of Canada's film slots and 11.4% of its TV slots are non-English
titles, against 6.6% and 8.9% for the US. Restricting to broad,
globally charting titles, where the language labels are most complete,
Canada still leads, 16.2% to 14.5% in film and 14.8% to 12.9% in TV.
That fits the Iceland result. Small, rich, English-fluent markets with
no deep domestic catalog of their own end up watching the world.
America, which exports the catalog, watches itself.

A clustering check keeps this honest. Ward clustering of the 93
countries on film-chart distance puts Canada and the US in the same
cluster, with Australia, New Zealand, the UK, Ireland, Iceland and the
Nordics. They are not alien to each other. Within that cluster, though,
Canada sits in the middle of the pack and America sits at the edge,
which is exactly what the nearest-neighbour asymmetry says.

## Why this surprised me

The consensus take is that Canada is culturally downstream of America,
a smaller copy. The chart data says the copying runs through a global
catalog that Canada shares with Iceland and Australia, while the
American chart is the idiosyncratic one, padded with a licensed kids'
library nobody else's chart has. If you ran a studio and used Canada as
a test market for US film demand, you would be testing on the wrong
country. For TV originals, you would be fine. Cultural proximity, it
turns out, is not symmetric, and the asymmetry has a price: it is the
value of America's territorial film windows.

## Method and caveats

Data is Netflix's own Top 10 files: the country file (532,660 rows, 94
countries, 286 weeks, 2021-07-04 to 2026-12-20) and the global file,
used only to label title language. Similarity is mean shared titles per
list, matching on show title plus season title. Partner rankings
require at least 200 shared weeks, which drops Russia (35 weeks before
Netflix exited in March 2022). The Iceland result survives a
rank-weighted cosine version of the similarity (America still second
overall, 27th in films) and holds in both halves of the period,
2021-2023 and 2024-2026.

Caveats worth naming. Top 10 lists are ranks, not hours, so this
measures what charts, not how much anyone watched. I cannot observe
catalog availability, only charting, so breadth mixes "not available
there" with "available but not popular there." The title examples and
the breadth gradient both point at availability as the main driver, but
the data alone cannot prove it for any single title. Language labels
cover 73% of Canadian and 83% of American film slots, so the
non-English shares are computed on the labelled subset. Netflix also
changed its ranking basis from hours viewed to views in June 2023,
which applies to all countries equally.

## Reproduce

```bash
python3 src/fetch_data.py      # downloads the two Netflix TSVs to data/raw/
python3 src/analysis.py        # writes data/*.csv and data/summary.json
python3 src/charts.py          # writes charts/*.png
python3 src/build_explorer.py  # writes explorer.html
```

`explorer.html` is a standalone page: pick any of the 93 countries and
see its ten closest chart neighbours overall, in films, and in TV.

## Files

- `src/` fetch, analysis, charts, explorer builder
- `data/summary.json` every headline number
- `data/ca_us_partners.csv` full partner rankings for Canada and the US
- `data/weekly_ca_us_overlap.csv` the 286-week overlap series
- `data/breadth_profile.csv` median breadth and narrow share, all countries
- `data/conditional_overlap.csv` border-crossing rates by breadth bin
- `data/title_skew.csv` weeks charted in Canada vs the US, every title
- `data/film_clusters.csv` Ward cluster assignment per country
- `charts/` the five figures above
