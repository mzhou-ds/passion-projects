# The HRV Illusion: Your Recovery Score Is Your Heart Rate, But Your HRV Rank Is Real

**Build #87 — biohacking — 2026-12-07**

Every morning, millions of people open a wearable app and read a single
number, their HRV, as a verdict on how recovered they are. The number is
sold as an independent window into the autonomic nervous system, something
deeper than heart rate. This build asks a simple question nobody in the
biohacking conversation has cleanly answered: how much of HRV is just heart
rate?

The answer turns out to depend entirely on which question you are asking.
Between people, HRV is a real, independent signal. Within one person, day
to day, it is mostly heart rate wearing a costume. Same number, two different
meanings, and wearables sell you the second one while implying the first.

## Why this would surprise someone who knows the field

HRV researchers know that HRV metrics are mathematically coupled to heart
rate. What has not been measured, in one dataset, is the split: how much of
HRV is heart rate *between* people versus *within* a person over time, and
what that split does to the two ways people actually use the number. The
finding is a clean dissociation. Your RMSSD compared with your peers is a
genuine physiological trait that survives heart rate adjustment. Your RMSSD
compared with yesterday is, in large part, just your heart rate moving. A
5 bpm lower morning heart rate mechanically lifts RMSSD about 26 percent,
with zero change in recovery. Nobody selling a recovery score mentions that.

## The data

PhysioNet Fantasia database: 40 healthy adults, 20 young (21 to 34 years)
and 20 older (68 to 85 years), each recorded for about 2 hours lying down
watching a film, with a research grade ECG at 250 Hz and expert beat
annotations. That is 79.1 hours and 278,548 heartbeats of gold standard
resting data, the closest thing to a clean laboratory version of a morning
wearable reading. No optical sensor noise, no motion artifact, no
proprietary black box. Just the heartbeat intervals.

## What I did

1. Built RR interval series from the expert annotations, keeping only
   intervals between two normal beats, in range, and without jumps over 20
   percent.
2. Computed the standard HRV metrics per subject (RMSSD, SDNN, pNN50) and
   per 5 minute window (926 windows), so the same data answers both the
   between person and the within person question.
3. Ran the regressions both ways: log RMSSD on resting heart rate across
   people, and log RMSSD on heart rate across windows inside each person.
4. Tested the famous age gap in HRV raw and after heart rate adjustment,
   and built a naive z scored "recovery score" to see what it correlates with.

Reproduce it: `pip install -r requirements.txt`, then
`python src/01_download.py`, `python src/analyze.py`, `python src/charts.py`.
Raw ECG files (292 MB) are not committed; the download script fetches them
from PhysioNet.

## Finding 1: Your recovery score is your heart rate in disguise

Inside one person, minute to minute, HRV tracks heart rate almost
mechanically. Across 926 five minute windows, the median within person
correlation between heart rate and log RMSSD is **-0.70**, and 95 percent of
subjects show a negative link. The pooled within person slope says a
**5 bpm drop in heart rate lifts RMSSD by 26 percent** all by itself.

That is the exact use case a wearable recovery score is built for: you,
compared with you yesterday. When your app says you are 25 percent more
recovered this morning, the most likely explanation is that your heart is
beating 5 bpm slower, because you slept in a cooler room, or you are still
half asleep, or you had one less coffee yesterday. The score is not lying
about your body. It is just mostly re-reporting your heart rate.

![Within person, HRV tracks heart rate](charts/03_within_person.png)

## Finding 2: Between people, HRV is real, and the age gap is not a heart rate artifact

Compare people with each other and the picture flips. Young adults average
**57.8 ms** RMSSD, older adults **26.8 ms**, a 2.14x gap. Older adults
actually have slightly *lower* resting heart rates (57.8 vs 62.4 bpm), so
adjusting for heart rate makes the gap *bigger*, 2.32x, not smaller. The
age gap in HRV is a genuine loss of beat to beat variability with age, not
something heart rate was causing. Heart rate was hiding part of it.

Within your own age group, heart rate is a strong predictor of HRV
(r = -0.59 young, -0.59 older; partial r = -0.59 controlling for age). Age
group alone explains 42 percent of the between person variance in log
RMSSD, heart rate alone explains 7 percent, and together they explain
62 percent, more than the sum, because the two suppress each other. The
pooled correlation of -0.26 that you get if you ignore age is an artifact,
and it is the reason this question has stayed muddy: the naive number
understates the link by more than half.

