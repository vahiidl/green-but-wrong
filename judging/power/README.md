# What could 24 cases detect?

## When agents run code

In the [draft comparison](../advice/PLAN.md), each model writes one
test file per case and request. Under the middle assumptions, a
20-point increase in catches cleared both checks in **13,509 of 20,000**
simulations. A ten-point gain cleared them in **3,685**. These are
chances of detecting assumed gains, not estimates of what the advice does.

We started the models at their own [plain rehearsal rates](../run/runs.csv),
1 of 26 for GPT-6.3-Astra and 15 of 25 for Claude Opus 5.6, including
verified expected failures. For a 20-point gain we add 20 percentage
points to each model’s rate. Only the comparison with plain decides.
We sent no requests.

| Cases and assumptions | No gain | +10 points | +20 points | +30 points |
|---|---:|---:|---:|---:|
| 21 projects, one run | 0.575% | 18.425% | 67.545% | 96.290% |
| 21 projects, two runs | 1.035% | 31.085% | 84.105% | 99.275% |
| Only GPT improves, one run | 0.620% | 16.790% | 58.885% | 90.785% |
| Only GPT improves, two runs | 0.880% | 28.720% | 76.410% | 97.165% |
| 12 identical pairs, one run | 0.085% | 3.990% | 23.345% | 60.485% |
| 12 identical pairs, two runs | 0.185% | 7.635% | 38.795% | 79.045% |

Runs are per case, model and deciding request. In the first four rows
the cases are independent, with three pairs grouped for the project
check. In the middle two, GPT gains twice as much and Claude stays
unchanged. In the last two, the two cases in each project always give
identical outcomes. Neither the correlation nor future catch rates
are known. We assume no failed starts or unresolved verdicts.
The [independent audit](../advice/PLAN.md#check-the-authors-judgements)
does not add runs. These rates do not model disputed reviews.

These checks require a positive lower 95% limit across cases and a
two-sided project probability of at most 5%. Dependence can weaken
detection sharply. The second repeat would take [more review time](../review/#what-the-two-judges-read)
than we can allow. The third text helps compare requests of different
lengths, but cannot tell us why they differ in effect.

Run `blood run` here with [Blood 0.0.23](../../docs/checker.md).
The final six [rows](results.txt) give counts in the same order as
the table. The [method](PLAN.md) and [code](files.blood) specify how
draws are shared. A second implementation using both signs of each
project total reproduced every count. At 50% the simulation standard
error is about 0.35 percentage points.

## Earlier prediction exercise and pilot with people

For predictions without code, the earlier design used 20,000 middle scenarios per gain, three repeats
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

**Earlier alternative for predictions.** Using 36 cases with two repeats costs the same
432 replies as 24 with three. It takes twelve more cases to prepare.
For a 20-point gain in the middle scenario, detection rises from
68% to 81%.

**The [pilot](../people/PLAN.md) checks usability.** Six people try
the tasks. We make no comparison between groups. The twelve-person
rows apply only to the fallback if no engineer is available at
registration. In that case everyone starts plain. Six chosen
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
