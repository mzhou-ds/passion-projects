# Married Before the Flight

**Build #101 · relationships · 2026-12-19 · Musing with Mike**

The standard statistic says Asian Americans mostly marry each other.
Pew put it at 29% of Asian newlyweds marrying someone of a different
race or ethnicity in 2015, and my own cut of the 2024 American
Community Survey says 77% of married people with an Asian first
ancestry have an Asian spouse, and 68% have a spouse of the exact
same ancestry. Chinese married to Chinese, Filipino to Filipino,
Indian to Indian.

That number is mostly an import. Four in ten of those same-ancestry
marriages were formed before the person ever entered the United
States. They were not produced by the American marriage market at
all. They arrived on the plane.

I am Canadian-born Chinese, and my partner is Indonesian, so we are
one of the couples the headline statistic cannot even see. A
Chinese-Indonesian couple counts as "same race" in the Pew framing
and disappears. That is what sent me into the microdata: what does
marrying out actually look like when you measure ancestry instead of
race, and when you split marriages by where they were formed?

## Why this would surprise someone who knows the field

Everyone who follows intermarriage research knows the generational
gradient. Foreign-born Asians marry in, US-born Asians marry out at
much higher rates, and women marry out more than men. Pew published
all of that years ago.

What I have not seen measured is the split inside "foreign-born."
The ACS asks both the year of your most recent marriage and the year
you came to live in the US. Put those two years next to each other
and the foreign-born population breaks into two completely different
marriage markets: people who married before entry, whose marriages
were formed in Dhaka or Guangzhou or Manila, and people who married
after entry, whose marriages were formed here. The first group is
87% same-ancestry. The second is 68%. The US-born are at 36%. The
headline 68% overall is an average of three markets that have almost
nothing to do with each other, and 40% of all the same-ancestry
marriages in the data belong to the first one.

Two more things fall out of that split. Endogamy among people who
married after arrival is set less by whether you immigrated than by
the age you landed: arrive by age 5 and you marry in at 39%, close
to the US-born rate; arrive at 22 to 29 and it is 77%. And the
pan-Asian marriage market, the Chinese-Vietnamese and Korean-Chinese
couples that race-based statistics file under "same race," turns out
to be mostly a second-generation, California phenomenon. It barely
exists in imported marriages (1.6% other-Asian spouse) and it is
13% of US-born marriages, 19% in California.

## What I built

1. **The couple file.** ACS 2024 1-year PUMS person records.
   Householder plus spouse (RELSHIPP 20 with 21 or 23), 684,566
   couples. Each married person becomes an ego row, weighted by
   PWGTP, so every share reads as a share of married people.
   Ethnicity is first reported ancestry (ANC1P), which separates
   Chinese, Filipino, Vietnamese, Korean, Indian and 12 other Asian
   ancestries that broad race lumps together.
2. **The segment split.** Foreign-born egos are split by marriage
   year (MARHYP) against year of entry (YOEP): married pre-entry vs
   married post-entry. US-born is the third segment.
3. **Destination tables.** For each segment, sex, ethnic group,
   marriage cohort, arrival-age band, years-in-US-before-marriage
   band and state: spouse is same ancestry, other Asian ancestry,
   white, or everyone else.
4. **Pan-Asian affinity.** Among US-born egos who married a
   different Asian ancestry, each pairing's lift against how
   available that group is in the married US-born Asian pool.
5. **Two logistic models** (weighted, IRLS, written by hand since
   statsmodels is not on this box): same-ancestry spouse among the
   US-born, and among the foreign-born who married after arrival.
6. **An explorer** (`explorer.html`): pick an ancestry, see its
   three marriage markets side by side.

## The findings

### 1. Forty percent of same-ancestry marriage was imported

![Segments](charts/chart1_segments.png)

Of married people reporting an Asian first ancestry, 31% are
foreign-born and married before entering the US, 50% are
foreign-born and married after entering, and 19% are US-born.
Same-ancestry rates: 87%, 68%, 36%. Because the first group is so
endogamous, it supplies 40% of all same-ancestry marriages despite
being 31% of married people. Drop the imported marriages and the
same-ancestry rate for marriages actually formed in the US is 59%,
not 68%. Drop to the US-born alone and it is 36%.

