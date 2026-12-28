# Build #110: America's Friendship Capital Is Phoenix

**Topic:** relationships · **Date:** 2026-12-28 · Musing with Mike

Ask someone where America's friends live and they will say New York, or Los
Angeles, or maybe Chicago. The data says Phoenix.

Meta publishes the Social Connectedness Index, which measures, for every pair
of US counties, the relative probability that a random resident of one and a
random resident of the other are Facebook friends. I took the full county file
(3,144 counties in the 50 states and DC, 9.7 million directed pairs), turned
it into friendship shares using Census population estimates, and asked four
questions nobody seems to have put numbers on: which county is America's
friendship hub, how much does a state line tax a friendship, which places
import their friends from far away, and what does the map of friendship
regions actually look like. Then, because I grew up in Edmonton, I priced the
Canada border too.

## Why this would surprise someone who knows the field

The SCI is a workhorse covariate. Economists use it to predict trade,
migration, COVID spread and patent citations. But it is almost always used as
an input, not read as a map of American social life in its own right. The
hub ranking is the measurement I could not find anywhere: for each county,
rank where its friends live, then count how often each destination shows up.
The winner is not the biggest county (Los Angeles, 9.8M people) or the
densest social market (New York). It is Maricopa County, Arizona, with half
of LA's population. The mechanism is the interesting part. Phoenix does not
win on depth, it wins on breadth: it is the default long-distance friend of
the rural Mountain West, the place everyone's cousin, parent or snowbird
neighbour moved to. That is a different kind of capital than a media capital
or a finance capital, and it is invisible if you only count total friendships.

## Findings

**1. Phoenix is in the top 10 friend destinations of 495 counties, and the
top 20 of 1,434 (46% of all counties).** Los Angeles is second at 404 and
1,126, then Harris County (Houston) at 326, Cook County (Chicago) at 266.
Maricopa does this with 4.7M people against LA's 9.8M. New York barely
registers as a county-level hub at all: at least one of the five boroughs
makes the top 10 for only 87 counties, partly because the boroughs split
each other's vote, and partly because New York's friendships are deep and
local rather than broad. Houston is the depth champion, top-5 for 146
counties against Maricopa's 126. Phoenix wins the long tail. Its top-10
counties are concentrated exactly where you would expect once you see it:
Colorado (49 counties), Montana (44), North Dakota (37), Idaho (33), New
Mexico (32), Washington (29), Utah (25), Wyoming and Alaska (22 each).
Those 495 counties hold 91M people. Maricopa's own friendships tell the same
story from the other side: only 44% of its residents' friends live in
Arizona, 46% live more than 500 miles away, and its median friend is 336
miles away. It grew 5.6% from 2020 to 2024 with net migration of 4.3% of its
2020 population. Places that import adults import their friendships too.

![Hub breadth](charts/hub_breadth.png)

**2. The median American Facebook friend lives 22 miles away, and the 90th
percentile lives 1,017 miles away.** Friendship in America is bimodal.
45.8% of all friendship mass sits inside the same county and 69.0% inside
the same state, but 10.3% crosses more than 1,000 miles. The decay curve is
brutal at first and then flat: the median county pair 10 to 25 miles apart
has an SCI of 3.94 million, the median pair 100 to 150 miles apart is at
35,800, and beyond 1,000 miles the median floors out around 1,550 and stays
there. Past a certain distance, farther does not mean less likely. It means
you are in the long-distance regime, where friendships are fossils of moves,
school, the military and family, not of proximity.

**3. A state line taxes friendship like extra distance, and the tax grows
with range.** Comparing county pairs at the same distance, same-state pairs
are 2.61 times as likely to be friends at 5 to 50 miles, 3.13 times at 50
to 100, 4.51 times at 100 to 200, and 7.76 times at 400 to 1,000 miles. At
neighbour scale the distance elasticity of friendship is -2.28, so crossing
a state line costs about as much as making the trip 60% longer. The
long-range number needs care, since the only states with 400-plus-mile
internal pairs are California, Texas, Florida and New York, but the
neighbour-scale 2.6x is clean: two counties 30 miles apart are far less
connected if a state border runs between them. Shared schools, sports teams,
media markets and licence plates are doing real work.

