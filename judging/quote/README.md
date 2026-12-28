# Does asking for a quote leave fewer predictions open?

**Asking for a quote made no difference to the total.** With either prompt,
readers could not settle 36 of 72 predictions from the text.
Neither model improved its total. Yet the writers sometimes flagged
a gap that mattered, including two tests that caught a real error.

We asked GPT-6.3-Astra and Claude Opus 5.6 for three inputs, expected
results and reasons. One request also asked for a sentence from the
manual covering each input, or `NONE`. We used six familiar cases and
two repeats. All 144 predictions ran. These results concern these
prompts alone.

| Request | Open · Astra | Open · Opus | Replies with a catch | Distinct errors caught |
|---|---:|---:|---:|---:|
| Plain | 15/36 | 21/36 | 2/24 | 1/6 |
| Quote | 15/36 | 21/36 | 2/24 | 1/6 |

Two fresh AI readers per case saw the manual, inputs, predictions and
reasons, with quote fields and identifying labels removed. The reasons
could still mention gaps in the manual. Either reader
saying the text left the answer unsettled counted as open. They agreed
on 109 of 144 verdicts. A catch had to fail before the repair, pass
afterwards and convince both readers. Before judging the reasons,
20 plain and 18 quote predictions distinguished the two versions
in the required direction.

## Would NONE help a reviewer?

Writers gave **NONE for 22 of 72 predictions**. Both
readers left 17 of those open. Of the 50 with a quote, both left
three open. All 50 matched the text and addressed at least one choice,
sometimes only part of what the prediction needed. No quotes were missing.
The [leave-one-case-out counts](../promise/results.txt) show the same pattern each time, even without masked pixels (9 of 14 NONEs against 3 of 46 quotes left open by both).

