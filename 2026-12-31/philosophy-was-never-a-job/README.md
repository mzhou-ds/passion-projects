# Philosophy Was Never a Job

**Among notable philosophers born after 1700, 98% had a second trade. The pure philosopher died with antiquity, and fame has always been paid out through some other job, usually far from home.**

*Musing with Mike · 2026-12-31 · Topic: philosophy · Build #113*

We picture the philosopher as a professional identity. A chair, a department, a life spent on arguments. That picture is about a century old, and even now it describes the obscure end of the field. I pulled every person Wikidata tags as a philosopher, 49,542 of them across 2,600 years, with every other occupation recorded for each, plus birth and death places. Then I asked a career question instead of an ideas question. What paid for this life, and what did the famous ones do differently?

## Why this would surprise someone who knows the field

Everyone knows Spinoza ground lenses and Mill worked for the East India Company. Those read as charming exceptions. Nobody had measured the base rate. The base rate says the exceptions are the rule, and it is not close. In the 400s BCE, about half of notable philosophers were only philosophers. By the 1700s that share is 1.2%. It never comes back. Even in the 1900s, when universities finally salaried the job, only 1.7% of notable philosophers carry no other occupation. The 26% of all recorded 1900s philosophers who are "only philosophers" are almost entirely people nobody has heard of, median one language edition. Professional purity and obscurity are the same population.

The second surprise is which second trades pay. In a fame model over 14,608 deceased philosophers, economist, politician, mathematician, and writer are the big positive tags. University teacher, the one trade that is literally the modern philosophy job, is worth almost nothing. The lecture hall is where philosophy gets housed. It is not where philosophers get famous.

## The data

Wikidata Query Service, pulled 2026-12-31 with `src/fetch.py`. Every entity with occupation philosopher (Q4964182): 49,542 people, 43,758 with a known birth year, 15,020 deceased with coordinates for both birthplace and deathplace. Occupation pairs: 143k rows. Fame is the sitelink count, the number of Wikipedia language editions carrying the person. It measures global encyclopedic footprint, not quality and not citations. "Notable" means 10 or more editions, which keeps the analysis on people the record describes in some detail and blunts the bias where famous people simply get more tags. Distance is birthplace to deathplace, a crude mobility proxy, chosen because historical country borders make "died abroad" meaningless for half the panel.

## Finding 1: the pure philosopher is an ancient species

![Only philosopher share by century](charts/only_philosopher.png)

Among notable philosophers, the only-philosopher share runs 49% in the 400s BCE, about 34% in the 500s BCE, then slides through late antiquity and collapses in the medieval centuries to under 7%. From the 1700s onward it sits at 1 to 3% and stays there. Of 3,493 notable philosophers born in 1700 or later, 98.1% have at least one other recorded occupation.

Aristotle is the exception that proves the shape. He is the number two philosopher on earth by language editions, 321, and the only name in the top 15 with no second trade at all. Plato is tagged poet and writer. Socrates is tagged teacher and writer, which is funny for a man who wrote nothing. Confucius is teacher and writer. Newton, fifth on the list, is a mathematician who also did philosophy. Einstein is first, with thirteen other occupations including patent examiner. The top of the philosopher ranking is not a list of philosophers. It is a list of polymaths the tag attached itself to.

## Finding 2: every era paid through a different trade

![Day jobs by era](charts/day_jobs.png)

Share of notable philosophers in each era holding each trade:

| Trade | Ancient | Medieval | Early modern | 1800s | 1900s+ |
|---|---|---|---|---|---|
| University teacher | 0% | 10% | 27% | 39% | 57% |
| Writer | 37% | 51% | 60% | 53% | 45% |
| Theologian | 5% | 31% | 22% | 8% | 8% |
| Politician | 14% | 10% | 18% | 24% | 15% |
| Mathematician | 12% | 12% | 16% | 8% | 6% |
| Poet | 12% | 28% | 22% | 18% | 9% |
| Journalist | 0% | 0% | 4% | 17% | 12% |
| Physician | 3% | 11% | 11% | 5% | 2% |

The church paid the medieval centuries, peaking at 31% theologians. Print paid the early moderns, 60% writers. Politics peaked in the 1800s at 24%, the century of Mill, Marx, and the philosopher-statesman. The university only becomes the majority payer in the 1900s, and even then writer still holds 45%. There is no era where philosophy pays for itself. There are only eras where a different institution rents the philosopher.

## Finding 3: in every era, the famous died farther from home

![Mobility by era](charts/mobility.png)

28% of deceased philosophers died more than 500 km from their birthplace. Split each era at the top decile of fame and the gap shows up everywhere. Pre-1700, 38% of the famous died 500+ km from home versus 18% of the rest. In the 1850 to 1949 cohort, the famous median death distance is 524 km against 255 km. Even the 1950+ cohort, small and mostly early deaths, shows 51% versus 27%. Plato and Luther both died in their birthplace, distance zero, and both are top-15 names, so staying home is not disqualifying. It is just not the way to bet. Ideas travel in bodies, and the bodies that moved carried theirs into bigger markets.

## Finding 4: power and print out-earn the lecture hall

![Fame model](charts/fame_model.png)

OLS on log language editions, 14,608 deceased philosophers born before 1950, controlling for birth century, number of occupations, gender, and distance moved. R² = 0.36. Coefficients read as approximate percent differences in editions.

Economist is the richest tag at +0.58, roughly 79% more editions. Politician +0.47, mathematician +0.43, writer +0.43, sociologist +0.38, poet +0.30. University teacher is +0.05, statistically real and practically nothing. Schoolteacher is −0.45, theologian −0.22, jurist −0.21. Each additional occupation adds +0.17, and log distance moved adds +0.056 per log km, so moving ten times farther is worth about 14% more editions on its own. The female coefficient is +0.32, which is a selection effect, not a premium. Women are 1.9% of recorded 1700s philosophers, 4.1% of the 1800s, 17% of the 1900s, and the ones who cleared the recording bar in earlier centuries were disproportionately major figures.

Read the model as a distribution story. The tags that pay are the ones with an audience or a lever: markets, the state, print. The tags that do not pay are the ones that serve a local institution: the school, the parish, the court. The university sits in between, housing the field without amplifying it.

## What this means if you make things

The portfolio career is not a gig-economy invention. It is the 2,600-year norm for people whose product is ideas, and the salaried single-identity version is a recent, fame-poor anomaly. The historical pattern for an idea person is a paying trade with distribution, plus relocation toward bigger markets, plus the ideas riding along. That is also, not coincidentally, the creator economy's shape. The Daily Stoic is a media business. Philosophy YouTube is a media business. The chair was the anomaly. The side hustle was the tradition.

## Caveats

Wikidata tags are not a census. Famous people get more occupation tags, which inflates both the second-trade share at the top and the n-occupations coefficient. The notable stratum and the within-era comparisons blunt this, they do not erase it. Sitelinks count bot-written Wikipedias alongside real ones, so the fame measure is footprint, not readership. Deathplace is a mobility proxy, not a career history. Ancient survivorship cuts the other way. We remember ancient philosophers as philosophers because that is why they were copied. Occupation labels are anachronistic by construction. Plato the "writer" and the Buddha the "psychologist" are Wikidata's vocabulary, not theirs.

## Reproduce

```
pip install -r requirements.txt
python src/fetch.py    # SPARQL pulls into data/raw/ (gitignored, ~24 MB)
python src/analyze.py  # panel, charts, results.json
```

Derived tables are committed under `data/`, headline numbers in `results.json`.
