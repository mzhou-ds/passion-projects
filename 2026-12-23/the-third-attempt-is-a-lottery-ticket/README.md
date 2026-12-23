# The Third Attempt Is a Lottery Ticket

Build #105 (fitness). What 7.9 million powerlifting attempts say about how
people actually price risk when the price is kilos.

Everyone who has watched a meet knows third attempts are gambles. Nobody had
priced the gamble. OpenPowerlifting records every attempt, and failed
attempts are stored as negative weights, so the full risk curve is sitting
there in the open. I took every raw, full-power meet entry from 2010 to 2026:
1,133,839 entries from 435,593 lifters, 7,908,177 attempts taken. Then I
asked a simple question. When a lifter chooses a weight, what are they
actually buying?

## The headline: the attempt sheet is a signal, not a plan

The choice itself carries information that the weight does not. The clearest
case is what happens after a miss. Miss your second bench, and you have two
options for the third: retake the same weight, or add weight anyway. Adding
weight sounds reckless. It works far better. Retaking a missed bench succeeds
34.9% of the time (142,994 cases). Adding 2.5 kg succeeds 51.0%. Deadlift is
the same story, 35.0% versus 49.9%. Squat too, 52.3% versus 63.0%.

That is not physiology. A heavier bar is not easier to lift. It is private
information. The lifter who adds weight after a miss usually missed on a
technicality, a command, a foot slip, a butt lift, and knows the strength is
there. The lifter who retakes is telling you the weight itself was the
problem. Coaches read this instinctively. Now it has a number on it, and the
number is huge, about 16 percentage points on bench.

![Retake paradox](charts/retake_paradox.png)

## The third bench is a coin flip, and it is priced like one

Make rates by attempt tell the structure of the sport. Openers are insurance:
88.3% squat, 91.6% bench, 95.1% deadlift. Thirds are lottery tickets: 66.2%
squat, 47.5% bench, 62.1% deadlift. The median lifter makes 7 of 9 attempts.
Only 15.6% go 9 for 9. Bombing out entirely is rare, 1.4% on squat, 1.3% on
bench, 0.5% on deadlift, because openers are chosen to make it rare.

The median third attempt is set at about 104% of the lifter's previous
competition PR, and roughly three quarters of thirds are PR attempts. So the
third attempt is mostly not about the total. It is a ticket on a number the
lifter has never done.

![Success by attempt](charts/success_by_attempt.png)

## Conservative thirds leave kilos on the platform

Here is the part that surprised me. Make rate barely falls as the third
attempt jump gets bigger. On deadlift, a jump of 2.5 to 3.5% over your
best-so-far succeeds 60.6% of the time. A jump of 9 to 12% succeeds 61.8%.
Even jumps over 12% succeed 60.4%. Squat is similar, 66 to 69% across almost
the whole range. Only bench punishes greed, sliding from about 51% to 37.5%.

Because the make rate is nearly flat, expected kilos keep rising with jump
size. A small deadlift third (under 1.5% jump) returns 1.2 kg in expectation.
A 7 to 9% jump returns 8.0 kg. The typical lifter jumps about 5%, which
returns about 6.0 kg. Read naively, lifters are under-jumping their thirds
by a lot.

Read carefully, part of that flat curve is the same private information from
the retake paradox. Big jumpers are disproportionately lifters having a good
day who sandbagged their second attempt. So the curve is an equilibrium
price, not a causal one. You cannot just add 10 kg to your third and keep
the 62% make rate. But the equilibrium still tells you something real: the
market for third attempts clears at a price where caution is expensive, and
the people who know they are strong that day are the ones collecting.

![Jump size and expected kilos](charts/jump_ev.png)

## The final deadlift is a tournament, and contenders pay for it

The deadlift third is the last lift of the day, which makes it the only
attempt where the standings are basically known. I reconstructed the
standings entering the final round for 438,932 lifters in classes of three or
more (same meet, sex, weight class, federation, and division), and measured
how many kilos each lifter needed to pass the next rival.

Two things show up. First, jumps bunch at exactly enough. Among lifters
within 2.5 to 20 kg of the next rival, 13.3% choose a jump that exactly ties
the rival's total, about 15% more mass than a smooth curve through the
neighboring values would predict, and the single most common choice is
exactly enough plus 2.5 kg, the smallest jump that passes outright. This is
tax-bunching behavior in a singlet. People optimize to the threshold.

