# The One-Way Valve

**Build #91 · culture · 2026-12-09**

Canada imports America's baby names. America does not import Canada's.
That is the finding. It took 34 years of birth records from both
countries to measure it, and the asymmetry is not small.

I grew up in Edmonton and live in San Francisco now. The two places
feel like they share one culture with different weather. Same shows,
same songs, same names at the playground. Noah, Liam, Olivia,
Charlotte. The top of both lists looks identical. So I expected the
name data to say Canada is just a smaller, slightly delayed America.

The top of the list does say that. The rest of the list says something
else.

## Why this would surprise someone who knows the field

People who study names know the two countries share a pool. What
nobody has measured is the flow. Treat every name as a product and ask
which side of the border it sells on. A name that is ten times more
popular per baby in Canada than in the US is a Canadian export that
failed. A name ten times more popular in the US is an American product
Canada declined. Count the babies on each side and the trade balance
is lopsided in a way the shared top-10 completely hides. Canada runs
a huge cultural trade surplus in names nobody south of the border
will ever hear, while happily importing the American mainstream.
The border is not a wall. It is a one-way valve.

## The headline findings

**1. One in ten Canadian babies gets a name America barely uses.
One in thirty American babies gets the reverse.**

In 2024, 9.7 percent of Canadian babies received a name at least ten
times more popular per baby in Canada than in the US. The reverse
figure for American babies was 3.3 percent. Push the threshold to
thirty times and it gets starker. 6.0 percent of Canadian babies,
against 0.75 percent of American babies. That is an eight-to-one
asymmetry. It is not new, either. In 1991 the ten-times figures were
12.4 percent against 3.7 percent. Canada has always had a private
name pool. America mostly has the shared one.

The most Canadian names of 2024 make the mechanism obvious. Arnaud:
273 babies in Canada, fewer than five recorded in the entire US.
Flavie, Ophelie, Raphaelle, Clemence, Laurence. Quebec is in there.
So is Punjab. Zorawar had 368 Canadian babies against 97 American
ones, in a country with an eleventh of the births. Rehmat, Asees and Jind
do the same work for girls. The most American names run the other
way. Ailany, Ximena, Jesus, Ezequiel, Jaziel. Spanish names that
Canada, with almost no Spanish-speaking population, simply does not
pick up. Each country has an immigrant name pool the other one lacks.
Canada's is bigger as a share of births, and Canada also has Quebec.

**2. Put Canada in the state rankings and it is not the 51st state.
It is an outlier with Massachusetts as its closest relative.**

I treated Canada as a 52nd place alongside the 50 states and DC,
turned each place into a vector of name shares, and measured cosine
distance between every pair. In 2024 Canada's nearest neighbour was
Massachusetts, at a distance of 0.093. The median state's nearest
neighbour sits at 0.036. Canada is about two and a half times farther
from its closest match than a typical state is from its own. Only
seven places were more isolated, and they are the usual suspects:
Hawaii, Wyoming, Vermont, Alaska, DC, Delaware and North Dakota.
Canada's next closest matches were Washington, Pennsylvania, Virginia
and Illinois. Not Minnesota, not Maine, not North Dakota. The border
states are not the name neighbours. California, where I live now,
ranked in the far half at 0.184.

The trend is the interesting part. In 1995 Canada was the second most
isolated place in North America. By 2024 it was eighth. Canada did
not move much. Its nearest-neighbour distance went from 0.102 to
0.093. The states moved. The median state's nearest-neighbour
distance nearly doubled, from 0.020 to 0.036. America is
fragmenting into regional name cultures faster than Canada is
drifting away from it.

**3. The shared pool moves in lockstep, and whoever loves a name
more adopts it first.**

For the 115 names that first cracked the top 100 in both countries
between 1995 and 2015, the median lag was zero years. Canada was
first 37 percent of the time, America 43 percent, same year 20
percent. There is no general Canadian delay. There is a taste effect.
Names Canada ended up loving more arrived in Canada about three
years early on average. Names America loved more arrived about four
years late. The correlation between lead time and relative taste was
-0.56.

