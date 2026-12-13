# Looked Up, Never Read: The Philosopher Funnel

**Marcus Aurelius is the most looked-up philosopher on earth right now, about 230,000 human Wikipedia views a month, double his 2016 share. He is not the most read. Plato's catalog pulls 166,000 Project Gutenberg downloads a month, more than double Marcus, on half the pageviews. Across 28 philosophers, fame barely predicts reading at all (Spearman ρ = 0.23, not significant). What predicts reading is supply: how many English editions exist (ρ = 0.72). The attention market and the reading market for philosophy are two different markets, and the East is losing the second one mostly because nobody stocked the shelves: Laozi has two English editions on Gutenberg, Mencius has zero, and per edition Laozi actually out-downloads Plato.**

*Musing with Mike · 2026-12-13 · Topic: philosophy · Build #95*

## Why this would surprise someone who knows the field

Everyone in the philosophy-content world knows Stoicism is having a moment. Marcus Aurelius is on founder shelves, Epictetus is in every productivity thread, and the Tao Te Ching sits next to them as the Eastern counterpart. The settled take is that attention and reading move together: the philosophers people talk about are the philosophers people read.

Nobody had actually measured both sides of that funnel for the same roster. So I did: human Wikipedia pageviews (who gets looked up), flagship-work pageviews (who gets curious about the book), and Project Gutenberg downloads summed over every English edition (who actually takes a book home). The funnel leaks in places nobody quotes. Karl Marx gets 189,000 lookups a month and 21,000 downloads. The Buddha gets 175,000 lookups and 7,600 downloads of the Dhammapada. Socrates gets 114,000 lookups a month for a man who wrote nothing. Meanwhile John Stuart Mill, looked up a modest 35,000 times, quietly moves 76,000 downloads, because On Liberty and Utilitarianism are assigned in every intro course on the continent. Curriculum is the distribution channel. Fame is mostly identity.

## What I built

