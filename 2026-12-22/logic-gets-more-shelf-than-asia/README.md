# Logic Gets More Shelf Than Asia

**The Stanford Encyclopedia of Philosophy has 1,877 entries and about 30 million words. Chinese, Indian, Buddhist, Hindu, Jain, Japanese and Korean philosophy together get 74 entries and 4.0% of the words. Logic and formal methods alone get 82 entries and 1.45 million words, about 22% more shelf than all of that Asia combined. And the gap is not entry size. Once a topic gets in, it gets a normal entry. The gap is admission: how many topics get in, and how long they wait. Half of all entries arrived by 2007. Half of Chinese philosophy arrived after 2015.**

*Musing with Mike · 2026-12-22 · Topic: philosophy · Build #104*

## Why this would surprise someone who knows the field

Everyone who uses the SEP knows it leans analytic and Western. That part is not news. What nobody had done, as far as I can tell, is count the whole thing: every entry, when it first appeared, how many words it gets, who wrote it, when it was last touched, and which assigned entries still do not exist.

The counts turn a vibe into a mechanism. The encyclopedia is not shortchanging Eastern entries once they exist. Median entry length is about 15,700 words overall and about 15,700 for the East. A regression of log words on arrival year, author count and an East indicator puts the East coefficient at 0.007, which is nothing. The shortchanging happens earlier, at the door. Fewer Eastern topics are admitted, they are admitted later, and some famous ones never get in at all. Sun Tzu has no entry. Neither do Han Feizi, Dogen, Fanon, Appiah, Wiredu or Ubuntu. Freud, atheism, capital punishment, care ethics and Martin Luther King Jr. are assigned and still unwritten.

That is a marketplace story, not a philosophy story. Shelf space is allocated by an editorial network, supply is one expert at a time, and the catalog you see is the history of who got commissioned. If you run a platform, you already know this failure mode. The catalog looks neutral. The admission queue is not.

## What I built

A census of the SEP from three public pages, plus a mirror for word counts. I did not crawl entry pages. SEP robots.txt asks for a 5 second crawl delay, and 1,877 entries at that pace is not a research method, it is a denial of service with extra steps.

| Piece | Source |
|---|---|
| Every entry, title, date topic first appeared | SEP chronological list (`published.html`) |
| Author byline per entry | SEP table of contents (`contents.html`) |
| Assigned but unwritten entries | SEP projected table of contents |
| Word count, current version date, last revision | Hugging Face mirror of SEP PDF extracts, 1,818 of 1,877 entries matched |
| Public demand for a 34 name roster | Wikimedia pageviews API, human views, Dec 2025 to Nov 2026 |

Categories come from keyword rules on slug and title. The rules are printed in full in `src/02_analysis.py` so anyone can audit them. They are narrow on purpose, so tradition counts are a lower bound. Categories overlap. An entry can be both Chinese and Ethics. Shares are of the whole encyclopedia.

Word counts from the mirror run about 3% over live pages in a 14 entry spot check, with a few wild outliers from PDF extraction. Totals cap each entry at 45,000 words. Medians do not care either way.

| # | Question | Method | Script |
|---|---|---|---|
| 1 | Who gets shelf space? | Category word and entry shares | `src/02_analysis.py` |
| 2 | How long did the canon wait? | Years from Sep 1995 founding to first entry, 46 flagship names | `src/02_analysis.py` |
| 3 | Is the gap size or admission? | Median words by category, OLS on log words | `src/02_analysis.py` |
| 4 | What is missing? | Contents census plus projected contents parse | `src/01_fetch.py` |
| 5 | Does demand predict shelf? | Spearman, pageviews vs entry words | `src/02_analysis.py` |
| 6 | How stale is the map? | Years since last substantive revision | `src/02_analysis.py` |
| 7 | Who writes it? | Author counts from contents bylines | `src/02_analysis.py` |

## Findings

### 1. Logic outweighs Asia

