# Assimilation Is Generational, Not Residential

**Thirty years in America closes about a third of an immigrant's diet gap. Being born here closes most of it. I priced dietary assimilation nutrient by nutrient in NHANES 2011-2018, and the clock runs past a lifetime: the median nutrient takes 85 years to converge for Asian immigrants and 139 years for Hispanic immigrants. The second generation does in one jump what three decades of residence cannot. The one thing that never fully assimilates, in either group, is coffee.**

*Musing with Mike · 2026-12-15 · Topic: nutrition · Build #97*

My parents' generation kept its food. My generation kept some of it and quietly became North American at the table. Everyone with immigrant parents knows this story. What nobody had done is put a clock on it.

Dietary acculturation research usually treats years in the US as a dose. More years, more American diet. That framing sounds right and it is mostly wrong in an interesting way. The dose response is real but slow, slow enough that it cannot finish inside a life. The discontinuity is birthplace. So I measured both, on the same scale, nutrient by nutrient.

## Why this would surprise someone who knows the field

First, the speed. Everyone in this literature knows immigrants' diets change with time in the US. Almost nobody has converted that slope into years-to-convergence against a fixed reference, and when you do, the number is not 10 or 20 years. It is 65 years for Asian fiber, the fastest nutrient I tracked, 87 years for Asian sodium, 112 years for Asian caffeine, 163 years for Hispanic fiber, 219 years for Hispanic caffeine. A model of assimilation that needs a century is not a model of a person changing. It is a model of a population turning over.

Second, the comparison. Put 30 years of residence next to one generation, using the same arrival gap as the denominator, and residence loses badly. Asian immigrants close a median 35 percent of the gap in 30 years and 74 percent in the US-born generation. Hispanic immigrants close 22 percent in 30 years and 88 percent in the US-born generation. If you segment a food market by years since arrival, you are using the weak variable. Generation is the strong one, and it is not close.

Third, caffeine breaks the pattern in both groups. It is the nutrient where even the second generation only closes 41 percent of the gap. US-born Asian and Hispanic adults still drink far less caffeine per calorie than US-born White adults. Whatever coffee is in American life, a workplace ritual, a morning identity, it is the last thing to cross over. Fiber, saturated fat, potassium and folate mostly complete the trip in one generation. Coffee does not.

Fourth, body weight follows the same clock, at least for Asian immigrants. Their BMI gap at arrival is about 4.7 points below the White reference, the residence slope is 0.11 points per decade, and 30 years closes 7 percent of it. Age and sex standardized BMI is 25.0 for Asian immigrants in their first five years and 25.5 after thirty plus years. US-born Asian adults sit at 26.4, White adults at 29.3. Three decades in America barely move the number. Being born here moves it halfway.

## The question

How fast does an immigrant's diet converge to the US-born reference diet as years in the US accumulate, nutrient by nutrient? How does 30 years of residence compare with one generation? Which nutrients never converge? And do the actual foods on the plate tell the same story as the nutrient densities?

## The data

NHANES 2011-2018, four cycles pooled. 2011 is where I start because it is the first cycle with a non-Hispanic Asian category. Adults 20 to 79 with a reliable day-1 dietary recall and 500 to 6,000 kcal: 17,200 people. Asian foreign-born 1,919, Asian US-born 305, Hispanic foreign-born 2,871, Hispanic US-born 1,623, White US-born 6,257 as the reference, plus Black US-born and foreign-born groups in the model so the age curves are not forced through them.

Nutrients are densities per 1,000 kcal, so composition is separated from how much people eat. Ten nutrients: protein, sugar, fiber, saturated fat, sodium, potassium, alcohol, caffeine, calcium, folate. Calories and BMI are tracked separately. Years in the US comes from the NHANES recode in nine bands from under one year to 50 plus, using band midpoints.