![Decay and border tax](charts/decay_and_border_tax.png)

**4. San Francisco's median friend lives 406 miles away. Chicago's lives 23
miles away.** Only 14.0% of San Franciscans' Facebook friends live in San
Francisco County, and 44.1% live more than 500 miles away. In Cook County,
46.8% of friends are in-county. Denver is even more imported than SF, with a
median friend 646 miles away and 56.5% of friends beyond 500 miles.
Manhattan is the extreme of small-county geometry at 10.2% in-county. I
modelled each county's share of friends beyond 500 miles on geography (what
share of Americans live that far away to begin with), population, density,
income, education, rurality, age structure, recent growth and international
migration. Geography, age and income carry the model (R2 of 0.66 across
1,810 counties over 20,000 people), and the residuals read like a typology
of adult-importing places. Ski towns: Summit County, Colorado (Breckenridge)
has 70.0% of friends beyond 500 miles against a model prediction of 30.8%,
then Teton County, Wyoming (Jackson), Eagle County (Vail) and Routt County
(Steamboat). Military bases: Geary County, Kansas (Fort Riley), Pulaski
County, Missouri (Fort Leonard Wood), El Paso County, Colorado (Fort
Carson), Onslow County, North Carolina (Camp Lejeune). Oil: Williams
County, North Dakota. Retirement and second homes: Monroe County, Florida
(the Keys), Gallatin County, Montana (Bozeman). The other tail is rooted
America: Adams County, Mississippi, Webb County, Texas (Laredo), Ascension
Parish, Louisiana, and a block of Massachusetts counties, plus Santa Clara
County, whose tech workforce turns out to keep its friends closer than the
model expects.

![Radius map](charts/radius_map.png)
![Radius model](charts/radius_model.png)

**5. America has 138 friendship regions, and they mostly respect state
lines until they don't.** I ran Louvain community detection on the county
friendship graph, weighting edges by total friendship mass. The largest
region, 38.5M people, is Southern California plus Arizona, Nevada and
Hawaii. Phoenix and Las Vegas are socially in LA's region. Northern
California is its own region of 13.5M anchored by Santa Clara County, so
California splits in two. Texas splits into a Houston-anchored south (17.9M)
and a Dallas-anchored north (12.3M). Florida splits at least three ways
(Miami, Orlando, Tampa, plus Jacksonville, Pensacola and Tallahassee
regions). Michigan is one whole region unto itself, which matches the state
table: 70.7% of Michiganders' friends live in Michigan, the highest of any
state, ahead of Ohio (69.2%) and Louisiana (69.0%). At the other end, only
37.0% of Nevadans' friends live in Nevada and 18.8% live in California
alone. Colorado keeps just 44.2% of its friendships in-state. Overall, 85.6%
of Americans live in the modal state of their friendship region, so states
are real social containers. They are just not the only ones, and the
exceptions are where the money and the moving trucks are.

![Friendship regions](charts/friendship_regions_map.png)
![State insularity](charts/state_insularity.png)

