# Canadians Apologize 4x More in Parliament. Mostly They Are Demanding One.

**Musing with Mike · Build Nº 100 · 2026-12-18 · culture**

Everyone knows Canadians say sorry more. I grew up in Edmonton saying it, and I
live in San Francisco now, where people notice. But as far as I can tell, nobody
had actually counted it in the one place where both countries talk for the
record, all day, in the same language: their lower houses.

So I counted. The headline confirms the stereotype. The mechanism underneath it
does not. The biggest apology gap between Ottawa and Washington is not
Canadians offering apologies. It is Canadians demanding them, in a daily
45-minute format that is basically designed to manufacture that exact clip.
Meanwhile Canadians do not thank people more than Americans do at all, and the
same chamber that says "my hon. colleague" eight times as often also says
"shame" twice as often and gets its heckling transcribed.

## Why this would surprise someone who knows the field

The folk theory is national character: Canadians are polite, so they apologize.
If that were the mechanism, the politeness words should move together. They do
not. Thanks is at parity. Congratulations and "my friend" are American words.
What is Canadian is a specific bundle: mandated address forms, "please",
"welcome", "shame", transcribed heckling, and apology demands concentrated in
Question Period. That is not a personality trait. That is a format and a rule
book. Institutions are content formats, and the two countries built different
ones.

## What I built

| # | Question | Data | Method |
|---|----------|------|--------|
| 1 | Who says sorry, thanks, please, shame more, per word? | 38 Canadian Hansard days (2.27M words, Jan 2023 to Jun 2024) vs 21 US Congressional Record House days (1.11M words, one sitting day per month, Jan 2023 to Dec 2024) | Lexicon rates per 10k words, ratio CIs by bootstrapping whole sitting days |
| 2 | What is an apology mention actually doing? | All 336 sorry/apolog* contexts (302 CA, 34 US), saved in `data/apology_contexts.csv` | Transparent rule-based taxonomy: self-apology, procedural "sorry, but", demanded, refused, historical, regret |
| 3 | Can a classifier tell the countries apart from vocabulary alone? | Same 59 days | Fightin' words log-odds (Monroe et al.) plus multinomial Naive Bayes, leave-one-day-out |
| 4 | Where in the Canadian day does this live? | Hansard order-of-business tags | Oral Questions (Question Period) vs the rest of the day |

Reproduce: `python3 src/fetch.py && python3 src/analyze.py`. No API keys.
Canada comes from the official Hansard XML at ourcommons.ca (44th Parliament,
every 5th sitting from No. 150 to No. 335). The US comes from govinfo daily
Congressional Record packages, House section only, so both corpora are
lower-house floor speech. Three US days were excluded from the headline numbers
because the Record that day was mostly bill text read into the record (230k+
words, thousands of "section" headings); including them makes the apology gap
bigger, not smaller (ratio 5.7 instead of 4.3), so the exclusion is
conservative.

## Findings

**1. The apology gap is real, and it is about 4 to 1.** Sorry plus apolog*
runs 1.33 per 10k words in the Canadian House against 0.31 in the US House,
a ratio of 4.3 (95% CI 2.5 to 8.1, bootstrapping days). The verb family drives
it: apolog* alone is 6.0x more Canadian (0.97 vs 0.16 per 10k). Plain "sorry"
is 2.5x (0.36 vs 0.14). If the stereotype needed a number, that is the number.