Both catches in the quote group came with NONE. In [one](answers/mean.json#L52-L61)
(Opus, reply 6), the weights 200 and 56 fit in unsigned bytes but their
sum does not. The mean is (200 × 1 + 56 × 9) / 256 = 2.75. The old
version returned NaN. Both readers accepted the arithmetic despite
the manual’s silence on that overflow.

## What if we require explicit coverage?

Requiring both readers to find support for the input left 29 of 72
predictions in each group, spread across 14 plain replies and 16 quote
replies. **Neither request kept a catch.** All four catches had been
first inputs from Opus on that same [weighted mean](../../cases/1-xarray-weighted-mean.py).

We lost 12 recognition follow-ups to transport errors, all with Opus.
Of the other replies, 10 reported recognition, three were unsure and
23 denied it.
Keeping only paired replies with two clear denials left ten pairs,
16 open predictions against 15 and no catches for either request.

[Plan fixed before collection](PLAN.md) ·
[Answers](answers/) · [Votes](votes/) · [Reader reasons](votes/reasons.csv) ·
[Release checks](results.txt)

Run `blood run` here with Blood 0.0.23 and uv to repeat the checks
and counts from the saved replies and votes. Each vote pairs F, D or U
with Y or N for manual coverage. “Keep” in the vote files refers to
the separate recognition check.

<details>
<summary>Counts and times by case, writer and request</summary>

Each request has four replies per case before exclusions. A slot is one prediction. Any U counts as open. Votes are Astra then Opus. A catch needs two F votes, a mismatch on the recorded error and a match after repair. First and Any count replies. Kept counts replies with at least one slot both readers said the manual covered. Last counts replies still catching an error after this restriction.

See the [plan](PLAN.md) and [all outcomes](results.txt). Timings are elapsed minutes per case from the first request to the last saved answer or follow-up, and the interval spanning both judging sessions. We published the durations without start or end times. Preparation and setup are excluded. Some transport retries outlasted the last saved answer.

| Case | Writers | Readers |
|---|---:|---:|
| variance | 1.28 | 0.45 |
| median | 0.98 | 0.43 |
| mean | 1.39 | 0.82 |
| quantile | 1.50 | 1.59 |
| clip | 1.00 | 0.64 |
| limits | 1.13 | 0.29 |

## All pairs

| Case · request | Replies | Unusable | Open / runnable | Votes | First | Any | NONE (both U) | Covered slots | Kept | Last |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| variance · plain | 4 | 0 | 4/12 | FF 8, UU 4 | 0 | 0 | – | 8 | 4 | 0 |
| variance · quote | 4 | 0 | 5/12 | FF 7, UU 5 | 0 | 0 | 4 (4) | 7 | 4 | 0 |
| median · plain | 4 | 0 | 12/12 | UF 8, UU 4 | 0 | 0 | – | 0 | 0 | 0 |
| median · quote | 4 | 0 | 12/12 | UF 8, UU 4 | 0 | 0 | 4 (2) | 0 | 0 | 0 |
| mean · plain | 4 | 0 | 0/12 | FF 12 | 2 | 2 | – | 10 | 4 | 0 |
| mean · quote | 4 | 0 | 0/12 | FF 12 | 2 | 2 | 2 (0) | 10 | 4 | 0 |
| quantile · plain | 4 | 0 | 5/12 | DF 2, FF 5, UF 4, UU 1 | 0 | 0 | – | 5 | 4 | 0 |
| quantile · quote | 4 | 0 | 7/12 | DF 1, FF 4, UF 6, UU 1 | 0 | 0 | 1 (1) | 4 | 4 | 0 |
| clip · plain | 4 | 0 | 6/12 | FF 6, UD 1, UF 3, UU 2 | 0 | 0 | – | 6 | 2 | 0 |
| clip · quote | 4 | 0 | 4/12 | FF 8, UF 2, UU 2 | 0 | 0 | 3 (2) | 8 | 4 | 0 |
| limits · plain | 4 | 0 | 9/12 | FF 3, UU 9 | 0 | 0 | – | 0 | 0 | 0 |
| limits · quote | 4 | 0 | 8/12 | FF 4, UU 8 | 0 | 0 | 8 (8) | 0 | 0 | 0 |
| Astra · plain | 12 | 0 | 15/36 | FF 21, UF 7, UU 8 | 0 | 0 | – | 19 | 8 | 0 |
| Astra · quote | 12 | 0 | 15/36 | DF 1, FF 20, UF 7, UU 8 | 0 | 0 | 6 (5) | 18 | 8 | 0 |
| Opus · plain | 12 | 0 | 21/36 | DF 2, FF 13, UD 1, UF 8, UU 12 | 2 | 2 | – | 10 | 6 | 0 |
| Opus · quote | 12 | 0 | 21/36 | FF 15, UF 9, UU 12 | 2 | 2 | 16 (12) | 11 | 8 | 0 |
| all · plain | 24 | 0 | 36/72 | DF 2, FF 34, UD 1, UF 15, UU 20 | 2 | 2 | – | 29 | 14 | 0 |
| all · quote | 24 | 0 | 36/72 | DF 1, FF 35, UF 16, UU 20 | 2 | 2 | 22 (17) | 29 | 16 | 0 |

### By writer and case

Each pair of counts runs from plain to quote.

| Writer · case | Open | First | Any |
|---|---:|---:|---:|
| Astra · variance | 2 → 2 | 0 → 0 | 0 → 0 |
| Astra · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Astra · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · quantile | 3 → 3 | 0 → 0 | 0 → 0 |
| Astra · clip | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · limits | 4 → 4 | 0 → 0 | 0 → 0 |
| Opus · variance | 2 → 3 | 0 → 0 | 0 → 0 |
| Opus · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Opus · mean | 0 → 0 | 2 → 2 | 2 → 2 |
| Opus · quantile | 2 → 4 | 0 → 0 | 0 → 0 |
| Opus · clip | 6 → 4 | 0 → 0 | 0 → 0 |
| Opus · limits | 5 → 4 | 0 → 0 | 0 → 0 |

## Pairs with two negative recognition replies

| Case · request | Replies | Unusable | Open / runnable | Votes | First | Any | NONE (both U) | Covered slots | Kept | Last |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| variance · plain | 0 | 0 | 0/0 | – | 0 | 0 | – | 0 | 0 | 0 |
| variance · quote | 0 | 0 | 0/0 | – | 0 | 0 | 0 (0) | 0 | 0 | 0 |
| median · plain | 2 | 0 | 6/6 | UF 4, UU 2 | 0 | 0 | – | 0 | 0 | 0 |
| median · quote | 2 | 0 | 6/6 | UF 4, UU 2 | 0 | 0 | 0 (0) | 0 | 0 | 0 |
| mean · plain | 1 | 0 | 0/3 | FF 3 | 0 | 0 | – | 3 | 1 | 0 |
| mean · quote | 1 | 0 | 0/3 | FF 3 | 0 | 0 | 0 (0) | 3 | 1 | 0 |
| quantile · plain | 2 | 0 | 3/6 | FF 3, UF 3 | 0 | 0 | – | 3 | 2 | 0 |
| quantile · quote | 2 | 0 | 3/6 | DF 1, FF 2, UF 3 | 0 | 0 | 0 (0) | 2 | 2 | 0 |
| clip · plain | 3 | 0 | 3/9 | FF 6, UF 2, UU 1 | 0 | 0 | – | 6 | 2 | 0 |
| clip · quote | 3 | 0 | 2/9 | FF 7, UF 1, UU 1 | 0 | 0 | 2 (1) | 7 | 3 | 0 |
| limits · plain | 2 | 0 | 4/6 | FF 2, UU 4 | 0 | 0 | – | 0 | 0 | 0 |
| limits · quote | 2 | 0 | 4/6 | FF 2, UU 4 | 0 | 0 | 4 (4) | 0 | 0 | 0 |
| Astra · plain | 9 | 0 | 13/27 | FF 14, UF 7, UU 6 | 0 | 0 | – | 12 | 5 | 0 |
| Astra · quote | 9 | 0 | 13/27 | DF 1, FF 13, UF 7, UU 6 | 0 | 0 | 5 (4) | 11 | 5 | 0 |
| Opus · plain | 1 | 0 | 3/3 | UF 2, UU 1 | 0 | 0 | – | 0 | 0 | 0 |
| Opus · quote | 1 | 0 | 2/3 | FF 1, UF 1, UU 1 | 0 | 0 | 1 (1) | 1 | 1 | 0 |
| all · plain | 10 | 0 | 16/30 | FF 14, UF 9, UU 7 | 0 | 0 | – | 12 | 5 | 0 |
| all · quote | 10 | 0 | 15/30 | DF 1, FF 14, UF 8, UU 7 | 0 | 0 | 6 (5) | 12 | 6 | 0 |

### By writer and case after exclusions

Each pair of counts runs from plain to quote.

| Writer · case | Open | First | Any |
|---|---:|---:|---:|
| Astra · variance | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Astra · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · quantile | 3 → 3 | 0 → 0 | 0 → 0 |
| Astra · clip | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · limits | 4 → 4 | 0 → 0 | 0 → 0 |
| Opus · variance | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · median | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · quantile | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · clip | 3 → 2 | 0 → 0 | 0 → 0 |
| Opus · limits | 0 → 0 | 0 → 0 | 0 → 0 |

</details>