**6. The Canada border is a different species of tax.** At province-state
scale, an Albertan is about 16 times as likely to be Facebook friends with a
British Columbian (SCI 40,318) as with a Montanan (2,545), even though
Montana is the one Alberta actually borders to the south. Alberta to
Saskatchewan is 64,298, 25 times the Montana number. BC to Washington is
3,004 against BC to Alberta at 40,318. Ontario to New York is 1,545, lower
than Ontario to Manitoba at 10,599, and Quebec to Vermont is 1,351. New
Brunswick to Maine, 8,552, is the strongest adjacent cross-border pair in
the data, and it is still 15 times weaker than New Brunswick to Nova Scotia
at 131,282. At country scale the same pattern holds: the US-Canada SCI is
14,761, below US-Mexico at 18,783, and both are rounding errors next to
US-internal at 279,241. The strongest US country ties are not with the big
neighbours at all. They are with Micronesia, Jamaica, the Bahamas, Grenada
and Honduras. That is diaspora and military history, not geography. The
longest strong corridors inside the US say the same thing. The strongest
pair over 750 miles between large counties is San Francisco to New York.
Second is Cumberland County, North Carolina (Fort Liberty) to Bell County,
Texas (Fort Cavazos). Relative to other pairs at the same distance, the
most over-connected long pair in America is Nevada County, California to
Hawaii County, at 32 times the distance median. That is the hippie corridor,
measured. Gallatin County, Montana to Chittenden County, Vermont (Bozeman
to Burlington) runs at 21 times.

![Canada border tax](charts/canada_border_tax.png)

## What I built

1. **The friendship matrix.** SCI county pairs from Meta via the
   Humanitarian Data Exchange, merged with Census Gazetteer centroids and
   2024 county population estimates. Friendship shares are
   SCI_ij x pop_j, normalised by row, which recovers the share of county
   i's friends living in county j under the assumption that Facebook users
   are proportional to population. 25 tiny counties are suppressed in the
   source file (all-zero rows) and excluded from county rankings, leaving
   3,119 counties.
2. **Hub breadth and depth.** For each county, rank friend destinations by
   share, then count top-1/5/10/20 appearances for every destination.
3. **Distance decay and the border tax.** Median SCI by distance band, plus
   log-SCI regressions with distance-bin fixed effects and a same-state
   indicator, run separately by distance band, and log-log elasticity fits.
4. **The radius model.** OLS of the share of friends beyond 500 miles on
   geographic opportunity and County Health Rankings demographics, with
   residuals used as the typology. Counties over 20,000 people, Alaska and
   Hawaii excluded from the model only.
5. **Friendship regions.** Louvain community detection (implemented in
   `src/analysis.py`, resolution 0.1, seed fixed) on each county's 15
   strongest friendship-mass edges.
6. **Canada.** GADM level-1 SCI pairs for provinces and states, plus the
   country-level file. SCI scales differ between files, so Canada numbers
   are only compared within the GADM1 file.
7. **Explorer.** `explorer.html` lets you look up any county's local share,
   median friend distance, region anchor and top friend destinations.

## Caveats

Facebook friends are not all friends. The platform skews older than the
population now, and friendship there is a stock accumulated over a lifetime,
which is exactly why it works as a migration fossil and also why it lags
current social life. I use population as a proxy for Facebook users by
county, so places with unusual platform penetration will be somewhat
misweighted. Distances are county centroid to centroid, which understates
spread inside huge western counties. County size itself is an artifact
machine: Los Angeles County contains 9.8M people, Manhattan is one of five
boroughs, and hub counts reward big single counties. The breadth result
survives that, since Maricopa beats counties twice its size, but the exact
ranking below it should be read with county geometry in mind. Connecticut's
new planning-region counties do not match the older GeoJSON shapes, so
Connecticut is blank on the maps. The border-tax regressions are descriptive,
not causal. State lines bundle schools, media, sports and moving costs
together, and I cannot separate them here.

## Reproduce

```bash
pip install -r requirements.txt
python3 src/fetch_data.py      # ~500MB of raw downloads into data/raw/
python3 src/analysis.py        # writes data/*.csv and data/summary.json
python3 src/charts.py          # writes charts/*.png
python3 src/build_explorer.py  # writes explorer.html
```

Derived data in `data/`: `county_stats.csv` (every county's friendship
geography), `hubs.csv`, `state_stats.csv`, `friendship_regions.csv`,
`long_corridors.csv`, `distance_decay.csv`, `top_destinations.json`,
`summary.json` (every headline number). Sources in `SOURCES.md`.