The Mexican-ancestry contrast shows this is not just an Asian story,
but the mix is different. Mexican same-ancestry rates by segment are
88% pre-entry, 75% post-entry, 54% US-born, and the US-born are 41%
of married Mexican-ancestry people against 19% for Asian ancestries.
Same mechanism, further along.

### 2. The age you land is the variable

![Arrival age](charts/chart2_arrival_age.png)

Among foreign-born people who married after arrival, same-ancestry
marriage runs 39% for those who arrived at age 0 to 5, 50% at 6 to
9, 63% at 10 to 12, 70% at 13 to 15, 74% at 18 to 21, and 77% at
22 to 29. Childhood arrivals look like the US-born (36%). Teenage
arrivals already look like adult immigrants. In the logistic model
for this group, arriving at 13 to 17 doubles the odds of a
same-ancestry spouse relative to arriving before 13 (odds ratio
2.05), holding sex, education, time in the US before marriage and
ethnic group fixed. Waiting also matters: marrying 10 or more years
after arrival cuts the odds to 0.57 of marrying sooner. In raw
terms, foreign-born people who married 20 or more years after entry
are at 47% same-ancestry, and 46% of them have a US-born spouse.

The one group that breaks the arrival-age pattern is women who
arrive at 30 or older: 48% same-ancestry, against 81% for men who
arrive at the same age. That gap is the marriage-migration channel
showing up in the data, and it shows up again below.

### 3. Every ethnic group has three marriage markets, and the ranking flips

![Groups](charts/chart3_groups.png)

Overall same-ancestry rates range from 86% (Bangladeshi) and 85%
(Asian Indian) down to 37% (Japanese) and 26% (Thai). But the
overall ranking mostly measures how recently a group immigrated and
how much of it arrived already married. Split by segment and the
spread compresses at the top and explodes at the bottom. Pre-entry,
almost everyone is between 77% and 92%. US-born, Asian Indians are
at 58% and Pakistanis at 62%, while Filipinos are at 29%, Japanese
at 31%, Chinese at 37% and Thai at 10%.

Thai is the extreme case in every segment, including pre-entry
(40%), which tells you the Thai married population in the US was
selected by marriage itself rather than arriving as couples.
Japanese is the opposite selection: 59% of married Japanese-ancestry
people are US-born, the highest share of any group here, which is
why the overall Japanese number looks so assimilated. It is a
composition effect wearing a culture costume.

### 4. Men who marry out marry Asian. Women who marry out marry white.

![US-born by sex](charts/chart4_usborn_sex.png)

US-born men: 41% same ancestry, 16% other Asian ancestry, 30% white
spouse. US-born women: 31% same, 11% other Asian, 41% white. Of the
out-marriages, 27% of men's are to another Asian ancestry against
16% of women's, while 60% of women's out-marriages are to a white
spouse against 50% of men's. The gender gap in intermarriage is
well known. The destination split is the part I had not seen: the
pan-Asian market is disproportionately where second-generation men
land.

The foreign-born version is sharper. Among people who married
within a year of entering the US, 28% of women have a US-born spouse
against 7% of men, and same-ancestry rates are 69% for women
against 87% for men. A meaningful slice of female immigration in
this data is marriage to someone already here. The male flow mostly
is not.

Education, by contrast, barely sorts destination. Among US-born
Asian-ancestry graduates, the spouse has a bachelor's degree or
more in 84% of same-ancestry marriages, 86% of other-Asian
marriages and 81% of marriages to a white spouse. The degree match
is nearly constant. Ethnicity is what varies, which is the opposite
of the usual assortative-mating story where education does the
sorting and ethnicity rides along.

### 5. Pan-Asian is a California market, and it has sub-markets

![Affinity](charts/chart5_affinity.png)

Among US-born married people, the other-Asian spouse share is 19%
in California and 16% in Texas, but 9% in New York and 10% in all
other states combined. California and New York have identical
same-ancestry rates (40%). The difference is entirely in where the
out-marriages go. A thick, diverse Asian population does not keep
people marrying inside their own ancestry. It gives them a second
market to marry into.

