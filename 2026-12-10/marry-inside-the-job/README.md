# Marry Inside the Job

**Build #92 · relationships · 2026-12-10**

In California, the single most common couple is two software developers.
Not a developer and a teacher. Not a developer and a nurse. Two developers,
about 25,500 couples where both partners work. That is nearly double the
next most common pairing in the state.

I live in San Francisco and work in tech, so part of me expected this. What
I did not expect is how general it is. Across the whole country, people
marry inside their exact job at close to nine times the rate random pairing
would produce. And the jobs where it happens most are not the ones the
"meet at work" story would pick first.

## Why this would surprise someone who knows the field

Everyone knows assortative mating is real. People match on education, race,
religion and income. The standard story is sorting: similar people end up in
similar places, so of course they pair up.

This build puts a number on the job itself, occupation by occupation, and
then takes the sorting story apart. I built every householder couple in the
2024 American Community Survey, kept the 369,404 couples where both partners
work, and asked how often the two detailed occupation codes are identical.
Then I computed how often that would happen under random pairing, first
nationally, then within state, then within state and age band, then within
state, age band and both partners' education levels. If sorting explained
the pattern, the expected rate would climb toward the observed rate. It
climbs from 0.59 percent to 0.92 percent. The observed rate is 5.1 percent.
Sorting is real and it is small. Something about the job itself is doing the
work: shared training pipelines, shared workplaces, shared schedules, and
in a lot of cases a shared family business.

The ranking is the other surprise. The most self-marrying women in America
are farmers. The second group is software developers, ahead of physicians.
Dentists marry dentists at 119 times the random rate. Manicurists beat
everyone on lift, at 210 times. Nobody's dating-market model has nail
salons at the top. The data does.

## The headline findings

**1. One in twenty working couples has the exact same job. Random pairing
predicts one in 170.**

Among opposite-sex couples where both partners work, 5.1 percent share the
same detailed occupation code, out of roughly 530 codes. Random pairing
given how common each job is among men and women predicts 0.59 percent.
That is 8.7 times the random rate. Credit geography, age and education
sorting and the benchmark only rises to 0.92 percent, so the rate is still
5.5 times what sorting alone produces.

Loosen the definition and it grows fast. 13.4 percent of couples work in
the same broad occupation group. 11.5 percent work in the same industry.
Among couples where both partners have a degree, 8.6 percent studied the
exact same field.

![Observed vs expected](charts/chart2_decomposition.png)

**2. Farmers first, software developers second, physicians third.**

Among coupled women who work, 45.5 percent of farmers and ranchers have a
partner who is also a farmer or rancher. For software developers it is
33.4 percent, and in California it is 44.2 percent. Physicians are at
32.0 percent. Clergy and police officers are both at 26 percent. Dentists
are at 22.7 percent, lawyers at 18.4 percent, professors at 14.8 percent.

For men, the top of the list is housekeeping cleaners at 35.3 percent,
then physicians at 30.3 percent and registered nurses at 29.0 percent.
Male elementary school teachers are at 21.3 percent. The pattern to notice
is the minority-sex effect. The rarer your sex is in your job, the more
likely your partner does that job, because the pool on the other side is
deep. Only 3.0 percent of male police officers have a police officer
partner. For female police officers it is 26.1 percent. Same job, same
lift, completely different lived experience.

Lift tells the other half of the story. It asks how much more often the
pairing happens than the job's size predicts. Manicurists and pedicurists
lead at 210 times the random rate, with 16.5 percent of coupled women in
the job partnered with a man in the same job, in a trade where men are
almost absent. Veterinarians are at 201 times. Dentists are at 119 times.
Physicians are at 42 times. Software developers are at 14.6 times. These
are closed worlds: long shared training, small professional communities,
and often a practice or a salon the couple runs together.

![Most self-marrying jobs](charts/chart1_top_share.png)

**3. The most common couples in America are mostly same-job couples.**

Rank every man-job and woman-job combination by how many couples it
contains. The top four are manager and manager, physician and physician,
software developer and software developer, and elementary teacher and
elementary teacher. Seven of the top ten pairings are the same job twice.
The big unlike pairings, like a manager with a teacher or a truck driver
with a nurse, are common because both jobs are common. Their lift sits
near 1, which means they happen at almost exactly the random rate.

The unlike pairings with real lift are mostly adjacent jobs. Landscaping
workers with housekeeping cleaners run at 7.0 times random. Construction
laborers with housekeeping cleaners at 5.3 times. Secondary teachers with
elementary teachers at 3.2 times. Firefighters with registered nurses at
2.3 times, and police officers with registered nurses at 1.7 times. Shift
work seems to marry shift work.

![Most common couple types](charts/chart4_top_pairs.png)

**4. Apps and remote work did not kill it. If anything, remote work is
where it concentrates.**

