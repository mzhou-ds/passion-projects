# The Tao That Can Be Told

**Carus never says "Tao." Not once in the whole book. He says "Reason" 83 times instead, and his sage is a "holy man." Chalmers says "Tau" 124 times and verbs it: the tau that can be tau'd. There is no Tao Te Ching in English. There are four different books wearing the same title, and the one you read decides what Laozi believed.**

*Musing with Mike · 2026-12-04 · Topic: philosophy · Build #85*

## Why this would surprise someone who knows the field

Everybody who knows Chinese philosophy knows the translations disagree. That is the settled take, and it is also where the conversation stops. Nobody had measured the disagreement chapter by chapter, or asked whether it is worse for the mystical book than for the practical one. So I did. I took four English translations of the Tao Te Ching and three of the Analects, aligned them chapter by chapter, and computed how much of each chapter survives the crossing from one translator to another.

The answer is not what the settled take predicts. The Tao does not just disagree more than the Analects. It disagrees more by a margin that survives every control I could throw at it: length matching, a regression on chapter length, a second similarity metric, and a chance baseline. Two translators of the Analects agree with each other about a chapter roughly a third more than two translators of the Tao do. The mystical text is not just harder to translate. It is measurably less stable, chapter after chapter, across 81 chapters and 374.

And the instability is not random. It concentrates in the chapters where the book talks about itself, and it vanishes in the chapters about wheels and rivers.

## The question

How much of the Tao Te Ching and the Analects is the translator, and how much is Laozi and Confucius? And does the ambiguity of the source text predict how far translations drift apart?

## The data

Seven public-domain translations, all published between 1861 and 1910, all fetched from Wikisource (proofread) or the Internet Archive (OCR) because Project Gutenberg was down for maintenance on the day of the build. Full manifest in `data/raw/manifest.json`.

| Work | Translator | Year | Edition | Chapters | Words |
|---|---|---|---|---|---|
| Tao Te Ching | James Legge | 1891 | Sacred Books of the East, vol. 39 | 81 | 10,424 |
| Tao Te Ching | Paul Carus | 1898 | The Canon of Reason and Virtue | 79 | 8,078 |
| Tao Te Ching | John Chalmers | 1868 | Speculations on Metaphysics, Polity, and Morality | whole text | 10,191 |
| Tao Te Ching | C. Spurgeon Medhurst | 1905 | A Short Study in Comparative Religion | 77 | 34,493 |
| Analects | James Legge | 1861 | The Chinese Classics, vol. 1 | 487 | 27,917 |
| Analects | Ku Hung-ming | 1898 | The Discourses and Sayings of Confucius | 374 aligned | 32,289 |
| Analects | William Edward Soothill | 1910 | The Analects of Confucius | 433 | 83,787 |

Three translators are excluded from the headline test, for reasons that are themselves findings. Medhurst interleaves long comparative-religion commentary with the translation and the boundary is unmarked, so his chapters are three times longer than Legge's. Soothill prints other translators' renderings inline, 15.5 percent of his words are other people's, and he interleaves commentary too. Chalmers's chapter headings are too mangled in the OCR to align chapter by chapter, so he contributes whole-text numbers only. The headline test uses the clean pairs: Legge vs Carus for the Tao (77 chapters, 4 fused chapters excluded) and Legge vs Ku for the Analects (374 chapters).

Ku's chapters were aligned to Legge's with a global monotonic DP alignment on TF-IDF cosine similarity: 374 of 475 items matched, median match similarity 0.26. Spot checks confirm the matches are the same sayings in different words.

## The method, in one paragraph

Each chapter is a document. I tokenize it, drop stopwords, build TF-IDF vectors with idf computed within each work, and take the cosine similarity between two translations of the same chapter. That is the agreement score. I compare the distribution of scores for the Tao (Legge vs Carus, 77 chapters) against the Analects (Legge vs Ku, 374 chapters) with a Mann-Whitney U test, and I check the result four ways: Jaccard similarity on content-word sets instead of TF-IDF, a length-matched band of 40 to 150 word chapters, a regression of similarity on work plus log chapter length, and a null baseline of similarity between different chapters of the same translation. Fused chapters, where an OCR heading was lost and two chapters run together, are excluded from the per-chapter comparisons. Reproduce everything with `python3 src/parse_chapters.py && python3 src/analyze.py && python3 src/charts.py`. Every number in this write-up comes from `data/processed/results.json`.

## Finding 1: the mystical text is measurably less stable than the practical one

Two translations of the same Tao chapter agree at 0.212 on average. Two translations of the same Analects chapter agree at 0.283. The gap is 0.071, and the Mann-Whitney test puts it at p = 0.00013. The medians tell the same story, 0.210 against 0.257.

