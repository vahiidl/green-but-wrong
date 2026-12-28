# Simulating the comparison

## Test files on fresh cases

The [decision](../advice/PLAN.md#decide-once) uses a paired case
interval with 23 degrees of freedom at 24 cases (critical value
2.068658), and both tails of the exact project sign test including ties.
A trial with no case variation cannot show a gain. Only the two
deciding requests enter this calculation.

[files.blood](files.blood) uses the middle sharing proportions below.
For each independent case, draw the sharing type, then two uniforms.
For case sharing use the first throughout. For model sharing assign
one to each model. For request sharing assign the first to plain and
the second to ours. Otherwise draw a separate uniform per file.
A file catches when its uniform is below the model’s rate. Use 1/26
and 15/25 for plain, counting all completed plain files in
[runs.csv](../run/runs.csv) with `caught=true` as successes. Add the
specified gain to both rates, or twice the gain to GPT alone.

Use one stream from seed 6701 with the Park–Miller generator in
[power.blood](power.blood). Each draw replaces the seed with
16807 × seed modulo 2147483647 and divides it by 2147483647. For one then
two runs per model and request, simulate equal gains, then unequal gains,
then equal gains with 12 perfectly dependent pairs. Group the first
six cases into pairs and leave the other 18 separate in the first two
scenarios. In the third, generate twelve independent cases and duplicate
each inside its project. Simulate 20,000 trials per cell at gains of
0, 10, 20 and 30 points in order. The zero column counts false gains.

## Earlier prediction simulations

28 December 2026. Fixed before simulation. We knew the earlier results.
These are scenarios for planning, not estimates of what advice achieves.

## What counts

One reply catches an error if any of three inputs rejects the affected
result, accepts the repair and has a justified expectation. For each
case subtract the plain share from our advice share across the same
two fixed models and R independent sessions per model and request.
Give each case equal weight. The third request (existing guidance)
is descriptive. At 24 cases and R = 3 the earlier design used 432 replies.
Simulate only the two requests in the primary comparison.

Use the mean paired difference and a two-sided 95% Student interval,
mean ± t × sample SD / √N. For N = 12, 24, 36, 48 use t = 2.201,
2.069, 2.030, 2.012 respectively. Call a gain only if the lower end
is strictly positive. For zero sample variance make no call and flag
the interval as unavailable. These are approximate intervals.

## What we have to go on

For each earlier exercise take the sample SD of the per-case catch
shares across all included replies. Drop one case at a time for the
range. Count discordant pairs among all pairs of repeats with case,
model and request fixed. Include unsuccessful replies in denominators.

| Exercise | Catches by case / replies per case | SD (leave one out) | Discordant pairs |
|---|---|---|---|
| [First inputs](../first-line/repeat/), plain GPT original and repeat | 2,2,1,0,0,2,0,2,1,0,1,1 / 2 | .426 (.416–.447) | 4/12 |
| [One input](../expected/results.txt) | 6,0,0,0 / 12 | .250 (0–.289) | 4/48 |
| [Three inputs](../expected-three/results.txt) | 7,10,0,3,0,2 / 12 | .336 (.240–.375) | 10/72 |
| [Quote](../quote/results.txt) | 0,0,4,0,0,0 / 8 | .204 (0–.224) | 0/24 |
| [Same replies](../promise/results.txt), new readers without / with promises | 0,0,4,8,0,0 / 8 and 0,8,4,8,0,0 / 8 | .418 (.224–.447) and .492 (.447–.548) | 0/24 each |

Order by file stem (first inputs by case ID). Use the saved hit verdicts
in the two differences.csv files for first inputs. Its original wording
may differ from the repeat and it did not demand an expected answer.
Else use final true flags grouped by reply ID and join to answers for
model and request. For the new readers use the same release checks and
two F votes. Cases and replies recur. Do not pool these exercises.
Even all six cases together tell us little about variation in effects:
the SD of paired request differences was .310 for three inputs and
zero for quote. Both estimates include session noise.

## Model scenarios

Draw a type independently for each case. Each uniform draw U in [0,1)
represents a threshold. A reply catches if U < .30 for plain, or
U < .30 + g for advice. Use the same draw within each group specified
below and independent draws between groups. This makes the population
gain exactly g. The .30 starting share approximates 22/72 for three inputs.

| Spread | One U per case | One per model within case | One per request within case | One per reply |
|---|---:|---:|---:|---:|
| Low | 10% | 0% | 10% | 80% |
| Middle | 30% | 20% | 15% | 35% |
| High | 55% | 10% | 30% | 5% |

These are mutually exclusive types. For example the third type gives
all models and repeats of plain one draw and all of advice another.
At zero gain with R = 3, case-share SD is the square root of .21 times
the weighted mean of 1, 1/2, 1/2 and 1/12. Repeat disagreement is
.42 times the last proportion. Thus SD runs from .21 to .40 and
disagreement from .34 down to .02. Extreme sharing approximates
persistent misses or hits. We cannot identify the mix from the data.

## People

The [six-person pilot](../people/PLAN.md) measures timing and understanding.
Only the fallback without an independent engineer uses this simulation.

Randomly split twelve people six per arm. Everyone gets the same two
errors and one correct function before assignment and a different,
matched block afterwards. Controls keep the plain request. Measure a
person's change in catch share over the two errors per block. Correct
functions are for recording false alarms separately. Compare arm means
(advice minus control), using the pooled two-sample 95% t interval
with 10 degrees of freedom, critical value 2.228, standard error
√((sample variance in each arm added together) / 6). Same call rule.

No human observations. Assume independent people. For each person draw
a fixed ability offset +s or −s with equal chance, s = 0, .10, .20
respectively. In each block use probabilities p = .30 + offset ± .10
(one easier, one harder). Only for advice after assignment use
p + (1 − p) × g/.70. Use independent Bernoulli draws given ability.
No practice effect or attrition. This targets these functions alone.

## Decisions

Run 20,000 simulated trials per setting. Record positive calls at
g = 0 (false gains), then in steps of five percentage points through
50 points for models and 70 for people. Report the first grid point
with at least 80% calls or none. Check the rates just below and at the
crossing. At 80% the Monte Carlo standard error is about .28 percentage
points. Do not interpolate or select a result by significance.

Try R = 1 and 3 at each N. Two changes only: 36 cases × two repeats
for the same reply budget as 24 × three, and using only the second
block for people (same t comparison on post shares). Prefer a change
only if it lowers the middle threshold by at least five points and
false gains stay below 5% in every scenario. Keep all cases. A second
implementation will check the middle N = 24, R = 3 grid independently.
Flag differences beyond four combined Monte Carlo standard errors,
allowing one count for rounding.

**28 December, after simulation.** A labelling correction only. The three-input
row above uses full filenames in alphabetical order, so `xarray-interp.jsonl`
(3 catches) precedes `xarray.jsonl` (0). Sorting by stem would swap them.
No statistic or simulation setting changes.

**Independent check, 28 December.** A fresh agent had this plan alone.
Using Python's `random.Random(280317)`, one stream across the eleven
gains in ascending order, it counted positive calls out of 20,000
for 24 cases, three repeats and middle spread:

```text
333 2030 5476 9660 13531 16505 18448 19344 19798 19939 19980
```

For call shares p and q, the combined standard error used for comparison
was √((p(1−p) + q(1−q)) / 20000).
