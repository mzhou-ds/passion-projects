# Same Brand, Different Recipe

**The recipe mostly does not change at the border. I compared the same brands
in the same categories across six countries, and Canada eats the American
recipe: median ratios of 0.99 for sugar, 0.97 for salt and 1.00 for calories.
The exceptions are not cultural. They are priced. Where a tax or a target
puts a number on sugar or salt, the recipe moves a lot. Everywhere else,
countries differ in what they stock, not in how they formulate.**

*Musing with Mike · 2026-12-24 · Topic: nutrition · Build #106*

Everyone has heard the Fanta story. The British version has less sugar than
the American one, so food must be reformulated country by country, tuned to
local taste and local rules. I wanted to know how true that is at shelf
scale, and for a Canadian living in San Francisco the sharp version of the
question is simpler. When I cross the 49th parallel, am I eating a different
recipe, or the same one with a bilingual label?

So I took the Open Food Facts bulk export, all 4,982,680 products, kept the
3,133,601 sold in the US, Canada, the UK, France, Germany or Australia, and
built the comparison the anecdote never makes. Not country averages, which
mix up recipes with assortment. The same brand, in the same category, on
both sides of a border. Heinz ketchup against Heinz ketchup. Kellogg's
cereal against Kellogg's cereal. 1,236 brand-categories, 3,139
brand-category-country cells, each the median of at least four products.

**Try it:** open [`explorer.html`](explorer.html). Pick a category and a
nutrient and compare what each country's shelf looks like against the
brand-matched recipe ratio.

## Why this would surprise someone who knows the field

First, how global the recipe is. Category plus brand explains 91 to 97
percent of the variance in every nutrient I tracked. Country, assortment mix
and noise split what is left, and country on its own accounts for about 0.8 to
3.0 percent of the variation inside a brand-category, 5.9 percent for salt.
For identical product names sold in both Canada and the US, the median ratio
is 1.000 for sugar, 1.000 for salt and 1.000 for energy. Nutella is 56.3 g
of sugar per 100 g in Germany, France and the UK, 55.7 in Canada and 56.8
in the US. The default setting of a multinational food company is one recipe for
the planet.

Second, where the recipe does move, it moves like a price response, not a
taste preference. British soda is the famous case and it is real: the
brand-matched sugar ratio for UK sodas against the US is 0.38, and only
11.6 percent of UK soda products sit above 8 g of sugar per 100 g, against
59.0 percent in the US and 45.1 percent in Canada. The UK Soft Drinks
Industry Levy has taxed drinks at 5 g and 8 g per 100 ml since April 2018.
UK breakfast cereal runs 0.74 of the US sugar and 0.69 of the US salt for
the same brands, in a country with published salt targets for cereals and
bread. UK bread salt is 0.78 brand-matched, median 0.90 g per 100 g against
1.15 in the US and 1.20 in France. No target, no gap. That is the pattern.

Third, Canada is the control group that proves it. Canada has the bilingual
label, the metric units and, since January 1, 2026, a front-of-package
"high in" symbol for sodium, sugars and saturated fat. What it does not
have is a different recipe. Brand-matched against the US, Canadian products
run 0.988 on sugar, 0.972 on salt, 0.992 on saturated fat, 1.000 on protein
and 1.000 on energy. The US-Canada pair is the closest recipe match of any
US pairing I measured. Where Canada looks different, it is assortment.
Canadian soda has a median sugar of 4.8 g per 100 g against 10.0 in the US,
which looks like reformulation until you match brands and get 0.97. The
difference is that 43.8 percent of Canadian soda products are zero-sugar,
against 25.6 percent in the US. Canada stocks more diet soda. It does not
make sweeter soda differently.