| Category | Entries | Word share | Median arrival |
|---|---:|---:|---:|
| Science | 122 | 6.8% | 2007 |
| Ethics | 114 | 6.0% | 2008 |
| Logic / formal | 82 | 4.8% | 2007 |
| Epistemology | 70 | 4.1% | 2006 |
| East combined | 74 | 4.0% | 2012 |
| Political | 60 | 3.3% | 2007 |
| Ancient Greek / Roman | 55 | 2.9% | 2005 |
| Chinese | 35 | 2.0% | 2015 |
| Islamic / Arabic | 40 | 2.0% | 2015 |
| Indian / Buddhist / Hindu / Jain | 32 | 1.6% | 2011 |
| Japanese / Korean | 13 | 0.7% | 2007 |
| Latin American | 14 | 0.7% | 2017 |
| Jewish | 13 | 0.6% | 2005 |
| African / Africana | 8 | 0.4% | 2010 |

Full table in `data/category_summary.csv`. The East total is not a rounding error away from parity. It would need to more than double to catch ethics, and ethics is not the biggest shelf.

![Shelf share](charts/shelf_share.png)

### 2. The founding queue tells you the editorial network

The first two entries, both on 14 Sep 1995, were Gottlob Frege and Turing Machines. Russell followed that December, then Russell's Paradox, the Revision Theory of Truth and Peirce's Deductive Logic. Stoicism made the first twenty. So did Pantheism. Plato did not.

Median wait for a first entry across my flagship roster: West 9.0 years, East 12.9 years, Islamic and Jewish names 16.5 years. Plato waited until 2004. Aristotle until 2008. Kant until 2010. The Buddha until 2011. Wang Yangming until 2014, Zhu Xi until 2015, Ibn Sina until 2016, Dewey until 2018, Ibn Rushd and Shankara until 2021. That is 26 years after founding for two of the most important thinkers on earth.

Some of this is commissioning difficulty. Big entries take years and authors flake. But that is the point. Difficulty is not distributed randomly. It tracks how deep the bench is in each area, and the bench was built by the same network that wrote the founding queue.

![Flagship arrival](charts/flagship_arrival.png)

### 3. Admission is the bottleneck, not entry size

Median words by cohort barely move: about 15,600 for 1995 to 2000 arrivals, 15,600 for 2001 to 2008, 15,800 for 2009 to 2016, 16,000 for 2017 to 2026. The product is standardized. One entry is one unit of shelf, roughly 16,000 words, whoever you are.

So the whole allocation fight is over units and timing. East entries are 3.9% of units. They were 0% of new entries from 1995 to 2000, 2.0% from 2001 to 2008, 6.9% from 2009 to 2016 and 5.7% from 2017 to 2026. The share is improving. The absolute pace is not. The encyclopedia added 913 entries from 2001 to 2008, about 114 a year. It added 348 from 2017 to 2026, about 35 a year. At the recent pace, closing a shelf gap is a multi-decade project even if every new commission went to the underrepresented shelf, which it does not.

![Growth](charts/growth.png)
![Median arrival](charts/median_arrival.png)

### 4. The missing shelf is famous

Checked against the full contents census, these have no entry: Sun Tzu, Han Feizi, Dogen, Fanon, Appiah, Wiredu, Ubuntu, Freud, atheism, capital punishment, care ethics, Martin Luther King Jr. Robert Nozick has an entry on his political philosophy and no main entry. Philippa Foot only arrived in 2018.

The projected table of contents lists 115 assigned but unwritten entries in my parse, and that is a lower bound because sub-entries lose their parent heading in a flat parse. Freud is assigned. Atheism is assigned. Capital punishment and care ethics are assigned. The editors know. Knowing is not the constraint. Getting a qualified author to deliver 16,000 refereed words for free is the constraint.

Sun Tzu is the cleanest case. His Wikipedia article gets about 30,000 human views a month. The Art of War is in every airport bookstore on the planet. The field's own encyclopedia has nothing. That is not a judgment that Sun Tzu is not philosophy. That is a supply chain with no supplier.

### 5. Demand does not predict shelf

