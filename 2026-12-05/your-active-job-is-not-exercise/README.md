# Your Active Job Is Not Exercise

**70 percent of employed Americans meet the activity guideline. Only 43 percent meet it on leisure alone. The other 28 percent are counting work as exercise, and their bodies disagree. Every 500 MET-minutes a week of leisure activity buys a slower resting pulse, higher HDL, and a smaller waist. The same 500 minutes at work buys nothing. On blood pressure, it buys slightly the wrong thing.**

*Musing with Mike · 2026-12-05 · Topic: fitness · Build #86*

## Why this would surprise someone who knows the field

Everybody who knows fitness knows the guideline: 150 minutes of moderate activity a week, and it does not matter where it comes from. The guidelines count work, transport, and leisure the same. That is the settled take, and occupational epidemiology has been quietly disagreeing with it for years. The physical activity paradox, that heavy occupational activity does not protect the heart the way leisure activity does, is established in European cohorts of manual workers. But nobody had put a number on it in the US population, across the full range of jobs, with the actual biomarkers and the actual dose-response curves. So I did, in NHANES 2011-2014, with mortality follow-up through 2019.

Three things in here would surprise a coach, and one would surprise an epidemiologist. First, the gap is not subtle. Leisure activity predicts a fitter heart at every dose, work activity predicts nothing at any dose, and the difference is significant at p < 0.001 on pulse, waist, BMI, metabolic risk, and self-rated health. Second, the work group is not underdosed. The median person with any work activity logs 3,600 MET-minutes a week, nearly four times the median leisure-active person, and the top work group logs 9,420. Volume is not the constraint. Third, blood pressure goes the wrong way: work activity is associated with slightly higher systolic pressure, in every robustness check, while leisure activity is flat. The epidemiologist surprise is the size of the misclassification: 28 percent of employed Americans, more than one in four, meet the guideline only because work counts. The guideline is not measuring what it claims to measure for a quarter of the workforce.

## The question

Does a minute of physical activity buy the same health whether it happens at work or at play? And how many Americans look active only because the guideline counts work?

## The data

**The survey.** NHANES 2011-2014, two cycles pooled, public files from CDC. Employed adults 20-69 with a complete physical activity questionnaire: 5,978 people, of whom 5,144 have complete core biomarkers (sample A) and 5,295 link to mortality records (sample B). Survey weights (WTMEC2YR/2) for the population percentages.

**The exposure.** The GPAQ-based activity questionnaire splits activity into three domains: work (vigorous and moderate), transport (walking and cycling), and leisure (vigorous and moderate recreational). Minutes per week times 8 METs for vigorous and 4 for moderate. One guideline-equivalent is 500 MET-minutes a week. The three domains are nearly uncorrelated (r = 0.05 for work vs leisure). People do not trade one for the other.

**The outcomes.** Resting pulse and systolic blood pressure (exam), BMI and waist (exam), HbA1c, HDL, total cholesterol (labs), fasting triglycerides and glucose (fasting subsample, n = 2,453), a five-item metabolic risk count, self-rated health, and all-cause and cardiovascular death through December 31, 2019 (NCHS public-use linked mortality file, 122 deaths, median follow-up 83 months).

**The models.** OLS with robust standard errors for biomarkers, adjusted for age, sex, race, education, income-to-poverty, smoking, alcohol, baseline cardiovascular disease and cancer, and BMI (except in the BMI and waist models). Cox proportional hazards for mortality with the same covariates. Everything is pre-registered in `src/03_analysis.py` before the key test ran, including the null I was willing to accept.

## Finding 1: a quarter of the workforce is active only on paper

Survey-weighted, 70.5 percent of employed Americans meet the 500 MET-minute guideline on total activity. Only 42.6 percent meet it on leisure activity alone. The 27.9-point gap is people who clear the bar only because work counts. And 40.6 percent report zero leisure-time activity in a typical week. Work supplies about a third of all activity at the person level, and 68 percent of all MET-minutes in aggregate, because the work-active minority logs enormous volumes. The median person with any work activity does 3,600 MET-minutes a week. The median person with any leisure activity does 960.

![Guideline gap](charts/fig1_guideline_gap.png)

## Finding 2: the same 500 minutes buys a different body

Per 500 MET-minutes a week, leisure activity is associated with a resting pulse 0.40 beats per minute lower, HDL 0.30 mg/dL higher, waist 0.51 cm smaller, and BMI 0.12 lower. Work activity is associated with none of those things. The leisure-minus-work difference is significant at p < 0.001 for pulse, waist, BMI, metabolic risk count, and self-rated health, and p = 0.0001 for HDL. Fasting triglycerides follow the same pattern (about 1 percent lower per 500 leisure MET-minutes, p for the difference = 0.014). The one marker where work activity is not merely neutral is systolic blood pressure: work activity is associated with slightly higher pressure, up 0.04 mmHg per 500 MET-minutes, while leisure is flat. Small, but it points the wrong way, and it survives every check.

![Coefficients](charts/fig3_coefficients.png)

## Finding 3: leisure has a dose-response. Work is flat at every dose.

Adjusted resting pulse falls steadily with leisure activity: 73.0 bpm at zero, 73.1 at 1-499, 72.2 at 500-999, and 71.5 at 1,000+ MET-minutes a week. With work activity it is 72.5, 72.8, 72.9, and 72.4. Flat. HbA1c shows the same shape in miniature: 5.66 percent at zero leisure, 5.56 at 1,000+, while work does not move it at all. The raw means tell the same story without any adjustment: people doing 1,000+ leisure MET-minutes a week have a resting pulse of 70.4 against 73.4 for people doing no leisure. People doing 1,000+ work MET-minutes sit at 72.5 against 72.3 for people doing no work activity. Nothing.