**2. But the widest gap is demanded apologies, at 9 to 1.** Classify every
mention by what it is doing and the picture flips. Demanding that someone else
apologize ("he needs to apologize", "apologize to the victims") runs 0.335 per
10k words in Canada against 0.036 in the US. Self-apology, where the speaker
actually says sorry, is 0.40 against 0.13, about 3 to 1, and a good share of
even that is the Chair saying "I am sorry, I must interrupt" or a member
apologizing for a slip of the tongue. A quarter of all Canadian apology
mentions are demands. In the US, the distinctive move is the opposite one: 21%
of American apology mentions are refusals or anti-apologies ("hasn't apologized
a lick", "stop apologizing for the Chinese Communists"), against 6% in Canada,
though the per-word rates of refusal are similar. America argues about whether
apologizing is weakness. Canada argues about who owes one.

**3. Canadians do not thank more. That part of the stereotype is false, at
least on the floor.** Thank* is 6.98 per 10k in Canada and 7.37 in the US,
ratio 0.95, CI comfortably across 1. Congratulations leans American (0.85x).
"My friend" is strongly American: US members say it 2.4x as often. "Freedom"
is 2.3x American. What Canada says more is "please" (1.8x), "welcome" (2.4x),
and above all the mandated forms of address. Canadian MPs cannot use each
other's names, so it is "my colleague" at 8.0x the US rate and "hon. member"
9.8 times per 10k words against zero in the US, where the equivalent ritual is
"the gentleman from California" (14.3 per 10k, zero in Canada) and "I yield"
(9.9 per 10k, zero in Canada). A classifier given only vocabulary names the
right country for all 59 held-out days. The most Canadian words are
*government, member, tax, housing, colleague, minister*. The most American are
*states, amendment, chair, pursuant, president, congress, border*. One
legislature spends its day interrogating a government that sits in the room
("government" is 5.4x more Canadian, and Canadians invoke "Canadians" at 2.0x
the rate Americans invoke "Americans"). The other spends its day moving
amendments past a president who is not there.

**4. Question Period is the apology factory.** Oral Questions is 13.8% of the
words in a Canadian sitting day and produces 32.7% of the apolog* mentions.
Inside QP, apolog* runs 2.31 per 10k against 0.76 in the rest of the day.
"Shame" runs 1.86 against 0.71. Transcribed heckling ("Some hon. members: Oh,
oh!") runs 8.42 against 1.62, and 2.55 per 10k across the whole Canadian day
against exactly zero in the US Record, which simply does not transcribe
heckling or laughter. And thanks is also higher inside QP (8.74 vs 6.70),
because every 35-second attack starts with "thank you, Madam Speaker". Polite
and rowdy are not opposites in Ottawa. They are the same format. QP is a daily
show with a fixed runtime, short questions, no follow-up control for the
government, and cameras. Demanding an apology is the cheapest possible unit of
accountability theatre for that format: it fits in one question, it clips well,
and the minister loses whether they give it or refuse it. The US House built a
different show, one-minute speeches and yielding time, and it manufactures
"my friend" and "freedom" instead.

## The business read

If you run a platform, you already know this in your bones: the format is the
behaviour. Change the time limit, the address rules, and who is allowed to be
in the room, and the same species of politician produces a completely different
emotional register. Canada's politeness brand turns out to be mostly rules
plus one adversarial daily format, and the apology is not a courtesy in that
system. It is a weapon with a courtesy's vocabulary. That is worth knowing if
you are pricing anything Canadian, from media to politics to the national
brand itself. The brand is real. The mechanism is institutional, which means
it is copyable, and it means it would not survive a format change.

## Caveats

Both records are edited. Hansard is near-verbatim and transcribes heckling;
the Congressional Record lets members revise and extend their remarks and does
not transcribe heckling, so the heckle gap measures transcription convention as
much as behaviour, and some American sorrys may be edited out before print.
The genres differ too, which is partly the point: Question Period has no US
equivalent, and one-minute speeches have no Canadian one. The taxonomy is
rule-based and auditable in `data/apology_contexts.csv`; the US side has only
34 apology mentions, so shares there are noisy even though the rate gaps are
large. French interventions enter the English Hansard in translation. Sample
windows are 2023 to 2024 for both countries, the Trudeau minority parliament
and the 118th Congress, so a different era could price differently.

## Sources

- House of Commons Hansard XML, ourcommons.ca, 44th Parliament 1st session,
  sittings 150 to 335 step 5: `https://www.ourcommons.ca/Content/House/441/Debates/{NNN}/HAN{NNN}-E.XML`
- Congressional Record daily packages, govinfo.gov, House granules only:
  `https://www.govinfo.gov/content/pkg/CREC-{date}/zip/CREC-{date}.zip`
- Monroe, Colaresi and Quinn (2008), "Fightin' Words", for the log-odds
  vocabulary comparison.

## Layout

```
who-says-sorry/
├── src/fetch.py        # downloads both corpora, extracts House floor text
├── src/analyze.py      # lexicon, taxonomy, classifier, QP split, charts
├── data/raw_text/      # 62 gzipped sitting days (the corpus)
├── data/day_counts.csv
├── data/apology_contexts.csv   # every sorry/apolog* with its classification
├── data/findings.json
└── charts/             # 5 PNG figures
```