Second, contenders miss more than the hopeless. Lifters within 10 kg of a
place make their final deadlift 54.7% of the time. Lifters more than 20 kg
back, with no place realistically at stake, make theirs 63.0%, despite
jumping slightly more in percentage terms (median 5.0% versus 4.8%). The
hopeless are buying a PR ticket at a fair price. The contenders are forced
to buy a specific number, set by someone else's total, and specific numbers
are overpriced. Already ahead of everyone? 58.3%. You are buying a PR ticket
too, but a greedier one.

![Tournament deadlift](charts/tournament_deadlift.png)

## Elites gamble the deadlift and protect the bench

Split third attempts by Dots score and the lifts run in opposite directions.
Bench thirds get safer as lifters get better, 44.0% under 250 Dots up to
58.4% over 450. Deadlift thirds get riskier, 75.0% under 250 down to 53.0%
over 450. Squat is flat. Experience does the same thing: first-meet lifters
make 68.7% of deadlift thirds, lifters with eight or more meets make 54.3%,
while their bench thirds improve from 46.4% to 53.4%.

That is the tournament logic compounding. The better you are, the more your
final deadlift is about placing, and placing is a threshold you do not
control. Bench, safely in the middle of the day, rewards precision, and
elites are precise. Women make deadlift thirds at 67.3% versus 59.5% for
men, and bench thirds at 45.6% versus 48.5%. Whether that is risk
preference, class depth, or attempt coaching, the gap is not small.

![Dots gradient](charts/dots_gradient.png)

## Can you predict a made third?

A gradient boosting model on 2.53 million third attempts (jump size, weight
versus prior PR, whether the first two attempts were made, sex, age,
bodyweight, Dots, meet experience, year, lift) gets AUC 0.66 against 0.63
for logistic regression, and it is well calibrated. The strongest signals
are which lift it is and whether the second attempt was made. Jump size
matters surprisingly little once you know the rest, which is the retake
paradox wearing a model's clothes. A third of the outcome is just not in the
sheet. It is in the lifter's head, which is exactly why their choices leak
so much information.

Thirds are also slowly getting safer. Bench thirds went from 43.2% in 2010
to about 49 to 50% in 2024 and 2025, squat from 61.4% to about 67%.
Deadlift thirds drifted the other way, 63.0% to about 61%. Better attempt
coaching everywhere except the one lift where the tournament keeps raising
the price.

![Era and model](charts/era_and_model.png)

## What I would do with this

If you coach or lift, three rules fall out. After a technical miss, trust
the lifter who wants to add weight. The data says they know something. If
your third is not for a place, jump bigger than feels comfortable, because
caution is the expensive option at equilibrium prices. And if your third
deadlift is for a place, recognize you are paying a contender's premium of
roughly 8 percentage points of make probability. Sometimes the place is
worth it. Just know the price before you call the weight.

## Methods and traps

Data: OpenPowerlifting nightly bulk CSV (4,100,791 rows in the file),
filtered to raw full-power entries from 2010 on. Two traps mattered. About
76,363 rows are the same lifter entered twice at one meet, in the Open and
an age division. Left in, they manufacture a fake cliff where attempts at
exactly 100% of your prior PR succeed 80% of the time, because the "prior"
is the same day's lifting. Deduped on name, sex, date, and meet, and prior
PRs only count meets at least 30 days earlier. The cliff vanishes, which is
how you know it was fake.

Tournament standings use totals entering the final deadlift round, so a
rival's own third attempt is not known yet, same as it is on the platform.
Ties in total are broken by bodyweight in most federations, which is part
of why exactly-enough jumps bunch where they do. Name matching is by exact
name and sex, so lifters who change names or federations split into two
histories. That adds noise to the prior-PR and experience cuts, and if
anything understates the experience effects.

## Reproduce

```bash
python3 src/01_fetch.py      # downloads the OpenPowerlifting zip to data/raw/
python3 src/02_analysis.py   # writes data/*.csv and data/summary.json
python3 src/03_charts.py     # writes charts/*.png
```

Needs pandas, numpy, matplotlib, scikit-learn. `OPL_CSV` can point
`02_analysis.py` at an existing copy of the CSV.

Sources: OpenPowerlifting, https://openpowerlifting.gitlab.io/opl-csv/
(attempt-level results, failed attempts as negative weights). Dots is the
standard bodyweight-adjusted score computed by OpenPowerlifting.
