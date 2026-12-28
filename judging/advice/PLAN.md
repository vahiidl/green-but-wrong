# Does our advice help models catch fresh errors?

**Draft of 28 December 2026.** Compare our advice with a plain request on the
share of replies that catch a recorded error. Existing guidance is descriptive
only.

## Before collecting replies

Practise on [old cases](../first-line/TRY.md). Everything can change
during practice. Before case preparation, register one comparison
publicly here. Fix roles, search sources, cutoff, quotas, eligibility and
conflict rules, both advice texts, prompts, parser, failure rules, judging
rules with borderline examples, sampling algorithm, analysis code and seed
commitments. Fix two model snapshots, system messages, temperature, sampling
parameters, reasoning and output limits, timeout and unsupported settings. Log
deviations. Further attempts are exploratory.

Aim for twelve statistics errors and twelve in earth or physical science. Set
quotas by expert capacity. Omit fields without experts.

Take one error per merged repair. Exclude cases previously used for practice,
examples or advice development. Prefer repairs after both training cutoffs,
then newest merge first, breaking ties by URL. With either cutoff unknown use
merge order alone. Record earliest public evidence. Publish the screening list
with exclusions and reasons. Models might remember even recent repairs.

Follow the [worked example](../worked/#make-the-next-one). An outside field
expert calculates the answer independently. Require agreement with the
organiser on the answer and each sourced promise. Resolve manual and
definition conflicts in writing or exclude. Verify both versions on a known
error and a passing neighbour. Take the first eligible cases up to quota.
Before model runs publish the count and hashes of the ordered roster, tasks,
domains, tolerances, versions and scoring adapters. Group projects sharing
implementation or repair lineage under one ID. Never replace or drop cases.
Stop with fewer than two cases. If a pinned run becomes impossible, a control
keeps failing or a promise proves invalid, publish partial results without a
conclusion.

## Run and score

Give the same function description, old check and response format alone, with
existing guidance or with ours. Ask for three different further inputs in
order, each with a prediction and reason. Randomise request order within case,
model and repeat. Three repeats in fresh sessions without tools, files or
history give 432 replies at 24 cases. Then ask each session about recognition.
Report cases with any positive, ambiguous or missing recognition reply
separately and retain them.

Save raw attempts under assigned IDs. Retry once only for a transport failure
returning no content. Another failure, refusal, partial reply, extra prose or
invalid triple earns zero with no runnable slots. Duplicates stay valid in
position. Retry scoring on identical replies only. Missing records block a
verdict.

Compare predictions with both versions by script. Report the count of replies with a
prediction rejecting the affected result and accepting the repair. A separate
operator shuffles these candidates under random IDs, hiding request, model,
order and outputs. Give judges the checked promise. Withhold it from writers.
The organiser and a second judge independently mark each prediction and reason
supported, contradicted or unsettled. Style may reveal advice. Lock votes.
Both check outputs for the recorded error, still blind to request.

The field expert independently checks all doubts and splits, still blind. Sort
remaining candidates by assigned ID. Draw two initial organiser acceptances
and two rejections per field and request for expert review, all if fewer. Use
an expert-held seed revealed after votes lock. Resolve disputes only by
agreement on written evidence. Otherwise mark unsettled.

A reply catches once if all reviewers support the same prediction and reason
and confirm the recorded error. Also score slot one alone. Report failures and
minutes by case, model and request. Give the share of runnable predictions
wrongly rejecting the repair. Verify disagreements against the promise and
report doubtful rejections separately. Recalculate the mean treating every
failed plain reply as a catch. Publish prompts, replies, keys, votes,
decisions and scores.

## Decide once

For each case subtract plain catches from ours and divide by six. Count wins,
ties and losses by sign. Keep cases nobody caught. Report the mean and
approximate two-sided 95% Student interval across cases, mean ± t (N−1 degrees
of freedom) times sample SD divided by √N. This interval assumes independent
cases. Sum differences within projects. Flip each project total’s sign in
every combination. Count the fraction with absolute sum at least as large as
observed. This assumes independent, symmetric project effects under the null.
Fewer than six nonzero projects cannot show a gain.

- If any uncaught reply in either main request has an unsettled candidate,
  “Too many answers remain unsettled to draw a conclusion.” This applies
  even when settlement cannot reverse the verdict.
- Otherwise, if the lower limit exceeds zero and the fraction is at most
  0.05, “Our advice increased catches on these cases.”
- Otherwise, including zero variance (interval unavailable), “We did not
  show a gain. A smaller gain remains possible.”

## Run the analysis

In `judging/advice` with Blood 0.0.23 run `blood run -- analyse DIR N` with
frozen count N (2–24). Put one `task project` pair per line in `DIR/cases`.
Separate fields by single spaces. Save six
[score tables](../first-line/TRY.md#read-the-table) as `A1 A2 A3 B1 B2 B3` in DIR for
models A and B in repeat order. Use roster order, plain then guide (ours),
including totals. Fresh tasks need new adapters. Enter final counts after
arbitration, including zero rows for failed replies. Count unresolved
candidates in unsettled, even in caught replies. For [examples](tests.blood)
run `blood test -k "case spread"`.