Fourth, the ingredient list has a passport even when the calories do not.
Energy and protein ratios sit at 1.00 in every country. The substitutions
happen underneath. Corn syrup shows up in the ingredients of 37.7 percent of
US sodas and 25.4 percent of Canadian sodas, against 2.4 percent in the UK,
2.2 percent in France and 1.0 percent in Germany. Artificial sweeteners run
the other way: 48.8 percent of UK sodas list one, against 22.7 percent in
the US and 21.8 percent in Canada. Palm oil is in 46.9 percent of Canadian
biscuits and 45.7 percent of US biscuits, but 10.1 percent of French ones.
Pringles carry a median 8.9 g of saturated fat per 100 g in the US and 9.0
in Canada, against 2.9 in the UK and 3.4 in France, same brand, same
category, different frying oil. The calorie count crosses the border
unchanged. The supply chain does not.

## Findings

**1. One recipe is the default, and Canada is on the American one.** See
`charts/01_ratios_vs_us.png` and `charts/02_variance.png`. Brand-matched
median ratios against the US, across all categories: Canada 0.988 sugar,
0.972 salt, 0.992 saturated fat, 1.000 energy. The UK is 0.964 sugar and
0.872 salt. France is 0.977 sugar, 0.927 salt, 0.959 saturated fat. Germany
is 0.988 sugar, 0.956 salt, 0.933 saturated fat. Australia is 0.973 sugar
and 0.898 salt. Every country is a little below the US on sugar and salt,
and the ordering follows how hard each country prices those nutrients, not
how different its food culture is. France and Germany, with the most
distinct food cultures in the set, are the closest recipe pair overall.
The US and Canada are next.

**2. Salt is where countries actually differ.** Salt has the largest country
share of within-brand variation, 5.9 percent against 0.8 to 3.0 percent for
the other nutrients, and the widest spread of country ratios, from 0.87 in
the UK to 0.97 in Canada. Sugar moves less, saturated fat moves in specific
categories, and protein and energy barely move at all. If a regulator wants
one nutrient where reformulation has already been proven to happen quietly,
it is salt. Heinz ketchup is a clean example: median salt 2.50 g per 100 g
in the US and 2.44 in Canada, against 1.80 in the UK and France and 1.48 in
Germany, while the sugar gap runs the other way, 26.7 in Canada against
22.8 in the UK.

**3. Regulation shows up as cliffs in single categories.** See
`charts/03_soda_levy.png` and `charts/05_category_cliffs.png`. UK sodas at
0.38 of US sugar. UK cereals at 0.74 sugar and 0.69 salt. UK bread at 0.78
salt. Crisps saturated fat at 0.63 in the UK, 0.76 in France and 0.84 in
Canada, which is the frying-oil story. And one cliff runs in reverse:
yogurt saturated fat is 1.82 in France and 2.23 in the UK against the US,
because the American yogurt shelf was built on low-fat. Kellogg's cereal
shows the whole gradient in one brand: median sugar 29.7 g per 100 g in the
US, 22.0 in Canada and France, 18.0 in the UK; median salt 1.19 in the US,
1.03 in Canada, 0.75 in the UK. Canada sits between the US and Europe in
cereal, and on top of the US almost everywhere else.

**4. Assortment is the cheap lever, reformulation is the expensive one.**
See `charts/06_assortment_vs_recipe.png`. For most category-country pairs,
the shelf-level difference from the US is bigger than the brand-matched
recipe difference. Companies change what they stock in a country long
before they change how they make it, because a new listing is cheap and a
new recipe is a factory decision. The Canadian soda case is the extreme:
shelf ratio 0.47, recipe ratio 0.97. Anyone reading country-average
nutrition as evidence of reformulation is mostly reading assortment.

**5. Canada's front-of-package symbol is now running against an American
recipe.** The "high in" symbol became mandatory on January 1, 2026 for
products high in sodium, sugars or saturated fat. This build is the
baseline for that policy: as of this export, the Canadian recipe is the US
recipe within 1 to 3 percent on the three flagged nutrients. The UK
experience says a label alone moves assortment first. A levy moves the
recipe. If Canada wants the second outcome, this data says the symbol will
need help, and it gives a clean way to check in a year whether Canadian
ratios have pulled away from 1.00 or whether the symbol just multiplied.