Couples who married in 2020 to 2024 share a job 5.0 percent of the time.
Couples who married in the 1990s are at 5.2 percent. Under 45, recent
marriage cohorts actually run a little higher than the 2000s cohort. Three
decades of dating apps and the rate has not moved.

The work-from-home split is stranger. When both partners work from home,
9.7 percent have the same job. When neither does, 5.3 percent. When
exactly one does, 3.1 percent. Both-remote couples are only 5.8 percent
of working couples, but they are the most occupationally identical group
in the data. Remote work did not dissolve the job as a mating pool. The
people who can both do it from the couch are heavily drawn from the same
small set of laptop jobs, and they found each other anyway.

![Cohort and age](charts/chart3_cohort_age.png)

**5. California is the most same-job state in the country.**

6.7 percent of California's working couples share an occupation, the
highest of any state, ahead of Nevada at 6.5 percent and Washington at
6.0 percent. Louisiana is lowest at 3.7 percent. The map is basically a
map of concentrated industries. Tech in California and Washington, gaming
and hospitality in Nevada, finance and media in New York at 5.6 percent.
Where one industry dominates a place, it also dominates the dating pool.

Same-sex couples run higher still, at 7.2 percent same-job, against
5.1 percent for opposite-sex couples. Some of that is arithmetic, since
both partners draw from the same sex's occupation pool. The degree-field
numbers rhyme with the job numbers. 37.8 percent of men with a nursing
degree have a partner with a nursing degree. For women it is electrical
engineering at 32.2 percent and computer science at 25.7 percent. The
pipeline starts in the classroom, years before the workplace.

**6. Same-job couples earn more, and it is not just the doctors.**

Median combined wages are $130,000 for same-job couples against $122,000
for everyone else. In a regression of log household wages on same-job
status with age, both partners' education and state fixed effects, the
same-job coefficient is 6.4 percent. I would not call that a causal
premium. Closed professions pay well, and two people in one closed
profession stack two of those paychecks. But the household economics are
real either way. These couples have correlated incomes, correlated
schedules and correlated layoff risk. One industry shock hits both
paychecks at once.

## The operator takeaway

A job is not just a paycheck. It is a dating market with a membership
list, and the membership is the product. Universities, hospitals, law
firms, police departments, dental schools and tech campuses are all running
a matchmaking business on the side, whether they know it or not. The
people who design dating products mostly compete on the size of the pool.
This data says the pool that actually produces couples is narrow, shared
and repetitive. Repeated contact inside a small world beats a large
catalogue of strangers, and it has kept beating it through the entire app
era.

For anyone building in this space, the mispricing is context. A product
that recreates the conditions of the residency program or the engineering
org, a bounded group with a shared identity and a reason to keep showing
up, is copying the mechanism that produces a third of female software
developers' partners. A bigger swipe stack is copying the mechanism that
produces pairings at the random rate.

## What I built

1. **Couples file.** ACS 2024 1-year PUMS person records (3,422,888
   people). Householders (RELSHIPP 20) matched to spouses and partners
   (21 to 24) inside the same household: 770,115 couples. Main sample
   keeps couples where both partners are employed with a coded
   occupation: 369,404 couples, about 37.4 million weighted.
2. **Random-pairing benchmarks.** Expected same-occupation share from the
   sex-specific occupation marginals, recomputed within state, state by
   age band, and state by age band by both partners' education cells.
3. **Occupation rankings.** For every detailed occupation and sex: share
   whose partner has the same job, expected share, and lift. Full table
   in `output/occupation_homogamy_by_sex.csv`, searchable in
   `explorer.html`.
4. **Pair matrix.** Every man-job by woman-job combination with counts
   and lift, in `output/top_couple_pairs.csv`.
5. **Cuts and models.** Relationship type, age, marriage cohort, work
   from home, state, degree field, plus a wage regression and a linear
   probability model for same-job status.

## Methods and caveats

Couples are householder couples only. A couple living in someone else's
household, like adult children living with parents, is not counted as a
couple here. Occupation is the current job, not the job at meeting, so
some of this is convergence after pairing up: joining a partner's trade,
working in the family business, retraining into the same field. That
mechanism is part of the story, not a flaw in it, but it means the numbers
are not purely about where people meet. Both partners must be employed, so
retired and single-earner couples are out. "Other managers" is a broad
Census bucket, which inflates manager-and-manager counts. Weights are the
partner's person weight, the standard approximation for couple-level work
in PUMS. Standard errors in the regressions use weights rescaled to the
sample size.

## Reproduce

```bash
pip install -r requirements.txt
python3 src/fetch_data.py      # downloads ACS 2024 PUMS (~650 MB) into data/raw/
python3 src/analyze.py         # writes output/ and charts/
python3 src/make_explorer.py   # writes explorer.html
```

Sources are listed in `SOURCES.md`.
