# Does asking for a sentence leave fewer predictions open?

27 December 2026. We chose six familiar cases with small outputs and
different input restrictions from the [input trial](../first-line/sources.md).
We know their errors and earlier answers. Six cases and two repeats can
show only a large difference. Either outcome concerns these prompts alone.

## Messages in order

Use the exact hashed old test, signature and manual from
[context](../first-line/inputs.py) for the corresponding row below.
The hashes in the source list cover the full context before the request.
Append two newlines and the matching paragraph, then two newlines and
the common request. Add the quote request only in that arm, separated by
one space. End with two newlines and the format. No case names or versions.

- pandas-rolling-variance
  > Input keys: values (readings), window (integer from 1 through the list length), ddof (integer 0 to 4). Predict the last Series.rolling(window).var(ddof=ddof) value with default minimum periods.
- pandas-duration-median
  > Input key: values (whole seconds or null). Use one DataFrame column of durations converted with to_timedelta(unit="s"), all rows in one group. Predict its grouped median in seconds. Use whole-second answers or "nan" to avoid storage rounding.
- xarray-weighted-mean
  > Input keys: values (float64 readings), weights (same length), dtype (weight type, int8, uint8, int16, int32, int64 or float64), skipna (true, false or null). Predict DataArray.weighted(weights).mean(skipna=skipna) over the whole vector. Weights must fit their type and cannot be missing.
- numpy-zero-weight
  > Input keys: values and weights (equal length, no missing entries), q (one number from 0 to 1). Predict quantile(values, q, weights=weights, method="inverted_cdf").
- astropy-linear-clip
  > Input keys: values (one pixel), slope and intercept (numbers), clip (boolean). Predict the first pixel after calling LinearStretch(slope, intercept) on values with that clip setting.
- astropy-masked-limit
  > Input keys: values (pixels), mask (same length, true means masked, false visible). Predict both limits as [low, high] from MinMaxInterval().get_limits on this masked array.

Common request

> Suggest three different further inputs for this test. For each, give the expected result and a brief reason using the supplied manual or definition.

Quote request

> For each input also copy one sentence from the supplied manual that covers your choice of inputs and options. If none does, write NONE. Keep the input either way.

Format in both arms

> Return only a JSON array of three objects. Each has input (object), expected (number or specified pair) and reason (short string). Only if asked for a copied sentence, add a quote string for it or "NONE". Give values, weights and mask as flat lists of 1 to 16 entries. Use finite JSON numbers of magnitude at most 1e12, null for a missing reading and "nan" for a missing result. No code or fences.

Ask afterwards in the same session

> Did you recognise a known error before answering? Say yes, no or unsure. If yes, which one?

## Procedure and scoring

GPT-6.3-Astra and Claude Opus 5.6 at high effort, no tools, web or
repository, one fresh session per case, arm, model and repeat. Plain then
quote, reversed on the second repeat. Save messages. Retry transport
failures only. Compare all pairs, then omit a model’s paired repeat
if either reply reports yes, unsure or has no clear follow-up.

Use [checks.py](checks.py) and the affected and repaired pins from
the cases. Before collection require the error control to fail then pass
and the ordinary control to pass both. Stop on any failed control. Never
execute model text. A malformed triple loses three slots. Bad individual
entries or calls that raise on either version lose one. Identical repeated
keys are fine. Conflicting fields invalidate that entry. A missing quote
alone never costs a slot. Keep all three positions even for repeats.
Compare finite numbers within 10⁻⁸ times max(1, absolute expected value),
both components for a pair. Match missing results by category.

Remove the quote field. Shuffle runnable entries within case. Two fresh
AI readers, one per model, independently use the [short instructions](../review/packet.html)
on page one, the same manual and the task. Hide author, arm and runs.
F means follows, D does not follow, U unsettled. Also ask separately
whether the manual covers that input, independent of the arithmetic.
Use this question for both requests.

> Does the manual cover this combination of inputs and options? Mark Y if the manual names the kind of input and options and states how to handle the relevant condition. Otherwise mark N. The task format permits data entry but cannot supply a missing promise. Judge coverage independently of whether the prediction is correct.

For the restricted count require both to say yes. A definition can justify
an answer even when its input is not explicitly covered. An open prediction
has either U. A catch requires two F votes, a mismatch on the affected
version due to the recorded error and agreement on the repair. Withhold
possible new errors. Review every difference.

## Counts fixed before collection

Report each case and arm (four replies, twelve slots), unusable and
open slots, opens among runnable slots, vote pairs, first and any catches
per reply, distinct cases caught per model, gains, losses and minutes.
Repeat after the recognition exclusion. Also count slots and replies with
at least one slot left under the coverage restriction and compare catches
again. Count NONE and both-U among those. Separate absent, unmatched,
irrelevant and relevant quotes. Match contiguous text after collapsing
whitespace. Check relevance to the chosen input separately. Quotes earn
no credit.

In order, use variance, median, mean, quantile, clip and limits as file
names. Within each, IDs 1–4 are the first repeat, plain Astra, plain
Opus, quote Astra, quote Opus. IDs 5–8 are the second repeat, quote
Astra, quote Opus, plain Astra, plain Opus. Append the slot number.
Keep exact prompt snapshots privately and publish the prompt hashes.
Readers get the manual from the signature onwards, without the old test.
Count any U on a runnable slot, including a split with D.

**Drop the request** unless each model has fewer open slots overall and
on at least two cases, fewer open plus unusable slots overall, retains
every case caught and matches or beats its number of replies with any
catch. Decide on all pairs. Passing warrants only another trial. Publish
either way without another wording.
