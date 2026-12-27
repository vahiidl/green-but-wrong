# Does asking for a quote leave fewer predictions open?

**Drop the request.** With either prompt, readers could not settle
36 of 72 predictions from the text.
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

[Plan fixed before collection](PLAN.md) · [Counts and times](counts.md) ·
[Answers](answers/) · [Votes](votes/) · [Reader reasons](votes/reasons.csv) ·
[Release checks](results.txt)

Run `blood run` here with Blood 0.0.23 and uv to repeat the checks
and counts from the saved replies and votes. Each vote pairs F, D or U
with Y or N for manual coverage. “Keep” in the vote files refers to
the separate recognition check.