![Between people, HRV vs heart rate by age group](charts/01_rmssd_vs_hr.png)

![The age gap grows after heart rate adjustment](charts/02_age_gap.png)

![Variance decomposition](charts/04_variance_decomposition.png)

## Finding 3: A single morning RMSSD reading is four times noisier than your heart rate

Even lying still for two hours, RMSSD bounces around far more than heart
rate does. Across five minute windows inside one person, the median
coefficient of variation is **12.8 percent for RMSSD versus 3.2 percent for
heart rate**. A morning reading that moves 10 percent is, most days, noise.
Resting heart rate is the stabler, cheaper, and more honest daily number.
It is also free: you can take it with two fingers and a clock.

## Finding 4: The correction nobody applies

Divide RMSSD by mean RR interval and you get a heart rate corrected HRV.
The age gap survives that correction too (still 2.32x), which is the
strongest evidence in this dataset that the gap is physiological. Wearables
could report this corrected number tomorrow. None of the major ones do,
because the uncorrected number moves more, and a number that moves feels
like a number that means something.

## What to actually do with this

- **Stop chasing daily HRV.** A green or red morning is mostly your heart
  rate. If you want a daily readiness signal, use resting heart rate. It is
  stabler, it is the thing actually moving, and it costs nothing.
- **Use HRV the slow way.** Compare your average RMSSD over weeks with
  people your own age, or with your own average from a year ago. That is
  where the number carries real information, and it is the use case nobody
  markets, because it does not produce a daily notification.
- **If you build or buy a tracker, ask for heart rate corrected HRV.**
  RMSSD divided by mean RR interval is a one line change, and it is the
  difference between a metric and a costume.
- **Do not compare raw RMSSD across ages.** A 70 year old with an RMSSD of
  30 ms is not "less recovered" than a 25 year old at 60 ms. They are at
  different points on a curve that heart rate cannot explain away.

## An honest correction

I started this build expecting the headline to be simple: HRV is just heart
rate. The data said no, at least between people. The pooled correlation
looked weak, the age gap survived every adjustment, and the within age group
link was strong but not total. The real story is the split, and it is more
interesting than the headline I walked in with: the same number is a real
trait when you compare people, and a heart rate echo when you compare
mornings. I kept the finding the data gave me, not the one I wanted.

## Limitations

- Forty subjects, all healthy, all at rest, all supine. This is the clean
  laboratory case. Real wearable data adds motion, sleep stages, and optical
  sensor error, which would likely make daily HRV *noisier* than measured
  here, strengthening Finding 3, not weakening it.
- Two age bands with nothing in between (21 to 34 and 68 to 85), so the age
  effect is a contrast between groups, not a continuous curve.
- RMSSD is one HRV metric. SDNN shows the same pattern (heart rate explains
  only 4.5 percent of its between person variance pooled), and pNN50
  collapses with age (31.6 percent young vs 6.8 percent older), but frequency
  domain metrics (LF/HF) were not tested.
- Correlation is not causation, but here the mechanism is arithmetic as much
  as physiology: RMSSD is computed from RR intervals, so when intervals get
  longer, successive differences get room to grow. The within person slope
  is what you expect from that arithmetic plus real autonomic coupling.

## Sources

- PhysioNet Fantasia database (Iyengar et al., 1996), 40 records, version
  1.0.0: https://physionet.org/content/fantasia/1.0.0/
- Goldberger et al., PhysioBank, PhysioToolkit, and PhysioNet (2000).
- Task Force of the European Society of Cardiology and the North American
  Society of Pacing and Electrophysiology (1996), HRV measurement standards.
- Sacha (2014) and related work on the heart rate dependence of HRV
  metrics, for the known mathematical coupling this build quantifies.

## Files

- `src/01_download.py` — fetch the 40 Fantasia records from PhysioNet
- `src/analyze.py` — RR cleaning, metrics, regressions, all reported numbers
- `src/charts.py` — the four charts
- `output/subject_metrics.csv` — per subject HRV metrics (40 rows)
- `output/window_metrics.csv` — per 5 minute window metrics (926 rows)
- `output/regression_results.json` — every number quoted in this README
- `charts/` — the four figures
- `explorer.html` — interactive: plot your own resting HR and RMSSD against
  the 40 subjects, and see what a 5 bpm change does to your number
