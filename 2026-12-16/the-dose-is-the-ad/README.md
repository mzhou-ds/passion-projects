# The Dose Is the Ad: The Same Molecule Gets 3x Bigger When It Is the Headline

**Build #98, Musing with Mike, 2026-12-16. Topic: biohacking.**

I have audited the biohacking shelf from a lot of angles in this series.
How many trials exist. Whether they report results. Whether they studied
people like the buyer. What the adverse event database says. What the same
molecule costs under different brands. One thing I had never measured is
the most basic number in the whole business: the dose printed on the
bottle.

So I sampled the actual US shelf. The NIH Dietary Supplement Label
Database holds the labels of products sold in the United States, more than
200,000 of them. I took 12 molecules from the standard stack, melatonin,
vitamin D, B12, magnesium, zinc, ashwagandha, creatine, L-theanine,
berberine, NMN, lion's mane, and tongkat ali, and sampled about 60 labels
each, spread across the relevance ranking so the sample includes both the
products named after the molecule and the multivitamins and blends where
it shows up as a supporting actor. 695 labels in total, 559 with a
disclosed dose.

The headline: the dose is not pharmacology. The dose is positioning.
When a molecule is the name on the front of the bottle, the median daily
dose is about three times what the same molecule gets when it is just an
ingredient inside something else. Same molecule, same country, same
shelf. The only thing that changed is the marketing job it was hired to
do.

## Why this would surprise someone who knows the field

People in this space argue about whether doses are too high or too low,
usually one molecule at a time. Melatonin doses are too high. Ashwagandha
in blends is underdosed. Those are familiar takes. What nobody has
measured is the shelf as a system: across 12 molecules at once, how dose
depends on whether the molecule is the headline or a supporting
ingredient, how far the median bottle sits from the reference dose, and
how often the dose is not disclosed at all. The surprise is that the
hero-versus-supporting gap is not a quirk of one molecule. It is the
organizing principle of the whole shelf, it is about 3x, and the two
exceptions prove the mechanism. The other surprise is regulatory.
Botanicals hide their dose about five times as often as nutrients,
because nutrients have a Daily Value forcing disclosure and botanicals
do not.

## What I did

1. Sampled labels from the DSLD API v9. For each ingredient I took
   24-label windows at the 0, 20, 40, 60, and 80th percentiles of the
   search ranking and kept every second label, about 60 per ingredient.
   For the huge vitamin categories the search index only reaches the
   first 10,000 results, so those percentiles are of the reachable
   window. That is disclosed here rather than hidden.
2. Fetched each label in full and parsed the ingredient rows. Dose is per
   serving as printed, converted to a canonical unit per molecule.
   Daily dose multiplies by the label's maximum daily servings, because
   that is what the directions tell you to take.
3. Classified each product as hero (the molecule is in the product name)
   or incidental (it is inside a multi, a blend, a sleep formula).
4. Compared doses with reference doses: RDAs and upper limits from NIH
   fact sheets for the nutrients, the 0.3 mg physiologic melatonin dose
   from Zhdanova and colleagues at MIT, and common trial ranges for the
   botanicals. The reference table with sources is in
   `src/03_analyze.py`.
5. Bootstrapped confidence intervals for the hero ratios, and ran a
   pooled regression of log dose on hero status with ingredient fixed
   effects plus form, blend, entry year, and off-market controls.

Reproduce it: `pip install -r requirements.txt`, then
`python src/01_fetch_dsld.py`, `python src/02_parse.py`,
`python src/03_analyze.py`, `python src/04_explorer.py`. The fetch step
makes about 750 API requests, under the DSLD limit of 1,000 per hour.
Raw labels are cached locally and not committed. The parsed table is in
`data/labels.csv` and the summary in `data/summary.csv`.

Try it: open [`explorer.html`](explorer.html), pick a molecule, and enter
the daily dose on your bottle. It tells you where you sit on the shelf
and how many reference doses that is.

## Finding 1: Hero products dose about 3x the supporting products

Across all 12 molecules, the pooled hero effect is **2.94x** (log10
coefficient 0.468, standard error 0.046, p about 2e-22), holding the
molecule, form, blend status, entry year, and market status fixed. That
is not a small effect. It is the shelf.

By molecule, median daily dose, hero versus incidental:

