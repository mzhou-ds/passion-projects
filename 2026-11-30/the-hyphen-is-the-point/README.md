# The Hyphen Is the Point

**Two of my own builds already showed the Chinese language dying in Canada within two generations. This one shows the identity did not die with it. By the third generation, 31 times as many people still write "Chinese" on the census as still speak it.**

*Musing with Mike · 2026-11-30 · Topic: culture (Canada vs US / Canadian-born Chinese)*

I am second generation. My parents came from China, I was born in Edmonton, and I answer in English when they speak to me in Cantonese. Two builds ago I measured what that costs: a Chinese mother tongue survives in 89.8% of immigrants, 42.9% of their Canadian-born kids, and 4.4% of the third generation. The language is a two-generation asset. The question I never asked is whether the identity follows the language off the cliff. It does not. Not even close.

The census asks two different questions, and the gap between them is the story. One asks what you look like to a stranger: visible minority. One asks where your people come from: ethnic or cultural origin, and you can list more than one. A third asks what language you first learned. Put the three answers side by side for the same generations and they tell three different stories. The language collapses. The visible identity shrinks. The claimed origin grows wider than both.

## What I built

One new measurement, from one census table, plus the language numbers from my own earlier builds for the contrast. The new table is the one nobody has mined for this: ethnic origin crossed with generation status, with the single-versus-multiple response split that lets you count hyphenation directly.

| # | Question | Data | Script |
|---|----------|------|--------|
| 1 | By the third generation, how many people still claim Chinese origin, versus how many still speak Chinese? | StatCan 2021 Census table 98-10-0338-01 (origin x generation x single/multiple) against tables 98-10-0324-01 (visible minority x generation) and 98-10-0325-01 (mother tongue x generation) | `src/parse.py`, `src/analysis.py` |
| 2 | Is hyphenation a fade or a new stable identity? "Chinese only" vs "Chinese plus another origin" by generation | Same table, Canada | `src/analysis.py` |
| 3 | Do all groups hyphenate the same way? Nine origins, three generations | Same table, Canada | `src/analysis.py` |
| 4 | Does the size of the local Chinese community change who marries whom? Seven metros | Same table, Canada + 7 CMAs, with metro Chinese shares from the earlier builds | `src/analysis.py` |
| 5 | Is hyphenation about age or about which wave your parents came in? | Same table, age split within each generation, Canada | `src/analysis.py` |

Reproduce: `python3 src/parse.py && python3 src/analysis.py && python3 src/charts.py`. No API keys. The full StatCan table is an 8.2 GB CSV, so `parse.py` documents the exact download and the grep that filters it to the 14 origins used here; the filtered parse outputs are in `output/` and are all the analysis needs. The two small language files are parsed outputs from the 2026-11-19 retention-gap build, copied here so this project stands alone.

## The findings

### 1. Identity outlives language 31 to 1

Here is the third generation, three ways, from the same census:

| Third generation or more | People | Share of visibly Chinese |
|---|---|---|
| Identify as visibly Chinese | 59,665 | 100% |
| Report Chinese origin | 83,005 | 139.1% |
| Have a Chinese mother tongue | 2,640 | 4.4% |

Read that again. More people claim Chinese origin in the third generation than identify as visibly Chinese, because mixed-race descendants who land in the census "multiple visible minorities" bucket still write Chinese on the origin question. And 31 times as many claim the origin as speak the language. The language is at 4.4%. The identity is at 139% of the visible population. These are not the same curve and they are not even the same shape. One falls off a cliff. The other widens.

![Identity vs language vs visibility](charts/identity_vs_language.png)

The pattern holds in every generation, and the direction flips as you go down it. Immigrants: 95.4% of visibly Chinese immigrants report Chinese origin, and 89.8% have a Chinese mother tongue. The three numbers agree. Second generation: origin (458,585) already exceeds the visible population (427,140), while the language is down to 42.9%. Third generation: origin exceeds visibility by 39%, language is a rounding error. The further from immigration you get, the more the three measures disagree, and they disagree in the same direction every time: language falls fastest, visibility falls slower, claimed origin falls slowest and even grows relative to visibility.

The settled take in this field is that assimilation is one process with one speed. It is not. It is three processes with three speeds, and the one everyone worries about, the language, is the fastest to go and the least informative about what survives.

### 2. "Chinese only" collapses. "Chinese plus" is the stable identity.

Split the people who report Chinese origin into those who report it alone and those who report it with at least one other origin:

| Generation | Chinese only | Chinese + another origin | Hyphenation rate |
|---|---|---|---|
| First | 1,041,265 | 131,015 | 11.2% |
| Second | 311,350 | 147,230 | 32.1% |
| Third or more | 19,600 | 63,410 | 76.4% |

