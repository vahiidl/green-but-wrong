# Does it help judges to know what the function must do?

Two pairs of AI readers judged the same predictions for six functions.
The pair given a description of what each function must do left **fewer
predictions open in three cases, more in one** (weighted mean) and the
same number in two. One unsettled vote was enough to leave a prediction
open. That happened 17 times in 144 with the descriptions and 46 times
without them.

AI agents wrote these [promises](promises.md) before the new votes.
All three decreases met our [threshold](PLAN.md) of at least three fewer
open predictions per case. We kept the promises for further testing.

The largest change came from [masked pixels](../quote/answers/limits.json#L2-L5).
Hide −100 and 200 and the visible values are −5, 10 and 25. Are the
limits −5 and 25? Both readers without a promise said the manual left
that open. The [promise](promises.md#limits) made the mask part of
the calculation. Both readers given that rule accepted the prediction. Whether the library
documents support for masked arrays remains a separate question.

## Same replies, fresh readers

Each pair had one GPT-6.3-Astra and one Claude Opus 5.6. Either reader
could leave a prediction open. A catch had to convince both, fail on
the affected version and pass on the repair. Each reply had three
predictions. One catch sufficed to count the reply.

| Count | Without promises | With promises | [Earlier trial](../quote/) |
|---|---:|---:|---:|
| Open predictions out of 144 | 46 | 17 | 72 |
| Matching votes out of 144 | 139 | 142 | 109 |
| Predictions catching an error out of 144 | 18 | 35 | 4 |
| Replies with a catch out of 48 | 12 | 20 | 4 |
| Distinct errors caught out of 6 | 2 | 3 | 1 |
| Accepted despite disagreeing with repair | 0 | 0 | 0 |

| Case | Open without → with, out of 24 | Replies catching without → with, out of 8 |
|---|---:|---:|
| Rolling variance | 9 → 3 | 0 → 0 |
| Duration median | 8 → 0 | 8 → 8 |
| Weighted mean | 0 → 2 | 4 → 4 |
| Weighted quantile | 2 → 2 | 0 → 0 |
| Clipping | 10 → 10 | 0 → 0 |
| Pixel limits | 17 → 0 | 0 → 8 |

Even without promises, the new pair accepted all 14 duration catches
the earlier pair missed. The eight remaining open predictions there
were all about groups with only missing readings. The earlier readers worked
one case at a time and also judged manual coverage.

On the weighted mean the promise left two more predictions open.
One reader took the lack of an explicit rule for propagating NaN
as grounds to withhold judgement.

Only [one prediction](../quote/answers/clip.json#L12-L14) disagreed with
a repair. Clipping before the stretch gives 2 × 0.75 + 0.25 = 1.75.
Clipping afterwards gives 1, as the repair did. All four new readers
left the order open. Their excerpts omitted the [base class description](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L56-L80),
which promises an output in the unit interval for a normalized pixel.
A single example tells us little about the risk of accepting wrong answers.

We knew the earlier results. These six familiar cases include repeats.
The prediction writers never saw the promises. The promise writers
could read the repaired manuals. Showing promises to prediction writers
might itself help them find errors. We did not test that.

## Check the counts

Run `blood run` here with Blood 0.0.23. It combines [saved runs](../quote/results.txt)
and [votes](votes.txt) to reproduce the [counts](results.txt).
In the votes and [reasons](reasons/), 22 means reply 2, prediction 2.
Votes are Astra then Opus without promises, then both in the same
order with promises. F means follows, D does not follow and U unsettled.