The main model is survey-weighted regression with group effects, a separate years-in-US slope for foreign-born Asian and Hispanic adults, group-specific age curves, sex, and cycle. Gaps are evaluated at age 45. From each fit I take the arrival gap, the slope per decade, the linear years-to-close, the percent of the gap closed after 30 years, and the percent closed in the US-born generation. Uncertainty is a PSU bootstrap that resamples primary sampling units within cycle and stratum, 1,000 reps, which respects the NHANES design.

Headline medians run across nutrients with a non-trivial arrival gap, defined as at least 10 percent of the White reference level. That rule drops Asian protein, whose arrival gap is small, and Hispanic sugar, sodium, potassium and calcium, where Hispanic immigrants start close to the reference and percentages explode. Those rows are still in the data tables and the explorer.

## Findings

**1. The clock runs past a lifetime.** Median years-to-close is 85 years for Asian immigrants and 139 years for Hispanic immigrants. The fastest Asian nutrient is fiber at 65 years. Sugar takes 82, sodium 87, saturated fat 85, potassium 85, folate 78, alcohol 92, calcium 99, caffeine 112. For Hispanic immigrants, protein is fastest at 81 years, then saturated fat at 107, alcohol at 115, fiber at 163, folate at 183, caffeine at 219. These are linear extrapolations, so read them as clock speeds, not forecasts. The point is the order of magnitude. Nothing converges inside a working life.

![Assimilation clock](charts/02_assimilation_clock.png)

**2. Thirty years is a third. One generation is most of it.** Median percent of the arrival gap closed after 30 years of residence: Asian 35 percent (bootstrap 95% CI 28 to 42), Hispanic 22 percent (12 to 33). In the US-born generation: Asian 74 percent (53 to 90), Hispanic 88 percent (74 to 98). The generation effect is two to four times the 30-year effect, and the confidence intervals do not overlap for Hispanic immigrants.

![Thirty years vs generation](charts/01_thirty_years_vs_generation.png)

![Gap trajectory](charts/03_gap_trajectory.png)

**3. Coffee is the holdout.** Caffeine density at arrival sits about 70 mg per 1,000 kcal below the White reference of about 119 in both groups. Thirty years closes 27 percent of the Asian gap and 14 percent of the Hispanic gap. The US-born generation closes 41 percent in both. Standardized intake tells it plainly: about 108 mg per 1,000 kcal for White adults, 70 for US-born Asian adults, 77 for US-born Hispanic adults. Saturated fat, potassium and fiber, by contrast, close 74 to 97 percent in the Asian second generation. The diet assimilates. The coffee habit mostly does not.

**4. BMI keeps the same time.** Asian immigrants arrive about 4.7 BMI points under the reference and gain almost nothing with residence, 0.11 points per decade. Standardized BMI by duration bin: 25.0 under five years, 25.8 at five to ten, 25.2 at ten to twenty, 25.1 at twenty to thirty, 25.5 at thirty plus. US-born Asian adults are at 26.4. Hispanic immigrants are different. Their BMI starts near the reference, climbs 0.36 points per decade, and US-born Hispanic adults overshoot the White reference at 31.4 against 29.3. One group's weight story is generational. The other group's is generational plus residential, and it does not stop at the reference.

![BMI by duration](charts/05_bmi_by_duration.png)

**5. Calories converge slowest of all for Asian immigrants.** The arrival gap is about 356 kcal a day below the reference at age 45, the slope is about 19 kcal per decade, and the linear clock says 189 years. Thirty years closes 16 percent. The US-born generation closes 69 percent. Portion norms, like coffee, are sticky. Composition changes faster than quantity.

**6. The foods agree with the nutrients.** Age and sex standardized, per person per day, Asian foreign-born under ten years, then 20 plus years, then US-born, then White US-born. Pasta, rice and cooked cereals: 272, 189, 112, 34 kcal. Rice fades, but even the second generation eats more than triple the White level. Cured-meat sodium: 23, 63, 212, 213 mg. That one is a cliff, not a slope. The second generation lands exactly on the White number. Cheese sodium: 28, 55, 90, 164 mg, still climbing across generations. Legume fiber: 2.2, 1.4, 0.5, 0.8 g. The lentils and beans of the first generation are mostly gone by the second. If you run an ethnic grocery or a heritage food brand, this is your demand curve. First-generation demand is durable for decades. The cliff is generational, and it arrives on a schedule you can see coming in the age structure of your customer base, not in their years since landing.

