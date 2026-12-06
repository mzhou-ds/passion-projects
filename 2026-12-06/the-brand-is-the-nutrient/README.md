# The Brand Is the Nutrient

**Half of what is in your food is not the food. It is the brand. I split 37,000 products into category versus brand, and for sodium and fibre the brand explains more than the category does. The same ordinary day of food runs 28 to 80 grams of sugar and 1,138 to 4,134 mg of sodium depending only on which brand you grab.**

*Musing with Mike · 2026-12-06 · Topic: nutrition · Build #87*

Pick up a jar of peanut butter. The question everyone asks is whether peanut butter is healthy. That is the wrong question, and it is wrong by a measurable amount. A natural peanut butter has 0 grams of sugar per 100 grams. The median jar has 9. The grape-striped one has 40. Those are not three foods. They are one food, made three ways, and the gap between the jars is bigger than the gap between peanut butter and a lot of foods people think of as dessert.

The settled advice in nutrition is to choose the right category. Bread over cookies. Yogurt over ice cream. Soup over chips. It is good advice, and it is incomplete in a way nobody had measured. If most of the variation sits inside the category, then the category is the wrong unit of decision, and the brand is the decision that matters. So I measured it.

## Why this would surprise someone who knows the field

First, the split is a coin flip, and nobody had weighed the coin. Category averages are the familiar stat. Every ranking of foods, every "eat this not that" list, runs on them. But an average hides its own distribution, and the distribution is the story here. Across the whole shelf, 41 percent of sugar variation, 63 percent of sodium variation and 69 percent of fibre variation sits *within* categories. Inside 25 single foods, the brand side wins for sugar too, 53 percent. A dietitian knows brands vary. Nobody knew the variation inside the aisle rivals the variation between aisles.

Second, sodium breaks the intuition completely. Sugar still mostly respects categories: candy is candy, bread is bread, and the category explains 59 percent of sugar across the shelf. Sodium does not. The median sodium of the 25 foods I tracked spans a narrow band, while brands inside each food span 2x to 21x. Hot sauce runs from 0.16 to 3.40 grams of sodium per 100 grams. There is no low-sodium aisle to switch to. Soup is soup. Mustard is mustard. For salt, the brand is the only lever that exists.

Third, brands have house recipes, and that makes brand choice a learnable skill rather than a lottery. About a fifth of the variation inside a food sits between brands rather than within them, and adding brand labels to a model of sugar lifts its explanatory power by 11 points. Nature Valley muesli sits at a median of 25.9 grams of sugar per 100 grams. Nutrail sits at 3.3. Wonder bread sits at 7.6. Mission sits at 2.2. These are stable brand signatures, not one-off products. Learn the brand once and you keep the benefit every shop.

Fourth, the honest foods prove the rule. Orange juice, whole milk, cheddar and canned tuna barely vary by brand at all. The test is whether the food has a recipe. Juice is squeezed. Tuna is canned. Everything with a recipe, sauces, spreads, cereals, breads, is a lottery. The more ingredients a food has, the more room there is for a brand to be a different food.

## The question

When you pick up "the same food", how much of what is in it is the food, and how much is the brand? The sub-questions are whether brands have stable signatures, which foods vary most by brand, what a day of best-brand versus worst-brand choices is worth, and whether switching brands beats switching categories.

## The data