Inside that market, pairing is not random. Conditional on marrying a
different Asian ancestry, US-born Chinese pair with Vietnamese at
2.19 times availability and Koreans at 1.50. Koreans pair with
Chinese at 1.84 and Vietnamese at 1.60. Vietnamese pair with
Chinese at 1.81. Asian Indians pair with Filipinos at 1.42, which I
did not expect, and barely pair with Japanese (0.27). Japanese pair
with Chinese at 1.42 and almost never with Indians (0.10). There is
an East and Southeast Asian cluster, and Indians mostly sit outside
it. Small cells, so treat the exact lifts as exploratory. The
cluster shape is the finding.

Taiwanese is the coding footnote that proves the point about
measurement: 20% of foreign-born Taiwanese who married after entry,
and 31% of US-born Taiwanese, have an other-Asian spouse, the
highest rates here, because a Taiwanese person married to a Chinese
person crosses an ancestry code while sharing a language. Ancestry
codes have politics in them. Race codes just hide more.

### 6. The trend inside each segment is down, and the mix is moving too

![Cohort](charts/chart6_cohort.png)

By year of most recent marriage, US-born same-ancestry marriage
falls from 46% for 1970 to 1989 marriages to 31% for 2020 to 2024
marriages, while the other-Asian share rises from 9% to 15%.
Foreign-born post-entry marriages fall from 74% to 60% same-ancestry
over the same cohorts. People married in 2020 to 2024 overall are
at 53% same-ancestry and 65% Asian-race spouse.

So the headline number has two engines pushing it down. Each segment
is marrying in less than it used to, and the US-born segment, the
least endogamous one, is growing as a share of the married
population. Anyone forecasting Asian-American intermarriage off the
overall rate is averaging a stock of imported marriages from the
1990s with a flow of second-generation marriages from the 2020s.
Those are different objects.

## What this means if you build for this market

The dating and matchmaking industry segments Asian Americans as one
market with strong in-group preference. The data says the preference
is mostly a first-generation, pre-migration artifact. The
US-formed market, which is the only market a US dating product can
actually serve, is 59% same-ancestry and falling, 36% for the
US-born, with a pan-Asian second market that is thick in California
and thin almost everywhere else. A product built on ethnic filters
is built for the imported segment, which by definition met somewhere
else. The growth segment wants the opposite: cross-ancestry
discovery inside a shared second-generation experience, which is
exactly the couple the race-based statistic cannot see.

## Caveats

- Ancestry is self-reported first ancestry. US-born people who no
  longer report an Asian ancestry are invisible here, which biases
  US-born endogamy up, not down. Mixed-ancestry people who report a
  different first ancestry are also missed.
- MARHYP is the year of the most recent marriage. A remarriage after
  entry moves someone from the pre-entry segment to post-entry even
  if their first marriage was imported. Same-year marriage and entry
  (gap of 0) is counted as post-entry; some of those marriages were
  formed abroad in the entry year.
- This is a stock of currently married people in 2024, not a flow of
  new marriages. Divorce and mortality select who remains. Cohort
  comparisons inherit that selection, and recent cohorts mechanically
  contain fewer pre-entry marriages because there has been less time
  to immigrate after marrying, which is why I do not chart the
  pre-entry share by cohort.
- Couples are householder plus spouse only. Married people living in
  someone else's household, and unmarried partners, are excluded.
- Arrival age is approximated from current age and year of entry, so
  it is off by up to a year.
- Affinity lifts use married US-born people as the availability
  pool, which is a proxy for the dating pool, not the pool itself.
  Cross-ancestry cells for some groups are small.

## Reproduce

```
python3 src/fetch_data.py     # ACS 2024 PUMS person file, ~575 MB
python3 src/analyze.py        # tables in output/, charts in charts/
python3 src/make_explorer.py  # explorer.html
```

Sources are in `SOURCES.md`. Findings with exact numbers are in
`output/findings.json`.
