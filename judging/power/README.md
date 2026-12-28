# How large a gain could a future trial detect?

With 24 cases in 21 projects, the [draft trial](../advice/PLAN.md)
detected a rise from 30 to 55 catches per 100 replies in **15,657 of
20,000 simulations**. A rise to 40 showed up only about one time in five.
We simulated catch rates, without sending any [requests](../advice/requests.md).
The rates describe assumed gains for the whole text over plain. They tell
us nothing about the effect of particular ideas or the length of the advice.

## When both checks must pass

We replayed the same 20,000 middle scenarios per gain, with three repeats
and two models. Each cell gives the percentage of trials declaring a gain.
The first row shows how often a gain was declared when there was none.

| Gain in percentage points | Interval alone | Both, 21 projects | Both, 12 projects |
|---|---:|---:|---:|
| 0 | 1.630% | 1.140% | 0.815% |
| 10 | 26.810% | 22.370% | 18.880% |
| 20 | 68.125% | 63.075% | 57.910% |
| 25 | 82.230% | 78.285% | 73.915% |
| 30 | 91.970% | 89.575% | 86.665% |

For both checks we require a positive lower 95% limit and a two-sided
project sign flip probability at most .05. We paired the first six cases
and left 18 alone, or paired all 24. We kept independent draws **between**
cases as in the [original plan](PLAN.md#model-scenarios). Grouping affects
how we judge those draws. This cannot tell us what happens if errors in
one project actually behave alike, or disputes remain open. The project
check does not restore interval coverage under dependence.

The [counts](results.txt) preserve the original interval runs and append
both project rows. The new calculation uses 2.068658 for the Student
cutoff in place of 2.069. That rounding changed no decision on these draws.
The decimals give the exact fractions observed. Simulation error near
80% is about 0.28 percentage points (one standard error).

## First gain detected in at least eight trials out of ten

**This table uses the interval alone.** These are the original
simulations, before we added the project check.

Gains are percentage points above 30, tested in steps of five. Each
pair shows **one / three** sessions per model and request. Low to high
describes the spread between cases, or between people for the last two
rows. When most repeats agree, extra sessions add little. The last
column gives the range across scenarios when advice has no effect.

| Cases | Low | Middle | High | False gains, one / three |
|---|---:|---:|---:|---:|
| 12 | 45 / 35 | 45 / 40 | 50 / 50 | 0.5–2.4% / 0.3–2.0% |
| 24 | 30 / **25** | 30 / **25** | 35 / **35** | 1.9–2.6% / 1.6–2.4% |
| 36 | 25 / 20 | 25 / 20 | 25 / 25 | 2.2–2.6% / 2.0–2.4% |
| 48 | 25 / 15 | 20 / 20 | 25 / 20 | 2.4–2.7% / 2.1–2.3% |
| 36, two repeats | 20 | 20 | 25 | 2.1–2.5% |
| 12 people, change | 70 | 70 | 70 | 2.6–2.8% |
| 12 people, second block only | 55 | 60 | 60 | 2.4–2.9% |

**Alternative design.** Using 36 cases with two repeats costs the same
432 replies as 24 with three. It takes twelve more cases to prepare.
For a 20-point gain in the middle scenario, detection rises from
68% to 81%.

**Treat twelve people as a [pilot](../people/PLAN.md).** Everyone starts plain. Six chosen
at random then get advice. With two errors per block, comparing changes
between groups barely reaches 80% detection even if advice brings
catches to 100%. Using only the second block still takes a very large
gain. Record time, misunderstood tasks and false alarms on the one
correct function in each block.

The [plan and earlier counts](PLAN.md) show how little we know about
repeatability. We have no participant data. In 20,000 simulations per
setting, the standard error near 80% is 0.28 points. With high spread,
24 cases and three repeats, detection reached 79.7% at a 30-point gain.
That threshold could move a step. An independent Python check of the
middle 24 / 3 row found the same threshold. All eleven rates agreed
within 1.3 combined standard errors.

In the [counts](results.txt) each original row starts with a scenario and design
(cases/repeats, change or post), then positive calls from zero gain in
five-point steps. After the bar are counts in the same order for trials
with zero spread. These had no usable interval and count as no call.
The two project rows give positive calls only, in the same five-point steps.
To reproduce them with [Blood 0.0.23](../../docs/checker.md), run
`blood run` here. [Source](power.blood)

## When agents run code

For the [separate descriptive comparison](../run/PLAN.md#compare-the-two-requests)
with 24 independent projects and one case each, if both models change
from no to yes on three cases and otherwise stay the same, the paired
difference is 12.5 points (rough 95% interval −1.8 to 26.8), or 25 points
(6.3 to 43.7) for six such cases.

Here the case differences are all zeros and ones. This illustrates
precision for either outcome under that pattern, without assuming the
catch rates from the prediction study.

```python
for changes in (3, 6):
    p = changes / 24
    half = 2.068658 * (p * (1 - p) / 23) ** 0.5
    print(*(round(100 * x, 1) for x in (p, p - half, p + half)))
```