- Vitamin B12: 500 vs 73.5 mcg, **6.8x**
- Magnesium: 400 vs 100 mg, **4.0x**
- Vitamin D: 50 vs 12.5 mcg, **4.0x** (2,000 vs 500 IU)
- Lion's mane: 1,000 vs 257 mg, **3.9x**
- NMN: 300 vs 85 mg, **3.5x**
- Creatine: 6 vs 2 g, **3.0x**
- Ashwagandha: 800 vs 300 mg, **2.7x**
- L-theanine: 300 vs 112.5 mg, **2.7x**
- Zinc: 25 vs 11.5 mg, **2.2x**
- Tongkat ali: 200 vs 100 mg, **2.0x**

Two molecules break the pattern, and both exceptions make sense.
Berberine is 1.0x because the standard capsule is 500 mg and everyone,
hero or blend, uses it. Melatonin is 1.0x because the dose is already
maxed out everywhere, which is Finding 2. Where a physical standard or a
saturated market pins the dose, positioning cannot move it. Everywhere
else, it does.

The dose is literally in the ad. 36 percent of hero products put a dose
in the product name itself, things like "Melatonin 10 mg" and "Berberine
1200 mg." Only 3 percent of incidental products do. For melatonin it is
78 percent of hero products. The number is the pitch.

![Hero ratio by molecule](charts/01_hero_ratio.png)

## Finding 2: Two molecules live nowhere near their reference dose

Most of the shelf is actually in a sane range relative to references.
Ashwagandha, theanine, lion's mane, and creatine medians sit right at
their trial or standard doses. NMN, berberine, magnesium, and tongkat
medians sit below. If the story were "everything is overdosed," the data
would not back it.

Two molecules are different in kind.

**Vitamin B12.** The RDA is 2.4 mcg. The median bottle in the sample
delivers 96 mcg a day, 40 times the RDA. The median hero bottle delivers
500 mcg, **208 times the RDA**. B12 has no upper limit and the excess is
mostly harmless, which is exactly why the number is free to become pure
marketing. When a dose cannot hurt you and cannot help you past a small
threshold, the only job left for it is to look big on the label.

**Melatonin.** The physiologic dose, the one that restored normal
nighttime levels and sleep efficiency in the MIT work, is 0.3 mg. The
median bottle is 3 mg, 10 times that. 39 percent of sampled labels are
5 mg or more. 12 percent are 10 mg or more, 33 times the physiologic
dose. Only 7 percent are at or below 0.5 mg. You basically cannot buy
the studied dose in the United States. The shelf starts at 1 mg and the
center of mass is 3 to 10.

![Reference multiples](charts/02_ref_multiple.png)

![Melatonin dose distribution](charts/04_melatonin.png)

## Finding 3: Hero products alone blow past upper limits

For the three molecules here with a tolerable upper intake level, the
hero bottle by itself, before food, before a multivitamin, before the
rest of your stack, is often already over:

- Magnesium: **92 percent** of hero products exceed the 350 mg
  supplemental upper limit as labeled. The mechanism is a labeling
  trap. The Daily Value for magnesium is 420 mg, which is above the
  350 mg supplemental upper limit. A product that proudly delivers
  100 percent of your Daily Value has, by construction, exceeded the
  upper limit for supplements. The median hero product is 400 mg,
  right at that trap.
- Vitamin D: **43 percent** of hero products exceed the 100 mcg
  (4,000 IU) upper limit at their maximum daily servings.
- Zinc: **33 percent** of hero products exceed the 40 mg upper limit,
  which counts food too, so the real exceedance is worse than the
  label alone shows.

Nobody designed this. The upper limit is a toxicology number. The Daily
Value is a label number. The hero dose is a marketing number. Three
systems, three numbers, and the one printed biggest wins.

## Finding 4: Botanicals hide the dose, nutrients cannot