A roster of 28 philosophers across nine traditions: Stoic (Marcus Aurelius, Epictetus, Seneca), Taoist (Laozi, Zhuangzi), Confucian (Confucius, Mencius), Buddhist (the Dhammapada as the Buddha's proxy text), Transcendentalist (Emerson, Thoreau), Greek (Plato, Aristotle, Socrates), Enlightenment (Descartes, Spinoza, Hume, Locke, Rousseau, Voltaire, Kant), Modern (Mill, Schopenhauer, Kierkegaard, Nietzsche, William James, Marx), and the strategists (Sun Tzu, Machiavelli).

Three public sources, no keys:

| Stage | Source | Window |
|---|---|---|
| Attention | Wikimedia pageviews API, human agents only | monthly, Jan 2016 to Nov 2025 |
| Curiosity | flagship-work article pageviews | Dec 2024 to Nov 2025 |
| Commitment | Project Gutenberg official RDF feed (`pgterms:downloads`), editions matched from the official catalog CSV | downloads in last 30 days |

278 English text editions matched. "Index of the Project Gutenberg Works" volumes excluded. The Buddha's series is spliced across the Nov 2022 article rename (Gautama Buddha to The Buddha). Trends are share of total English Wikipedia human pageviews, so Wikipedia-wide drift is normalized out. Downloads were cross-validated against Gutendex for five philosophers before it tarpitted this IP; totals matched exactly (Marcus Aurelius 76,592 both ways, before Index exclusion).

| # | Question | Method | Script |
|---|---|---|---|
| 1 | Does fame predict reading? | Spearman + log-log fit, residuals | `src/02_analysis.py` |
| 2 | Who converts lookups to downloads? | downloads per 1,000 pageviews | `src/02_analysis.py` |
| 3 | Who is gaining attention share since 2016? | share of Wikipedia by year | `src/02_analysis.py` |
| 4 | Book fame vs man fame | flagship/person pageview ratio | `src/02_analysis.py` |
| 5 | Is it supply? | editions vs downloads, per-edition rates | `src/02_analysis.py` |
| 6 | Data audits | bot traffic, article renames, event spikes | `src/01_fetch.py`, `src/03_charts.py` |

## Findings

**1. Fame does not predict reading. Supply does.** Pageviews vs downloads: ρ = 0.23, p = 0.27. Editions available vs downloads: ρ = 0.72, p < 0.001. Plato (36 editions) and Nietzsche (25) top the download table at 166k and 159k a month not because they are the most famous, Marcus and Marx both get more lookups, but because their catalogs are deep and their texts are assigned. The log-log fit says a philosopher with 10x the pageviews only gets about 3x the downloads, and even that slope is mostly noise.

![Fame vs reading](charts/01_fame_vs_reading.png)

**2. The assigned crush the merely famous.** Downloads per 1,000 pageviews: William James 2,347, Mill 2,211, Plato 1,512, Epictetus 1,363. At the bottom: the Buddha 43, Kierkegaard 55, Marx 112, Confucius 186. Relative to what their fame predicts, Plato downloads 3.8x expectation, Mill and Nietzsche about 3.1x. Kierkegaard downloads a tenth of expectation, though he has exactly one English edition on Gutenberg, which is the supply story again. The Transcendentalists are the best-converting tradition (1,129 per 1,000): Emerson and Thoreau are readable, American, and assigned. The worst-converting are Buddhist (43), Confucian (167), and Taoist (325).

![Conversion](charts/02_conversion.png)

**3. Stoicism wins the book, loses the catalog.** Meditations is the single most-downloaded philosophy book on Gutenberg at 53,383 a month, ahead of The Prince (45,102), Walden (33,667), Locke's Second Treatise (32,127), and On Liberty (30,813). On Gutenberg's frequently-downloaded chart Meditations sits at #15 among all books, one spot ahead of The Great Gatsby. But Marcus has only four editions, so his total (75,499) ranks fourth. Per edition he laps the field at 18,875 downloads, nearly triple Plato's 4,605. Stoic reading is a one-book phenomenon. Plato reading is a curriculum.

**4. The Stoic attention surge is real, and it is the only one.** Share of Wikipedia since 2016: Marcus Aurelius 1.94x, Seneca 1.45x, Epictetus 1.42x. The three biggest gainers in the whole roster are the three Stoics. Next are Schopenhauer (1.28x) and Spinoza (1.21x), the other two philosophers of consolation. Almost everyone else is flat or fading: Locke 0.61x, Rousseau 0.64x, Aristotle 0.66x, Plato 0.71x. And the single biggest attention event in the data is not a book or a podcast. It is Gladiator II. Marcus spiked to 525,000 views in Nov 2024, roughly 814,000 excess views over four months, then decayed back toward baseline. A movie sequel did more for his lookup numbers than a decade of Stoic self-help.

![Share trends](charts/03_share_trends.png)

![Marcus spike](charts/04_marcus_spike.png)

**5. In the East the book is famous. In the West the man is.** Flagship-work views divided by philosopher views: Zhuangzi's book 1.45x the man, The Art of War 1.30x Sun Tzu, the Tao Te Ching 0.86x Laozi. The Western numbers are inverted and extreme: Emerson's Essays get 1% of Emerson's views, Spinoza's Ethics 1%, Seneca's Letters 0.4%, Locke's Essay 6%. Western philosophy is consumed as biography and identity; the Eastern canon, at least in English, is consumed as texts detached from authors. The Buddha is the exception that proves the frame: the man gets 175,000 views, the Dhammapada 7,500, a ratio of 0.04. In the West he is a person, not a book.

![Work vs person](charts/05_work_vs_person.png)

**6. The Eastern canon is under-supplied, not just under-read.** Laozi has 2 English editions on Gutenberg and still pulls 6,773 downloads per edition, better than Plato's 4,605 and Nietzsche's 6,346. Confucius has 5 editions, the Dhammapada 2, Zhuangzi 1, Mencius 0. There is no English Mencius on Project Gutenberg at all, for a thinker who gets 9,800 lookups a month. Kierkegaard has the same problem in the West: one edition, 2,941 downloads, against 53,500 lookups. If you ran Gutenberg like a marketplace, the mispricing is obvious: translation and edition supply for the Eastern canon (and Kierkegaard) is where unmet demand sits. Every additional decent Tao Te Ching edition has a demonstrated ~5,000 to 8,000 downloads a month waiting for it.

![Supply](charts/06_supply.png)

**7. Audit: the #1 philosopher by raw pageviews is a bot.** Since March 2023, about 85% of views on the Laozi article are non-human. All-agents pageviews would crown Laozi the most-viewed philosopher alive in the data at roughly 320,000 a month. Human views are about 41,000, which ranks him around 20th. Anyone building on raw Wikipedia pageviews without the agent filter is measuring a scraper.

![Laozi bots](charts/07_laozi_bots.png)

## Caveats

Downloads are not reading. A download is a commitment signal, stronger than a lookup, weaker than finishing the book. Gutenberg skews public-domain, English, and curriculum-driven, which is partly the point (it is where free reading actually happens) and partly a bias: modern translations under copyright, like the Stephen Mitchell Tao Te Ching or the Gregory Hays Meditations, are invisible here. Rousseau's top download is Eloisa, a novel, and Voltaire's is Candide, so fiction inflates both. William James's top is Principles of Psychology. The Buddha is represented by the Dhammapada only; there is no single-author Buddha catalog. Flagship-work articles are my judgment calls (Essays: First Series for Emerson, Letters to Lucilius for Seneca), and small articles are noisy. Pageviews include students cramming, which inflates the assigned at the attention stage too, so the conversion gap for Mill and Plato is, if anything, understated.

## Reproduce

```bash
python3 src/01_fetch.py        # pageviews + Open Library (cached in data/)
# downloads: fetch_downloads_rdf() in src/01_fetch.py, needs
# data/pg_catalog.csv.gz (included) and rdf-files.tar.bz2 from
# gutenberg.org/cache/epub/feeds/ (127MB, not committed)
python3 src/02_analysis.py     # funnel table -> data/funnel.csv
python3 src/03_charts.py       # charts/
```

Data snapshots used for this build are committed under `data/` so the analysis reruns offline.