![Food markers](charts/04_food_markers.png)

**7. Arriving as a child is halfway to being born here.** Among adults 25 to 54, standardized fiber density for Asian immigrants who arrived before 18 is 9.1 g per 1,000 kcal, against 11.1 for arrival at 18 to 29 and 11.6 for arrival at 30 plus. US-born Asian adults sit at 8.8, White adults at 7.9. Childhood arrival gets most of the generational jump for fiber. It does not for sodium, where child arrivals still sit at 1,969 mg per 1,000 kcal against 1,808 for US-born Asian adults and 1,680 for White adults, or for caffeine, where child arrivals are the lowest group of all. For Hispanic immigrants, child arrivals carry a BMI of 30.5 against 29.1 for arrival at 30 plus and 31.8 for the US-born. The window is childhood, and it is nutrient specific.

## What this means if you sell food

Segment by generation, not tenure. A customer who landed 25 years ago eats much more like a customer who landed five years ago than like their own US-born kids. Heritage categories, rice, legumes, the specific sodium sources of the home cuisine, have a first-generation demand base that decays at maybe a third per 30 years. That is a long, bankable tail. The growth and the churn both live in the second generation, where cured meat, cheese, alcohol and total calories jump toward, and sometimes past, the reference. And coffee is the strangest white space in the data. Two large populations, including their US-born children, sit 30 to 40 percent below White caffeine density. Either that is a taste that does not transfer, or it is a ritual nobody has sold properly yet. The data cannot tell you which. It can tell you the gap is still there after two generations, which is more than most market gaps can say.

## Caveats

This is cross-sectional. Years in the US is also arrival cohort, and earlier cohorts came from different places with different food. Asian immigrants who arrived in the 1980s are not the same population as those who arrived in the 2010s, and NHANES does not publish country of origin at a level that lets me separate cohort from duration. Age, duration and age at arrival are arithmetically linked, so separating them leans on the age-curve functional form. I show sensitivities for that reason. A shared age curve, the most conservative spec, puts the Asian 30-year median at 20 percent and the generational median at 50 percent. Adding education and income, using the day-2 recall, log years, or ages 35 to 64 all land near the main spec. The ordering never flips. Generation beats residence in every version.

US-born Asian adults are only 305 people, so their estimates carry wide intervals, which the bootstrap shows honestly. The White US-born reference is a measuring stick, not a target. Converging to it means eating more saturated fat and less fiber, which is assimilation, not improvement. Dietary recall is one day, self-reported, with the usual underreporting. Densities per 1,000 kcal blunt some of that, not all of it. And years-to-close extrapolates a linear slope far outside the data. Treat it as a speedometer reading. The speed is the finding.

## Reproduce

```bash
python3 src/01_fetch.py     # CDC/NCHS NHANES 2011-2018 XPT files -> data/raw/ (gitignored)
python3 src/02_analysis.py  # clock model, PSU bootstrap, bins, foods, sensitivities
python3 src/03_charts.py    # charts/
python3 src/04_explorer.py  # explorer.html
```

Slim person-level data and every result table are committed under `data/`, so the charts and explorer rerun offline. `explorer.html` lets you pick a nutrient and see both clocks side by side.

## Sources

- CDC / NCHS, National Health and Nutrition Examination Survey 2011-2018, demographics, dietary total nutrients day 1 and 2, individual foods day 1, and body measures files: https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DR1TOT_J.xpt and sibling cycle files listed in `src/01_fetch.py`
- NHANES demographics codebook, DMDYRSUS length of time in US recode and DMDBORN4 country of birth: https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/DEMO_C.htm
- USDA Agricultural Research Service, Food and Nutrient Database for Dietary Studies 2017-2018 documentation, Appendix H food code grouping by first two digits: https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2017_2018_FNDDS_Doc.pdf