30 percent of sampled botanical-ish labels (ashwagandha, berberine,
lion's mane, tongkat, theanine, NMN, creatine) have no disclosed dose
for the ingredient at all. It is in the product, it may be in the name of
the blend, but the amount is not on the label. For nutrients and
melatonin the figure is 6 percent. In a regression, being botanical
adds about 21 percentage points to the chance of no disclosed dose, and
being in a proprietary blend adds about 43 points, while being the hero
ingredient subtracts about 14.

Lion's mane is the extreme: **48 percent** of sampled labels do not
disclose how much lion's mane is in them. Ashwagandha and L-theanine are
at 33 percent, tongkat at 30, berberine at 28. Zinc is at 0 and
melatonin at 2. The difference is not honesty. It is that nutrients have
a Daily Value, so the amount must be printed to compute the percentage.
Botanicals have no Daily Value, so the amount is optional, and optional
disclosure gets skipped exactly where the dose would look small.

That connects back to Finding 1. The incidental ashwagandha median of
300 mg is computed only from labels that disclose. The true supporting
dose is lower, because the undisclosed ones are not hiding a big number.

![Undisclosed dose share](charts/03_undisclosed.png)

## Finding 5: No dose inflation over time, with two exceptions

I expected newer labels to dose higher. They do not, in aggregate. The
pooled within-molecule correlation between label entry year and log dose
is +0.05, p = 0.26. The shelf found its doses a while ago and stayed.

Two molecules move. Tongkat ali doses rise with entry year (Spearman
rho +0.46, p = 0.002), consistent with a newer, hype-driven category
still escalating. Zinc doses fall (rho -0.28, p = 0.03), consistent
with a mature category being pulled back toward the upper limit. Dose
inflation is a young-category phenomenon, not a shelf-wide one.

Form matters too. Gummies dose about 0.6x the reference multiple of
other forms, and powders dose higher. A gummy is a candy constraint
wearing a supplement costume.

## What to actually do with this

- **Read the dose against the reference, not against the shelf.** The
  shelf median is a marketing outcome. For B12 and melatonin it is
  10 to 200 times the dose with evidence or need behind it.
- **If you take melatonin, buy the smallest dose you can find and
  consider splitting it.** The studied dose is 0.3 mg. Almost nothing on
  the shelf is close.
- **Stack audit for magnesium, D, and zinc.** Add up every bottle,
  including the multi. If your magnesium bottle says 400 mg, you are
  over the supplemental upper limit before anything else, whatever the
  percent Daily Value says.
- **No disclosed dose, no purchase.** For botanicals especially, an
  undisclosed amount in a proprietary blend is information. It tells
  you the number would not help sell the product.
- **If you build or sell in this space, the opening is dose honesty.**
  A melatonin at 0.3 mg, a magnesium that respects the 350 mg limit, a
  lion's mane with the amount printed. The shelf has left the credible
  dose unoccupied, because big numbers are easier to sell than right
  ones.

## Limitations

- This is a sample, about 60 labels per molecule, drawn from a relevance
  ranking. It is not sales-weighted. A niche 10 mg melatonin and the
  Costco bottle count the same here, and they do not count the same in
  what people actually take. The hero-versus-incidental contrast is
  internal to the sample, so it is less exposed to that problem than
  the medians are.
- For vitamin D, B12, magnesium, and zinc, search counts run into the
  tens of thousands and the index only reaches the first 10,000
  results, so the tail of those samples is the tail of the reachable
  window, not of the whole category.
- Labels are claims, not assays. Independent testing has repeatedly
  found actual content far from label content, melatonin gummies most
  famously. This build measures what the shelf says, which is the right
  thing for a claim about marketing, and the wrong thing for a claim
  about what is in your blood.
- Magnesium glycinate labels are a known mess. Some print compound
  weight, some elemental. I preferred exact-name elemental rows where
  both appeared, but a label claiming 400 mg elemental magnesium from
  glycinate in two tablets is making a claim this dataset cannot
  verify. The 92 percent figure is as labeled.
- Reference doses for botanicals are ranges, not constants. Extract
  strength differs, KSM-66 is not root powder, and 1,000 mg of lion's
  mane mycelium is not 1,000 mg of fruiting body extract. The reference
  multiples for botanicals are orientation, not verdicts. The nutrient
  and melatonin references are firmer.
- Two labels were dropped as transcription absurdities at 100x or more
  of their molecule's median dose, a B12 entered as 2,000,000 mcg and
  an NMN powder at 25,000 mg per serving. They are named in
  `findings.txt`.

## Sources

- NIH Office of Dietary Supplements, Dietary Supplement Label Database
  (DSLD), API v9, accessed 2026-12-16. https://dsld.od.nih.gov/
- NIH ODS fact sheets for health professionals: vitamin D, vitamin B12,
  magnesium, zinc. RDA, Daily Value, and tolerable upper intake levels.
- Zhdanova IV et al. Melatonin treatment for age-related insomnia.
  Journal of Clinical Endocrinology and Metabolism, 2001. The 0.3 mg
  physiologic dose.
- Trial dose ranges for ashwagandha (300 to 600 mg), tongkat ali (200 to
  400 mg), NMN (250 to 600 mg), lion's mane (500 to 3,000 mg),
  L-theanine (around 200 mg), berberine (500 mg three times daily), and
  creatine (3 to 5 g) are the commonly used ranges in the human trial
  literature, used here as orientation references.