## What this means if you run a food business

You do not have six recipes. You have one recipe and a list of priced
exceptions, and the exceptions are written by tax schedules and target
tables, not by local palates. That is good news for scale and bad news for
anyone selling "locally tuned" formulation as a moat. The moat is
assortment: which variants you list in which country. And for policy, the
gradient in this data is the whole argument. Voluntary targets moved UK
salt. A tiered levy moved UK soda sugar by more than half. A front-of-pack
label, so far in Canada, has moved neither, because it prices embarrassment
and embarrassment is cheaper than reformulation.

## Methods and caveats

- Source: Open Food Facts bulk export (`en.openfoodfacts.org.products.csv.gz`),
  streamed and filtered to products tagged with exactly one of the US,
  Canada, UK, France, Germany or Australia, so a product's country is
  unambiguous. 3,071,810 single-country products; 367,977 branded products
  in 26 curated shelf categories (sodas, cereals, biscuits, breads, crisps,
  ketchup, yogurts and 19 more) after deduplicating barcodes.
- Brand is the first brand tag, normalized so slug and display-name forms
  merge. Category is the most specific matching Open Food Facts category tag
  from a fixed priority list. Cells are brand x category x country medians
  with at least 4 products; ratios compare a country's cell to the US cell
  of the same brand and category, with minimum US levels so ratios do not
  explode on trace nutrients. Confidence intervals are bootstrap over
  brand-category matches.
- Open Food Facts is crowdsourced. Coverage is France-heavy (166,649 of the
  curated products) and Canada-light (12,588), entries were added in
  different years, and there are no sales weights, so this is the shelf, not
  the shopping basket. A niche import counts the same as a flagship SKU.
- Brand-category cells still mix variants, diet and regular, flavors, sizes.
  That assortment-within-brand is why identical-name matching was run as a
  second design: 3,080 brand-category-name groups sold in at least two
  countries. Its medians agree with the cell design (Canada at 1.000, UK
  salt at 0.89), but name matching has its own noise, since the same name
  can cover different flavors, and a few records carry per-serving values
  entered as per-100 g. Medians are robust to that; individual examples in
  `output/matched_name_examples.csv` should be read with suspicion.
- A split-half placebo inside the US, comparing brand-category medians from
  random halves of US products, gives median absolute log ratios of about
  0.05 to 0.13 depending on nutrient. Cell medians are noisy at that scale,
  which is why the claims rest on median ratios and their direction across
  hundreds of brands, not on any single brand.
- Fiber is reported in the tables but kept out of the headline claims.
  Fiber declaration is mandatory in North America and voluntary in much of
  Europe, so completeness differs by country (68 percent of US products
  report fiber, 30 percent of French ones) and the comparison is not clean.
- Ingredient shares are keyword matches on ingredient text in English,
  French and German variants, among products that list ingredients. They
  measure presence, not quantity.
- Policy context: UK Soft Drinks Industry Levy, in force April 2018, lower
  band at 5 g sugar per 100 ml and higher band at 8 g (GOV.UK). UK salt
  reduction targets for 2024, including breakfast cereals at a 0.48 g per
  100 g average target (Public Health England, 2020). Canada front-of-package
  "high in" symbol, mandatory January 1, 2026 after a transition from July
  2022 (Health Canada).

## Reproduce

```
python3 src/download.py    # stream OFF bulk export, keep six countries (~260 MB)
python3 src/analyze.py     # cells, matched ratios, decomposition, levy and bread cuts
python3 src/analyze2.py    # identical-name matching, ingredient mentions
python3 src/charts.py      # charts/*.png
python3 src/explorer.py    # explorer.html
```

Raw and cleaned data files are gitignored. Code, charts, the explorer and
the result tables in `output/` are in the repo.