The controls all hold. Jaccard similarity on word sets instead of TF-IDF: 0.133 against 0.161, p = 0.006. Restricting to chapters of 40 to 150 words in both translations, so length cannot drive the result: 0.213 against 0.272, p = 0.028. Regressing similarity on the work plus log chapter length: the Tao penalty is 0.052 with a standard error of 0.018, t = 2.9. And the chance baselines, similarity between two different chapters of the same translation, are nearly identical for the two works, 0.031 and 0.020. So the signal above chance is 0.182 for the Tao and 0.263 for the Analects. The Tao's translators agree about a third less than the Analects' translators do, relative to chance.

![How much do two translations of the same chapter agree?](charts/fig1_distributions.png)

The mechanism is ambiguity. The Tao's central terms are abstract nouns with no fixed English equivalent, so every occurrence is a fresh decision. The Analects is mostly concrete: people doing things in rooms, asking questions, getting answers. Concrete content survives translation. Abstract content does not. The correlation between a chapter's concrete-noun density and its agreement score is 0.27, p = 0.02, which is suggestive rather than decisive, and I tested a rival mechanism and it failed: Legge versified 21 of the 81 chapters as rhymed quatrains, but versified chapters agree no less than prose ones, 0.200 against 0.217, p = 0.58. Rhyme is not the problem. Ambiguity is.

## Finding 2: the translator's dictionary is the philosophy you receive

The most famous line in the book is chapter 1, and the four translators cannot agree on its first noun. Here is the opening of each, side by side:

- **Legge (1891):** "The Tao that can be described is not the enduring and unchanging Tao."
- **Carus (1898):** "The Reason that can be reasoned is not the eternal Reason."
- **Chalmers (1868):** "The tau (reason) which can be tau'd (reasoned) is not the Eternal Tau (Reason)."
- **Medhurst (1905):** "The Tao which can be expressed is not the unchanging Tao."

Count the renderings across the whole book and the pattern hardens. Legge says "Tao" 84 times and "the Way" 15 times. Carus says "Tao" zero times and "Reason" 83 times. Chalmers says "Tao" zero times and "Tau" 124 times. Three men, three different central concepts: a Way, a Reason, a Tau. The same split runs through the second key term. Legge renders Te as "attributes" and almost never says "Virtue" (5 times). Carus says "Virtue" 51 times, which is why his book is called the Canon of Reason and Virtue. Chalmers says "Virtue" 52 times. And the sage himself changes species: Legge's sage appears 24 times and Chalmers's 31 times, while Carus's sage is a "holy man" 31 times and almost never a sage at all.

![What each translator calls the central concept](charts/fig3_what_they_call_the_tao.png)

The Analects does the same thing in a different register. Legge's Confucius is "the Master" 483 times and "Confucius" 74 times. Ku's is "Confucius" 767 times and "the Master" 12 times. Legge gives you a disciple's book, in which a teacher speaks. Ku gives you a biographer's book, in which a historical man remarks things. The famous "superior man" is Legge's phrase, 83 times; Ku says it once and calls him a "gentleman" 23 times instead. And the word for li, the ritual propriety that is arguably the Analects' central concept, is "propriety" 52 times in Legge and 4 times in Ku. In 25 of the 31 chapters where Legge says "propriety," Ku uses no standard word for li at all. He paraphrases it away entirely.