Liam hit the Canadian top 100 in 1995 and the American one in 2006.
Charlotte did the same in 1997 against 2008. Clara, Alice, Sadie and
Annabelle all crossed early. Canada was running the vintage revival
a decade before Brooklyn did. The American-first list is a different
aesthetic. Ariana, Chase, Autumn, Elijah, Isaiah, Evelyn, Lillian.
Biblical and invented names start south and travel north. So Canada
is a leading indicator for one style of name and a lagging one for
another. If you are forecasting taste, the question is which taste.

**4. The two countries are not converging. They are not diverging
either. The similarity just sits there.**

Cosine similarity between the two name distributions was 0.902 in
1991 and 0.892 in 2024. The top-100 lists shared 72 names in 1991
and 72 names in 2024. Three decades of shared media, streaming and
social feeds moved the number by almost nothing. Underneath, both
countries diversified in parallel. The effective number of names in
2024 was 491 in Canada and 559 in the US. The top ten names took
8.2 percent of Canadian babies and 7.5 percent of American ones.
Canada is slightly more conformist at the top and slightly more
distinctive in the tail. Both things at once, because the tail is
Quebec and the immigrant pools.

A few smaller things worth knowing. Canadian girls still get the
French spelling. Names ending in -ie took 6.9 percent of Canadian
girls in 2024 against 5.4 percent in the US, while -y endings ran
8.5 against 11.1. The -son boys are an American export Canada only
half bought: 4.1 percent of American boys, 3.4 percent of Canadian
boys. Gender-neutral naming rose the same amount in both countries,
from about 4 percent of babies in 1991 to about 7 percent in 2024.
And Michael, my name, was number one in both countries in 1991. By
2024 it was 55th in Canada and 18th in the US. Canada let go of me
faster.

## What this means

If you sell anything to new parents, or name a product, a team or a
company for the North American market, Canada is not a test market
for America and America is not a test market for Canada. The shared
mainstream transfers instantly, in both directions, with no lag worth
planning around. The distinctive slice does not transfer at all. A
name, a brand or a reference that works because it reads French,
Punjabi or Muslim in Canada has no American demand behind it, and a
Spanish-language play has almost no Canadian one. The two countries
share a centre and keep separate edges. The centre is what you see
from the playground. The edges are where the actual difference lives,
and on the Canadian side the edges are three to eight times bigger.

## Data and method

Canada: Statistics Canada table 17-10-0147-01, first names at birth
by sex at birth, 1991 to 2024. United States: Social Security
Administration national and state baby-name files, same years, pulled
from a public mirror because ssa.gov blocks this machine. Both
sources suppress names given to fewer than five babies in a year, so
a count of zero here means fewer than five, not none. Names are
matched across the border on an accent-stripped key, so Edouard and
Édouard are one name. Catherine and Katherine stay separate, the way
both agencies count them. Ratio work adds a floor of 2.5 pseudo-babies
to each side so suppressed names are treated as unknown, not absent.
State distances use 1995, 2005, 2015 and 2024. Full details in
SOURCES.md.

One honest limit. Statistics Canada publishes this table for Canada
as a whole, not by province. So I can see Quebec in the national
numbers but I cannot split it out and prove how much of the asymmetry
is Quebec against how much is immigration. The name lists make both
visible. The exact split needs provincial data I do not have.

## Reproduce it

```
pip install -r requirements.txt
python3 src/fetch_data.py     # rebuild data/ from StatCan and SSA mirrors
python3 src/analyze.py        # writes output/, charts/, findings.txt
python3 src/make_explorer.py  # rebuilds explorer.html
```

`explorer.html` is a self-contained page for looking up any of 516
popular names and watching the two countries' shares move from 1991
to 2024. Try Charlotte, Liam, Mateo and Muhammad.

## Files

- `src/fetch_data.py`: downloads and trims the three source datasets
- `src/analyze.py`: every number in this README, plus the charts
- `src/make_explorer.py`: builds the interactive explorer
- `data/`: trimmed aggregates the analysis runs on
- `output/`: yearly metrics, distinctive-name tables, lead-lag table,
  place distances, isolation rankings
- `charts/`: the five figures
- `findings.txt`: the raw findings log the README was written from
