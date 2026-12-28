# How large a gain could a future trial detect?

**At 24 cases, think of a rise from 30 to 55 catches per 100 replies.**
In the middle simulation the trial detected that gain 82% of the time.
It detected a rise to 50 only 68% of the time and a rise to 40 only 27%.
A negative result would leave room for useful improvements.

Each reply proposes three inputs. One justified prediction that rejects
the affected result and accepts the repair is enough. We compare our
advice with a plain request. We average across two models and repeats
within each case. The **24 cases** supply the paired differences for a
95% interval. The 432 replies include a third request with existing
guidance, outside this comparison. We call a gain if the interval lies
above zero.

## First gain detected in at least eight trials out of ten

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

**If cases are available, use 36 with two repeats.** That costs the same
432 replies as 24 with three. It takes twelve more cases to prepare.
For a 20-point gain in the middle scenario, detection rises from
68% to 81%.

**Treat twelve people as a pilot.** Everyone starts plain. Six chosen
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
within 1.3 combined standard errors. We did not test any advice here.

In the [counts](results.txt) each row starts with a scenario and design
(cases/repeats, change or post), then positive calls from zero gain in
five-point steps. After the bar are counts in the same order for trials
with zero spread. These had no usable interval and count as no call.
To reproduce them with [Blood 0.0.23](../../docs/checker.md), run
`blood run` here. [Source](power.blood)
