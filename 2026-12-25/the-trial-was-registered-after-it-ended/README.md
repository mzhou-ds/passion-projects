# The Trial Was Registered After It Ended

**"Clinically studied" is doing a lot of work on a supplement label. I pulled
every ClinicalTrials.gov record since 2018 for 16 molecules on the biohacking
shelf, from NMN and urolithin A to ashwagandha and berberine, and compared
them with five prescription drugs in the same registry. Industry supplement
trials are the worst citizens in the building. 57% were registered after the
trial had already started. 24% were registered after primary completion,
which is the date the main result is measured. And of the ones that finished
at least two years ago, only 10% have posted results. Industry pharma trials
post 45%. The NCT number is a marketing asset. The results are optional.**

*Musing with Mike · 2026-12-25 · Topic: biohacking · Build #107*

Every supplement pitch eventually lands on the same sentence. Clinically
studied. Sometimes there is an NCT number under it, which looks like proof.
The number means a trial was registered on ClinicalTrials.gov. Registration
is supposed to happen before the first person enrolls. That timing is the
whole point. You write down what you will measure before you know the answer,
so you cannot quietly swap the endpoint later.

I wanted to check whether the biohacking shelf actually plays by that rule,
and what happens to the results afterward. So I downloaded 5,777 trial
records from the ClinicalTrials.gov API on December 25, 2026. The supplement
cohort is 16 molecules people buy over the counter: a core longevity set (NMN,
nicotinamide riboside, resveratrol, spermidine, urolithin A, fisetin) and a
wider shelf (ashwagandha, berberine, tongkat ali, quercetin,
alpha-ketoglutarate, N-acetylcysteine, astaxanthin, curcumin, collagen
peptides, creatine). The control cohort is five modern prescription drugs
that live under FDA reporting rules: semaglutide, tirzepatide, empagliflozin,
dapagliflozin and rosuvastatin. The main analysis keeps interventional trials
that started in 2018 or later, after the FDAAA final rule took effect.
That leaves 3,173 trials: 1,351 supplement and 1,822 pharma.

**Try it:** open [`explorer.html`](explorer.html). Filter by cohort, sponsor
or molecule and watch the registration lag and results rate move.

## Why this would surprise someone who knows the field

Everyone who follows this space knows supplement evidence is thin. That is
not the finding. The finding is the direction of the sponsor effect. In
pharma, industry is the most accountable sponsor in the registry. In
supplements, industry is the least. The same kind of sponsor flips behaviour
depending on whether a regulator can punish silence. I have not seen that
inversion measured before, and it changes how you should read a label. A
company-run supplement trial is not a weaker version of a company-run drug
trial. It is the opposite incentive wearing the same costume.

The second surprise is what predicts results posting. It is not the molecule.
It is not really the sponsor either, once you control for the mechanism. It
is one checkbox in the registry record: is this an FDA-regulated drug trial?
Among completed trials that owe results, FDA-regulated supplement trials post
62% of the time and non-regulated ones post 5%. Pharma shows the same split,
55% against 9%. In a logistic regression on 1,280 due trials, the FDA flag
carries an odds ratio of about 16. The supplement and industry terms shrink
to noise once the flag is in the model. Accountability follows the checkbox,
and only 9% of industry supplement trials have it checked.

## Findings

**1. A quarter of industry supplement trials were registered after they
finished measuring.** 117 of 204 industry supplement trials (57%) were first
posted after the start date, and 43 of 182 with a primary completion date
(24%) were first posted after that date. Industry pharma trials run 37% and
8%. Academic supplement trials run 48% and 18%. The median industry
supplement trial is registered 7 days after it starts. The median industry
pharma trial is registered 6 days before. One in five industry supplement
trials was registered more than 180 days late. A trial registered after
primary completion cannot do the one job registration exists for. The
endpoint was chosen, or at least revealed, with the data already in hand.

![Registration lag](charts/02_registration_lag.png)

**2. The results mostly never show up.** Take completed trials whose primary
completion was at least two years ago, so every reporting deadline has long
passed. Industry supplement trials have posted results for 10 of 98 (10%).
Academic supplement trials post 55 of 345 (16%). Industry pharma posts 143
of 321 (45%). At the pharma industry rate, the supplement industry would
have about 37 more posted result sets than it does. Counting people instead
of trials makes it starker. Results exist for trials covering 77% of enrolled
participants in due industry pharma trials, and 17% in due industry
supplement trials. For the core longevity set alone, industry posting drops
to 1 of 26 due trials (4%).

![Results posted](charts/01_results_posted.png)

**3. The checkbox is the mechanism.** Results posting splits almost perfectly
on the FDA-regulated-drug flag in both cohorts, which is what you would
expect if the FDAAA reporting mandate is the thing doing the work and
everything outside it is voluntary. Industry supplement trials are the group
least likely to carry the flag (9%, against 56% for industry pharma), because
a supplement trial usually is not an FDA drug trial. So the structure is
simple. The claim on the label borrows the credibility of the registry. The
obligation that makes the registry credible does not apply.