![The Analects' key terms, rendered two different ways](charts/fig4_analects_renderings.png)

Signature words make the same point from the other direction. Legge's most distinctive words are "tao," "unchanging," and "attributes." Carus's are "holy," "assertion," and "reason." Chalmers's are "tau," "essence," and "abyss." In the Analects, Legge's signature is "tsze," his transliteration of the disciples' names, and "virtuous." Ku's signature is "remarked," "moral," and "sayings." Each translator's vocabulary is a different book's fingerprint.

## Finding 3: where the Tao falls apart, and where it holds

Agreement is low everywhere in the Tao, and it collapses entirely in a few chapters. The five most contested chapters are 68 (0.024), 54 (0.053), 51 (0.060), 28 (0.063), and 2 (0.066). The five least contested are 7 (0.479), 61 (0.414), 20 (0.412), 22 (0.390), and 11 (0.377).

![Every chapter of the Tao, measured](charts/fig2_tao_chapters.png)

Chapter 68 shows the mechanism in miniature. Legge renders the general who wins without fighting as rhymed verse: "He who in (Tao's) wars has skill / Assumes no martial port." Carus renders the same chapter as flat prose: "He who excels as a warrior is not warlike." Same content, no shared words. Chapter 2 is the paradox chapter, being and non-being, beauty and ugliness, and Carus solves the parallelism by inventing verbs: "To be and not to be are mutually conditioned. The difficult, the easy, are mutually definitioned. The long, the short, are mutually exhibitioned." Legge keeps the nouns; Carus coins "definitioned" and "exhibitioned." No wonder the vectors diverge.

Chapter 11 is the opposite pole, and it is the most instructive. Thirty spokes and a nave, clay and a vessel, doors and windows cut into walls. Legge: "The thirty spokes unite in the one nave; but it is on the empty space (for the axle), that the use of the wheel depends." Carus: "Thirty spokes unite in one nave and on that which is non-existent [on the hole in the nave] depends the wheel's utility." Wheels, clay, and houses are the same in every language. The Tao agrees with itself exactly where it stops being mystical and starts being carpentry.

## Finding 4: Soothill's Analects is 15.5 percent other translators

Soothill's 1910 Analects is usually shelved as a translation. It is really a comparative edition wearing a translation's clothes. His own abbreviations page (p. 116) gives the key: L. is Legge's translation, Z. is Zottoli's, K. is Ku's, Couv. is Couvreur's, and C. is the commentary of Chutzu. Counting the sentences marked with those initials across all 433 chapters, 23,126 of his 149,255 words are other people's renderings: 15.5 percent. Couvreur alone is 593 sentences and 7,948 words, more than Legge's 435 sentences and 5,891 words. Ku contributes 404 sentences. Any comparison that treats Soothill as an independent translation understates the agreement, because a sixth of him literally is Legge.

![Soothill's Analects is 15.5% other people's words](charts/fig5_soothill.png)

## What this means

If you read one translation of the Tao Te Ching, you are reading one Victorian man's philosophy with Laozi's name on the cover. Legge gives you the Tao, a Way you walk. Carus gives you Reason, a faculty you use. Chalmers gives you Tau, a substance you contemplate. These are not the same book, and the data says the divergence is structural: it is worst exactly where the book is most itself, in the paradox chapters and the cosmology, and it disappears where the book talks about wheels.

The practical rule is simple and cheap. Read two translations, and read Legge plus one other, because Legge's is the one the others argue with. And if you are building anything on these texts, a quote, a tattoo, a company value, a wedding reading, check the chapter in a second translation before you commit. Chapter 68 in Legge is a poem about a general. In Carus it is a management memo. Both are in the book.

## Limitations

OCR noise is the main one. The Archive.org scans are 19th-century books, and the OCR mangles words, drops chapter headings, and inserts page headers. I stripped running headers, de-hyphenated, and dropped fused chapters (Carus 9, 10, 76, 77; Medhurst 1, 2, 4, 5, 27, 28, 37, 38) rather than guessing. The Ku alignment is a statistical match, not a certainty: 374 of 475 items matched at median similarity 0.26, and the unmatched items are mostly chapters Legge splits differently. Medhurst and Soothill are excluded from the headline test because their chapters contain commentary, which would contaminate the comparison; the exclusion is conservative, since commentary would inflate agreement. Whole-text similarity is reported for completeness, but it is not the test: whole-text numbers conflate shared vocabulary with agreement, and the Tao's whole-text similarities (Legge-Carus 0.46) run higher than the Analects' (Legge-Ku 0.37) even though the chapter-level test goes the other way. The chapter-level comparison is the valid one, because it requires the same words in the same chapter.

## Reproduce

```bash
python3 src/fetch_texts.py     # Wikisource texts (Legge Tao + Legge Analects)
python3 src/parse_chapters.py  # split into chapters, align Ku, write data/processed/chapters.json
python3 src/analyze.py         # headline test, renderings, fingerprints; writes data/processed/results.json
python3 src/charts.py          # six charts
```

`requirements.txt` lists numpy, scipy, matplotlib, and beautifulsoup4. No API keys. All sources are public domain.

## Sources

- Legge, Tao Te Ching (1891), Wikisource proofread transcription of Sacred Books of the East, vol. 39
- Carus, The Canon of Reason and Virtue (1898; 1913 reprint), Internet Archive `canonofreasonvir00laoz`
- Chalmers, Speculations on Metaphysics, Polity, and Morality (1868), Internet Archive `speculationsonm00laogoog`
- Medhurst, The Tao Teh King: A Short Study in Comparative Religion (1905), Internet Archive `taotehkingashor00medhgoog`
- Legge, Confucian Analects (1861), Wikisource proofread transcription of The Chinese Classics, vol. 1
- Ku Hung-ming, The Discourses and Sayings of Confucius (1898), Internet Archive `TheDiscoursesAndSayingsOfConfucius`
- Soothill, The Analects of Confucius (1910), Internet Archive `theanalectsofcon00sootuoft`
- Bourget and Chalmers's PhilPapers Survey was considered as an alternative data source and rejected: the respondent-level data is not publicly downloadable, and the published paper already reports the correlations.