Across the 34 name roster, Spearman correlation between Wikipedia pageviews and SEP entry words is -0.09, not significant. Drop the two mirror outliers and it is 0.13, still nothing.

Marcus Aurelius gets about 142,000 views a month and 9,273 SEP words. The Buddha gets about 127,000 views and 8,544 words. Confucius gets about 61,000 views and 11,488 words. Frege gets about 7,600 views and 27,386 words. Game Theory runs 54,686 words. Evolution, which you would think is a load-bearing topic, runs 2,705 words and still pulls about 29,000 views a month.

None of this says Frege should be shorter. It says shelf allocation answers to the profession's internal map, not to readers. Readers and referees are two different markets. Build #95 found the same split between looking philosophers up and actually reading them. The encyclopedia is a third market again.

![Demand vs shelf](charts/demand_vs_shelf.png)

### 6. Maintenance debt is real, and it is not evenly spread

Median entry was last substantively touched 4.5 years ago. 6.9% have not been touched in over a decade. Saadya has sat for 23.6 years. Bayes' Theorem for 23.2 years. G. E. Moore for 22.7 years. Newton has not been revised since his entry appeared in 2007.

African and Africana entries have the stalest median at 6.6 years. Islamic and Arabic entries sit at 5.1 years. Chinese entries are fresher at 3.3 years, mostly because so many are new. Newness is doing the work that maintenance should.

144 entries have been replaced wholesale, meaning the current version's first publication is over a year after the topic first appeared. Confucius the topic arrived in 2002. The Confucius entry you read now dates to 2020. Zhuangzi arrived in 2001, current version 2014. Aquinas arrived in 1999, current version 2022. Turing Machines, one of the two founding entries, was replaced in 2018. The encyclopedia quietly rewrites its canon and resets the date. If you cite the entry, you are citing the replacement.

![Staleness](charts/staleness.png)

### 7. Supply is a long tail of one-off experts

2,248 unique authors for 1,877 entries. 65% of entries are solo authored. Mean authors per entry is 1.43 and it has not moved in thirty years. 85% of authors have written exactly one entry. The most prolific authors have six.

That structure explains everything above. There is no staff writing desk to assign Sun Tzu to. There is a network, a queue, and goodwill. Catalogs built on goodwill inherit the network's shape. Anyone who has run a marketplace with expert supply, from creator platforms to local services, has seen this exact chart. The long tail is the product and the bottleneck at the same time.

## Caveats

Keyword classification is a lower bound. A person entry with no tradition keyword in slug or title is missed, which hits Jewish and African philosophy hardest because so many of their entries are bare names. The East count could be somewhat higher than 74. It cannot plausibly be double.

Arrival date is when the topic first appeared, from SEP's own chronological list. Current version dates come from the mirror, which lags live pages for a few entries. Hume is the example. The mirror has the 2001 version. The live entry was replaced in June 2026.

Demand is Wikipedia pageviews for 34 names, not SEP traffic, which is not public. It measures public curiosity, not scholarly need. I am not arguing shelf should follow pageviews. I am showing it does not.

The projected unwritten count is a floor. Some assigned entries are sub-entries whose titles read oddly out of context, like "contemporary" and "music". They are kept in `data/projected_unwritten.csv` as parsed.

## Reproduce

```bash
pip install pandas numpy scipy matplotlib requests
python3 src/01_fetch.py      # 3 SEP pages, mirror summary, pageviews
python3 src/02_analysis.py   # tables and summary.json
python3 src/03_charts.py     # charts
```

Set `SEP_CACHE` to reuse a previous download of the three SEP pages and the mirror CSV. The mirror is 213 MB and the script streams it down to a summary. Nothing here crawls SEP entry pages.

## Sources

- Stanford Encyclopedia of Philosophy, chronological list, table of contents, projected table of contents. plato.stanford.edu, fetched 2026-12-22.
- Hugging Face dataset `johnnyboycurtis/stanford_encyclopedia_of_philosophy`, PDF extracts of SEP entries.
- Wikimedia REST API, per-article human pageviews, en.wikipedia, Dec 2025 to Nov 2026.