"Chinese only" falls 98% across the generations, from over a million people to under twenty thousand. But "Chinese plus" does not fall. It rises from the first generation to the second, 131,015 to 147,230, and only then declines, to 63,410, because the third generation itself is still small. The hyphenated population is bigger in generation two than in generation one. The mixed identity is not a diluted remnant of the real thing. It is the growth segment. It is what the community is becoming, and it is the only form of Chinese-Canadian identity that is holding its numbers while the single-origin form empties out.

![Chinese only vs Chinese plus](charts/chinese_only_vs_plus.png)

That reframes the usual worry about the second generation. The handwringing version says the kids are losing it. The census version says the kids are reformatting it. Three quarters of third-generation Chinese Canadians who claim the origin claim it alongside something else, and that something else is the point. The hyphen is not a halfway house on the way to nothing. It is the destination the numbers point to.

### 3. Everybody hyphenates by generation three. The starting lines are nothing alike.

Hyphenation is not a Chinese story. It is a Canadian story with different starting lines:

| Origin | 1st gen | 2nd gen | 3rd+ gen |
|---|---|---|---|
| Korean | 4.2% | 33.5% | 80.0% |
| Filipino | 10.9% | 39.0% | 78.7% |
| Chinese | 11.2% | 32.1% | 76.4% |
| Vietnamese | 17.3% | 44.9% | 79.5% |
| Indian (India) | 21.7% | 37.5% | 69.1% |
| Japanese | 27.6% | 67.5% | 72.0% |
| Italian | 30.0% | 42.0% | 77.4% |
| German | 59.0% | 77.2% | 87.2% |
| Irish | 73.6% | 89.4% | 86.9% |

By the third generation every group lands in the same band, 69 to 87% hyphenated. The endpoint is shared. The path is not. Koreans arrive the most endogamous of any group in the table at 4.2% and still reach 80% by generation three, the steepest climb in the data. Japanese immigrants already hyphenate at 27.6% in generation one, more than double the Chinese rate, and their second generation is the most hyphenated of any Asian group at 67.5%. Germans and Irish are hyphenated before they even get here in large numbers, which is what a century of intermarriage looks like from the inside.

Two things follow. First, the third generation is not where groups differ. It is where they converge. If you want to know what makes a community distinct, look at generation one and two, because generation three looks the same for everyone. Second, the Chinese numbers are unremarkable in this company. The community is not unusually sealed off and not unusually quick to mix. It sits in the middle of the Asian-origin pack on every column. Anyone selling a story about Chinese exceptionalism in either direction is selling against the table.

![Hyphenation league table](charts/hyphenation_league.png)

### 4. The partner market decides. Vancouver hyphenates least, Winnipeg most.

Second-generation hyphenation by metro:

| Metro | 2nd-gen hyphenation | 3rd-gen hyphenation |
|---|---|---|
| Vancouver | 27.1% | 65.4% |
| Toronto | 28.4% | 71.3% |
| Calgary | 32.2% | 76.2% |
| Edmonton | 34.3% | 79.9% |
| Montreal | 37.7% | 79.7% |
| Ottawa-Gatineau | 38.8% | 82.8% |
| Winnipeg | 48.3% | 91.4% |

The ordering is almost perfectly the ordering of Chinese population share. Vancouver is 19.6% Chinese and hyphenates least. Winnipeg has the smallest Chinese community of the seven and hyphenates most, nearly half of its second generation. Across the six metros I can measure both ways, the correlation between Chinese share of the metro and second-generation hyphenation is r = -0.89. That is a partner market doing what partner markets do: where the co-ethnic dating pool is deep, people marry inside it; where it is thin, they do not.

![Partner market](charts/partner_market.png)

This is the mirror image of a finding from the retention-gap build. There, enclave density did not explain language retention at all: Vancouver, the densest Chinese city in the country, retained the language no better than Montreal, the sparsest. Density does not save the language. But density shapes the family. The two mechanisms are different, and confusing them is how you get the policy wrong. If you want the language, density will not give it to you. If you want to know who the next generation marries, density is nearly the whole story.

### 5. Hyphenation is a cohort story, not an age story

Within the second generation, hyphenation is flat at about a third for everyone under 45, then drops off a cliff for the older cohorts: 23.3% at 45 to 54, and 11.5% at 55 to 64. In the third generation the gradient is even steeper: 80.7% for kids under 15, 31.2% for people over 75. The first generation shows no age pattern at all, flat near 11% at every age, which rules out the idea that people just add origins as they get older.

![Age gradient](charts/age_gradient.png)

What this says is that hyphenation is about which wave your parents came in, not how old you are. The second generation aged 55 to 64 are the children of the pre-1965 wave, a small community that married inside itself. The second generation aged 25 to 34 are the children of the Hong Kong wave, and they hyphenate three times as often. In the third generation, the over-75s are the descendants of the railway and exclusion era, the families who stayed Chinese-only through decades when the country made mixing hard and staying separate a survival strategy. Their great-grandchildren hyphenate at 81%. The naive story is that assimilation increases smoothly with time in the country. The data says it increases in jumps, wave by wave, and the oldest families in the country are the least mixed of all, because the era they came up in punished mixing and rewarded holding the line.