![FDA flag](charts/03_fda_flag.png)

**4. The trials are also too small to see plausible effects.** Median
enrollment is 54 for industry supplement trials and 48 for academic ones,
against 111 for industry pharma. At 80% power in a two-arm trial, the median
industry supplement trial can only detect a Cohen's d of 0.76 or larger. That
is a large effect, bigger than most drugs deliver on most endpoints. 85% of
industry supplement trials can only detect d above 0.5. So even when a result
does appear, the design was mostly capable of finding something huge or
nothing. Small, late-registered and unpublished is a bad combination. It is
also exactly the combination that produces a steady supply of positive
headlines, because the nulls have nowhere they have to go.

![Detectable effect](charts/04_detectable_effect.png)

**5. The molecule table has heroes and ghosts.** Nicotinamide riboside is the
honourable exception on the shelf: 29% registered after start, 3% after
primary completion, 36% of due trials with results. It is also mostly
academic, with industry sponsoring only 6% of its trials. Fisetin looks
similar on a small base. At the other end, berberine has 38 due trials and
zero posted results, ashwagandha registers 32% of trials after primary
completion with 6% posting, and urolithin A has 12 due trials with zero
posted. The largest single industry supplement sponsor in the set, Amazentis
SA, has 14 trials since 2018 and none with results in the registry, 9 of
them completed and due. Tirzepatide is the control-group ideal: 0.5%
registered after primary completion and 81% of due trials posted.

![Per molecule](charts/05_per_molecule.png)

**6. It is not getting better, and the registry itself is going stale.** The
share of supplement trials registered after start sits near 50% for every
start year from 2019 to 2025, with no downward trend. 18% of supplement
trials in the main set sit in UNKNOWN status, meaning the record has not
been verified in over two years, against 11% for pharma. Subjective scale
endpoints show up in 21% of supplement trials and 3% of industry pharma
trials, while hard clinical endpoints show up in 2% of industry supplement
trials. None of this is fraud. It is a market where the cheap signal, an NCT
number and the words "clinically studied," is rewarded, and the expensive
signal, a pre-registered trial with posted results, is not required by
anyone.

![Era trends](charts/06_era_trends.png)

## What I would do with this

If you buy supplements, run a three-question screen on any "clinically
studied" claim. Was the trial registered before it started? Compare the
first-posted date with the start date on the registry page. Are results
posted on the registry itself, not just in a press release or a journal
abstract? And is enrollment big enough that a plausible effect could show up,
which in practice means well over 100 people for anything subtle? Most
industry supplement trials fail at least two of the three.

If you run a marketplace or a brand, the opportunity is the gap. A verified
badge that required prospective registration and posted results would be
cheap to check against the public API and almost nobody on the shelf could
claim it today. That scarcity is the point. The first platform to price the
difference between an NCT number and actual accountability owns a trust
signal the incumbents cannot copy without changing how they run trials.

## Methods and limitations

Data: ClinicalTrials.gov API v2, downloaded 2026-12-25, intervention-name
search per molecule, deduplicated by NCT ID. Raw records are in
`data/trials.csv.gz`. Main set: interventional, start date from 2018-01-01
to the snapshot. Registration lag is first-posted date minus start date.
"Due" means status COMPLETED with primary completion at least 12 months
before the snapshot, matching the FDAAA results deadline; the two-year cut
is the stricter version used in the headline chart. Detectable effect uses
d = 5.6 / sqrt(n) for two equal arms at 80% power. Endpoint taxonomy is
keyword matching on primary outcome text, multi-label, so shares are
approximate. Full numbers, including sensitivity cuts for the core longevity
set and all years, are in `findings.txt`.

Limitations worth naming. Results can exist in journals without being posted
to the registry, so "no results posted" means no registry results, not proof
nothing was ever published. It is still the right measure for accountability,
because the registry is where the obligation lives and where a buyer can
check. Start and completion dates are sponsor-reported and sometimes
month-precision. Intervention search can catch combination products and
off-label clinical uses, especially for N-acetylcysteine and curcumin, which
is why the core longevity sensitivity cut matters. It points the same way,
only stronger. Enrollment mixes actual and estimated counts. The
FDA-regulated flag is sponsor-reported. And the pharma control is five
metabolic drugs, not all of pharma. A broader control would move the levels.
It would not flip the inversion, because the inversion is driven by the
reporting mandate, and that is visible inside both cohorts.

## Reproduce

```
pip install -r requirements.txt
python3 src/download.py
python3 src/analyze.py
python3 src/charts.py
python3 src/explorer.py
```

Sources: ClinicalTrials.gov API v2 (clinicaltrials.gov/api/v2/studies);
FDAAA 801 results-reporting requirements and the 2016 final rule, via
ClinicalTrials.gov's own reporting guidance.