**The shelf.** Open Food Facts, the crowdsourced grocery database, US products only. I reused the uniform 57,201-product sample built for the October health-halo build (its bulk-download and reservoir-sampling scripts are in that build's folder), then cleaned it fresh for this question: physically impossible values became missing, never guessed (sodium capped at 6 g per 100 g, the saltiest real food is soy sauce near 5.7; sugars and fats capped at 100; fibre at 60). After cleaning, 37,000 products had usable nutrients across 206 narrow categories with at least 30 products each, and 5,154 products sat in 25 curated single foods (peanut butter, white bread, ketchup, muesli, Greek yogurt, canned soup, and 19 more). Brand names were normalised for case, so HEINZ and Heinz count as one brand.

**The background numbers.** The WHO free-sugar guidance is 25 grams a day, and the US daily sodium reference is 2,300 mg. Both are used as reference lines only, and the sugar line comes with a caveat in the findings: my day totals are total sugars, which include lactose and intrinsic sugars the WHO line does not count.

Reproduce: `python3 src/01_clean.py && python3 src/02_decomposition.py && python3 src/03_spread.py && python3 src/04_day.py && python3 src/05_checks.py && python3 src/06_charts.py && python3 src/07_explorer.py`. Requires pandas, numpy, scipy, matplotlib.

## What I built

| # | Question | Data | Script |
|---|----------|------|--------|
| 1 | How much variation is within vs between categories? | Random-effects variance components, 5 nutrients, shelf-wide and curated | `src/02_decomposition.py` |
| 2 | Do brands have stable signatures? | Brand ICCs within each food; OLS R-squared with brand dummies | `src/02_decomposition.py` |
| 3 | Which foods vary most by brand? | p10 / median / p90 and brand medians per food | `src/03_spread.py` |
| 4 | What is a day of best vs worst brands worth? | 10 foods, realistic portions, p10 vs median vs p90 | `src/04_day.py` |
| 5 | Is it robust? | Log scale, equal weights, drop top brands, min-50 foods, median dispersion, duplicate-listing noise floor | `src/05_checks.py` |
| 6 | Can I look up my food? | Interactive explorer for all 25 foods | `src/07_explorer.py`, `explorer.html` |

## Findings

**1. About half the shelf is the brand, not the food.** Variance decomposition, random-effects ANOVA with method-of-moments components, cluster-bootstrapped 95% intervals on the shelf-wide numbers. Whole shelf (206 categories, ~37k products): sugar 59% between / 41% within, sodium 37% / 63%, saturated fat 52% / 48%, fibre 31% / 69%, Nutri-Score 48% / 52%. Inside the 25 single foods (5,154 products): sugar 47% / 53%, sodium 49% / 51%, saturated fat 61% / 39%, fibre 38% / 62%, Nutri-Score 53% / 47%. The confidence intervals say the sodium and fibre results are not close calls: the between-category share for sodium is 27 to 50 percent, for fibre 21 to 41 percent. The category is, at best, half the story.

![Variance decomposition](charts/01_variance_decomposition.png)

**2. Brands have house recipes.** Within a single food, about a fifth of the remaining variation sits between brands: pooled brand ICC 0.20 for sugar, 0.20 for sodium, 0.26 for saturated fat, 0.20 for fibre. It is not evenly spread. Muesli is 38% brand, instant noodles 36%, Greek yogurt 30%, white bread 29%, peanut butter 23%. Orange juice and canned tuna are 0%: the food is the food. And the OLS check agrees: adding brand dummies on top of category dummies lifts R-squared for log sugar from 0.53 to 0.64, and for log sodium from 0.68 to 0.75. The named gaps are large enough to shop on. Nature Valley muesli has a median of 25.9 grams of sugar per 100 grams against Nutrail at 3.3. PBfit peanut butter sits at 18.8 against 365 Whole Foods Market at 6.3. Wonder bread sits at 7.6 against Mission at 2.2.

![Brand ICC by food](charts/05_brand_icc.png)

**3. The spread leaderboard is where the money is.** Sugar gap between the 10th- and 90th-percentile product in the same food, grams per 100 grams: chocolate spread 36.9 (22.3 to 59.2), hot sauce 29.7 (0 to 29.7), muesli 21.4 (5.2 to 26.7), mustard 19.9 (0 to 19.9), ketchup 19.5 (4.5 to 24.0), salad dressing 19.4 (0 to 19.4), flavoured milk 13.6, peanut butter 12.5 (3.1 to 15.6), Greek yogurt 11.7 (2.9 to 14.7). Sodium gaps are proportionally wilder: hot sauce 0.16 to 3.40 grams per 100 grams (21x), mustard 0.15 to 2.40, instant noodles 0.26 to 2.06, pickles 0.22 to 1.86, canned soup 0.10 to 0.67. Note the chocolate spread floor: even the 10th-percentile chocolate spread is 22 percent sugar. Some foods have no good version. The spread is the choice, and sometimes the choice is not to buy the food at all.

![Spread leaderboard](charts/02_spread_leaderboard.png)

**4. Peanut butter is not one food.** 326 products, sugar per 100 grams: natural peanut butter at 0, the median jar at 9.1, the grape-striped Goober at 39.6. The distribution is multimodal, with clusters near 2, 6, 9 and 12 grams, one cluster per recipe type: natural, regular sweetened, honey roasted, candy striped. The name on the jar is a recipe, and the recipe is the nutrient.

![Peanut butter sugar distribution](charts/03_peanut_butter.png)

**5. The same day, two brands.** Ten ordinary foods at realistic portions: white bread, peanut butter, orange juice, plain yogurt, canned soup, salad dressing, pasta sauce, potato crisps, ketchup. Best-brand day (10th percentile in every food): 28.5 grams of sugar and 1,138 mg of sodium. Median-brand day: 49.4 grams and 2,345 mg. Worst-brand day: 80.1 grams and 4,134 mg. That is a 2.8x range in sugar and a 3.6x range in sodium with the menu unchanged. The median day already passes the 2,300 mg sodium limit on these ten foods alone. The biggest single swaps: a glass of flavoured milk, 32.5 grams of sugar; a pot of Greek yogurt, 20.0 grams; a pack of instant noodles, 1,538 mg of sodium; a bowl of canned soup, 1,380 mg. Read the chart against the reference lines with care: the WHO 25-gram line is for free sugars, and my day totals are total sugars including lactose and the intrinsic sugar in orange juice, so the median day is not literally twice the WHO limit. The honest comparison is p10 against p90, and that gap needs no reference line to matter.

![Same day, three brands](charts/04_day.png)

**6. Category switching wins per food. Brand switching wins the day.** The honest benchmark cuts against the headline, so it belongs here. Swapping the median biscuit for the median white bread saves 14.4 grams of sugar per 60 grams. Switching white bread brands from p90 to p10 saves 4.7 grams per 60 grams. Per food, the category switch is the bigger move. But you only get to switch categories once per food, and there are ten foods in the day. Brand switching across the whole day saves 51.6 grams of sugar and 2,996 mg of sodium without changing a single food on the menu, and without asking anyone to give up anything they like. And for sodium there is usually no category to switch to. Soup is soup. The brand is the only lever.

**7. Some foods are honest, and that is the tell.** Orange juice (sugar gap 1.4 grams per 100 grams, brand ICC 0%), whole milk (0.7 grams), cheddar (0 grams of sugar, full stop), canned tuna (brand ICC 0%). For these, brand choice is noise and the food is the food. The pattern is the mechanism: the more a food is a recipe, the more room a brand has to be a different food. Juice is squeezed. A sauce is invented.

## Robustness

The split survives every cut I ran. On the log scale, within-category shares are 51% for sugar, 40% for sodium, 38% for saturated fat, 29% for fibre, 47% for Nutri-Score: smaller than the raw scale, as expected when you compress the extremes, but never a rounding error. With equal weights per category instead of product counts: 49% sugar, 51% sodium. Dropping the biggest brand in every food: 57% sugar, 51% sodium. Dropping the top three brands: 58% sugar, 52% sodium. Restricting to foods with at least 50 products: 60% sugar, 51% sodium. A median-based check agrees: the typical within-food interquartile range is 91% of the median for sugar and 54% for sodium, against 116% and 117% between foods. And the noise floor is small: identical products listed twice under the same brand and name (2,738 of them) vary by a median of 0.31 grams of sugar, against 4.56 grams within a food. Transcription noise explains about 0.5% of sugar variance and 0.2% of sodium variance. The spread is real food, not typos.

## Limitations

The sample is uniform across products, not weighted by sales, so a niche brand counts the same as a bestseller. The categories are crowdsourced and loose: the white-breads tag includes tortillas and the occasional raisin walnut loaf, which is why every claim in this build uses p10 and p90 rather than min and max. Some 0.0 values are transcription errors, not real zeros. The sample dates from October 1, 2026. And the day scenario picks the 10th percentile in every food at once, which is the optimistic end of what is on the shelf, not a typical shop.

## The operator's takeaway

Stop asking whether a food is healthy and start asking whose version. The cheapest health intervention in the grocery store is not a different aisle. It is the same aisle, one shelf over. Learn the brand once, keep the benefit every shop. And the way to find it is the back of the package, per 100 grams, compared against the same food sitting next to it. That is the whole method. It fits in one sentence, and it is worth about 50 grams of sugar and 3,000 mg of sodium a day.

This build pairs with #43, The Label Is a Negotiation, which showed the serving size is a choice. This one shows the recipe is a choice too. Between them, the label and the food are both negotiations, and the shopper who compares per 100 grams wins both of them.

## Files

- `src/`: `01_clean.py` (cleaning, category assignment, brand normalisation), `02_decomposition.py` (variance components, brand ICCs, OLS R-squared), `03_spread.py` (leaderboard, brand medians), `04_day.py` (day scenario, category-switch benchmark), `05_checks.py` (robustness, noise floor), `06_charts.py`, `07_explorer.py`.
- `data/`: `clean_products.csv` (57,201 products with cleaned nutrients and category assignments), `decomposition.json`, `spread.json`, `spread_table.csv`, `swap_table.csv`, `day_scenario.json`, `checks.json`, `clean_summary.json`.
- `charts/`: the five figures above. `output/`: CSV tables behind the numbers.
- `explorer.html`: pick any of the 25 foods and see its brand spread, best and worst brands, and named extremes.
- `findings.txt`: the numbers in one page. `THREADS_DRAFT.md`: the post draft, awaiting approval.

## Sources

- Open Food Facts, US products, bulk export sampled October 1, 2026 (ODbL). Sample built by the health-halo build (2026-10-01) with parallel range-request download and reservoir sampling; reused here with independent cleaning.
- WHO guideline on free sugars (25 g/day reference); US Daily Value for sodium (2,300 mg/day).