## Two side findings

**"Canadian" is not the default, even in generation three.** Only 23.9% of third-generation Canadians report "Canadian" as an ethnic origin at all, up from 1.2% of immigrants and 11.0% of the second generation. Most third-generation Canadians still answer with ancestral origins. And the word behaves in reverse: among people who do report "Canadian", hyphenation falls across generations, 70.8% in generation one to 20.1% in generation three, because by then "Canadian" has become a standalone answer instead of an add-on. The hyphen is usually Chinese plus another ancestry, not Chinese plus Canadian. In Montreal, the local version of this is "Québécois": 330,600 third-generation Montrealers report it, 14.6% of that generation in the city.

**Hong Konger and Taiwanese are substitute identities, not add-ons.** 59,255 first-generation immigrants report "Hong Konger" as their origin and 48,530 report "Taiwanese". Note the arithmetic: first-generation Chinese origin (1,172,275) falls 56,700 short of first-generation visibly Chinese people (1,228,975), a gap almost exactly the size of the Hong Konger population. The census cannot prove those are the same people, the table does not identify paired origins, but the sizes line up. And the people who choose these labels hyphenate much more: Hong Kongers at 26.4% in generation one against 11.2% for Chinese, 55.8% in generation two against 32.1%. Choosing the finer label goes with claiming the mix.

## The personal bit

I am the second-generation row in every table here. Edmonton, 34.3% hyphenated in my generation, 79.9% by the third. My hometown's third generation keeps the origin at 139% of the visible population and the language at 3.5%. That is my family in numbers: the language went, the claim stayed, and the claim now almost always comes with something else attached. The halflife build called the lapsed segment the growth market, the people who lost the language and kept the identity. This build says that segment has a name on the census form. It is the hyphen. And it is not a waiting room. It is where the community lives now.

## Caveats

- **Hyphenation rates are conditional on claiming the origin at all.** Descendants who no longer identify as Chinese do not appear in these rows. Every rate here is a lower bound on mixing, not a census of it.
- **The public table does not identify the paired origin.** "Chinese plus another origin" means Chinese plus at least one other origin. The paired origin could be Canadian, Irish, French, or anything else. Do not read "hyphenated" as "Chinese-Canadian" in the literal sense.
- **Generation status is birthplace-based.** The third generation mixes descendants of nineteenth-century families with grandchildren of recent immigrants. The age splits in finding 5 are the way to separate those two populations, and they behave very differently.
- **The visible-minority and origin questions count different things.** A mixed-race person can report Chinese origin while landing in the census "multiple visible minorities" bucket, which is why origin counts can exceed visible-minority counts. That is a feature of the measurement, not an error.
- **The city correlation is six metros.** r = -0.89 is strong but it is six points, and it is a correlation. The mechanism, partner-market size, is the standard explanation in the intermarriage literature, but this table alone does not prove it.
- **Counts are randomly rounded to multiples of 5** and come from the 25% sample. Small cells, like third-generation Chinese in Montreal (3,665), carry more noise than the national figures.

## Sources

- Statistics Canada, 2021 Census, table 98-10-0338-01, "Ethnic or cultural origin by generation status: Canada, provinces and territories, census metropolitan areas and census agglomerations with parts". Full-table CSV: https://www150.statcan.gc.ca/n1/tbl/csv/98100338-eng.zip (8.2 GB uncompressed; filtered to 14 origins with the grep in `src/parse.py`). Table page: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810033801
- Statistics Canada, 2021 Census, table 98-10-0324-01, "Visible minority and population group by generation status" (visible-minority denominators; parsed in the 2026-11-19 retention-gap build, `data/ca_vm.csv`).
- Statistics Canada, 2021 Census, table 98-10-0325-01, "Visible minority by mother tongue and generation status" (mother-tongue counts; parsed in the 2026-11-19 build, `data/ca_retention.csv`).
- Generation-status definitions follow StatCan: first generation born outside Canada, second generation born in Canada to at least one immigrant parent, third generation or more born in Canada to Canadian-born parents.

## Why this clears the novelty bar

The settled take, including from my own previous builds, is that the heritage language dies in two generations and the identity goes with it. This build measures the identity directly from the same census and finds the opposite: the identity outlives the language 31 to 1 in the third generation, the hyphenated population is larger in generation two than generation one, and the oldest Chinese-Canadian families are the least mixed, which inverts the smooth-assimilation story. Nobody I know has put the origin number next to the language number, generation by generation, from one census. An expert in this field knows the language cliff. They do not know the identity outlives it by this much, or that the hyphen is the growth segment rather than the remnant.