![Dose-response](charts/fig2_dose_response.png)

## Finding 4: even at twice the volume, the work group is not healthier

Take the top third of the population by total activity and split it by where the activity comes from. The work-dominant group (n = 1,246) logs a median of 9,420 MET-minutes a week. The leisure-dominant group (n = 504) logs 5,040. Nearly twice the volume, and the work group is worse on every marker measured: pulse 1.46 bpm higher, waist 1.91 cm larger, HDL 1.89 mg/dL lower, self-rated health 0.21 points worse on a five-point scale. Only the self-rated health gap clears zero statistically, so read the rest as direction rather than proof, but the direction is uniform, and it holds while doing almost double the activity. Volume is not the explanation. The kind of activity is.

![Equal total](charts/fig4_equal_total.png)

## Finding 5: the checks all point the same way

Nine robustness checks, same answer. Among people with no baseline cardiovascular disease or cancer, the divergence is undiminished (pulse: leisure -0.41, work -0.01), which is the strongest available answer to reverse causation, the worry that sick people simply do less leisure activity. It holds at age 40-69, in men and women separately, after adjusting for sitting time, with survey weights, after dropping the top 1 percent of work reporters, and using vigorous minutes only, where the leisure advantage is largest (pulse -0.56). The work coefficient on systolic pressure stays positive in every single check. Nothing I threw at it moved the work coefficient off zero in the healthy direction.

## Finding 6 (the honest null): mortality is underpowered, and two markers do not move

With 122 deaths, the adjusted mortality analysis cannot settle anything. Leisure activity has a hazard ratio of 0.99 per 500 MET-minutes a week (p = 0.31), work activity 1.00 (p = 0.83). Cardiovascular death, 36 events, is likewise null for both. The raw survival curves look dramatic, leisure-only at 98.7 percent alive at eight years against 96.1 for work-only, log-rank p = 0.002, but the groups are not comparable: the work-only group is far poorer (median income-to-poverty 1.8 against 3.8) and sicker at baseline (4.6 percent with prior cardiovascular disease against 1.9). The adjusted model is the honest test, and it is null. Do not quote the raw curves without the confounding. Likewise, HbA1c, total cholesterol, and fasting glucose show no association for either domain in the linear models. Leisure activity is not a panacea. It is a better predictor of a fit heart and waistline than work activity is, and that is the claim.

![Mortality](charts/fig6_mortality_hr.png)

![Survival](charts/fig5_km.png)

## What this is worth to someone deciding

If you sit at a desk, none of this changes your training. It changes how you count. A warehouse shift, a construction day, a nursing shift, they are real work and real fatigue, but they are not a workout, and the guideline that says they count is flattering a quarter of the workforce into thinking they are covered. The fix is not to move less at work. It is to stop letting work minutes fill the exercise column. Ten minutes of vigorous leisure activity a day, which is about 500 MET-minutes a week, is the dose where the pulse and waist curves start to bend. That is a run, a pickup game, a hard bike ride, not a step count at work.

For the people who design wellness programs and insurance incentives, the mispricing is the point. Step counts and active minutes treat all movement as one commodity. The market already knows better: the device on your wrist counts a roofing shift and a tempo run the same, and your heart does not. The next version of the guideline, or the next wellness product, that separates the two will be measuring something real for the first time.

## Methods, reproducibility, and limits

Run `src/01_fetch.py` (downloads the NHANES XPT files and mortality linkage from CDC), then `02_clean.py`, `03_analysis.py`, `04_checks.py`, `05_charts.py`. Python 3.12, pandas, numpy, scipy, matplotlib, lifelines. One environment note: the system pip is externally managed (PEP 668), so lifelines was installed into a project venv with `--system-site-packages`; see `requirements.txt`. Raw XPT files are not committed (52 MB); `data/analytic.csv` is the cleaned analytic file, and `data/results.json` / `data/checks.json` hold every number in this README.

Limits, stated plainly. Activity is self-reported through the GPAQ questionnaire, which overstates volume; the comparison across domains is the finding, not the absolute minutes. Biomarkers are cross-sectional, so the direction of causation is not proven, though the healthy-only check weakens the reverse-causation story. The sample is employed adults 20-69 in 2011-2014; the gig and remote-work economy has shifted since. CRP was not released as a standalone file in these cycles, so there is no inflammation marker. Mortality follow-up is short and the event count is small. Survey weights are used for population percentages; regressions are unweighted with covariates, which is standard analytic practice for NHANES, and the survey-weighted check gives the same answer.

## Sources

- NHANES 2011-2012 and 2013-2014 public files (CDC): DEMO, PAQ, OCQ, BMX, BPX, BIOPRO, GHB, HDL, TRIGLY, GLU, SMQ, MCQ, ALQ, HSQ. https://wwwn.cdc.gov/nchs/nhanes/
- NCHS public-use linked mortality files, follow-up through December 31, 2019. https://ftp.cdc.gov/pub/health_statistics/nchs/datalinkage/linked_mortality/
- Holtermann et al., the physical activity paradox (occupational vs leisure-time activity and cardiovascular risk), Br J Sports Med 2018 and related reviews, for the hypothesis, not for any number in this build.
- GPAQ analysis guide (WHO) for the MET assignments: vigorous 8 METs, moderate and transport 4 METs.
