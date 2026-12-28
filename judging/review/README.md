# Would you trust the expected result?

Two AI readers tried the draft on twelve predictions from earlier trials.
**Both left the same six predictions open.** We deliberately included
six predictions on which the original judges disagreed. Four of those
remained open. The [key](key.md#what-the-text-can-settle) shows both
readings. Save it for last if you want to try the exercise.

The tests cover statistics, image coordinates and climate science. Each
has a short manual, input, prediction and the writer’s reason for the
calculation. A calculator is enough.

1. Download [packet.html](packet.html) using **Download raw file** on
   GitHub. Open the saved file in a browser. It works offline.
2. Print all six pages on A4 at 100% with browser headers and footers off,
   or read on screen and fill in [form.csv](form.csv). The instructions
   and three examples are on page one. The paper form is on page six.
3. For an independent reading, give each judge just those two files.
   Keep the first votes and explanations before comparing them. Nothing
   is submitted. The same text can be recognised or looked up, so ask
   judges to work from the packet alone.

**Practice only.** As of 27 December 2026 no person had tried this packet.

## After recording your votes

Open the [key](key.md) to compare calculations and the
[selection rule](selection.md) used in this exercise. The [draft trial](../advice/PLAN.md)
uses a different rule for unresolved answers.

We also [tried five extra rules on twelve different predictions](second/).

## How much time would a field expert need?

In the [earlier predictions](../quote/results.txt), 38 of 144 rejected
the affected result and accepted the repair. With the [written
rules](../promise/votes.txt), both judges left three of those 38 open
and agreed on the other 35. There were no split votes on those 38.
Without the rules, both left 20 of the same 38 open.

The [draft trial](../advice/PLAN.md#use-the-experts-time) gives the expert
open reasons that could change the main verdict, in the order fixed by
the seed. Then the expert checks a sample of agreements, one acceptance
and one rejection of a possible catch per request where available.
Both kinds passed on the repair. With at most six samples instead of
twelve, there are fewer chances to catch a shared mistake. Stop when
time runs out. Keep unread doubts open. Doubtful repair rejections
stay separate and never need expert review.

For twelve cases, plain and our advice give 36 predictions per case
(two models, three repeats and three inputs per reply). At the earlier
rate that gives 432 × 3/144 = **nine open reasons** on average before
checking which could change the verdict. We allow for all nine plus
six samples. Including the third request as before would give 13.5
open reasons. With the original twelve samples that was 25.5 reasons
or 4¼ hours at ten minutes each.

**Chance of finishing in one / two sessions (%)**. Each four-hour
session includes a 20-minute break. A reason must fit in one session.
The last two columns show the former scope with the same six samples.

| Minutes per reason | Places in one / two | Two requests | Twice the doubts | All three | All three, twice the doubts |
|---:|---:|---:|---:|---:|---:|
| 10 | 22 / 44 | 94.74 / 100 | 44.71 / 98.86 | 72.45 / 99.98 | 17.58 / 82.78 |
| 15 | 14 / 28 | 44.71 / 99.83 | 8.57 / 72.45 | 17.58 / 90.07 | 3.08 / 30.20 |
| 20 | 11 / 22 | 17.58 / 94.74 | 3.08 / 44.71 | 8.57 / 72.45 | 3.08 / 17.58 |

**Nobody has timed an expert.** Doubts clustered in two of six familiar
cases. The [calculation](../promise/workload.blood) draws twelve whole
cases independently with replacement, giving each the same chance.
The six counts were 0, 0, 0, 2, 1 and 0 per 24 predictions. For each of
the 6¹² draws we scale the total to 36 or 54 predictions per case,
double it in the pessimistic columns, round up once and add six samples.
Run `blood run -- workload` in `judging/promise` for the exact counts.
Even 100% applies only to this model. Time practice and allow for
reopened decisions.

### What the two judges read

Plan for **439 predictions per judge** if all 432 replies are runnable.
In the [earlier runs](../quote/results.txt), 38 of 144 predictions were
possible catches and one rejected the repair. At those rates, 1,296
predictions give 342 possible catches and nine repair rejections.
The [draft](../advice/PLAN.md#make-one-packet-for-the-judges) adds
88 randomly chosen decoys that pass both versions (351 divided by four,
rounded up). Each of the 24 cases gets at least one where available.

For the organiser and the AI judge individually that means **14 hours
38 minutes** at two minutes each or **21 hours 57 minutes** at three.
The organiser also checks the causes of the 351 differences after votes
lock. Nobody has timed either job. Expect the mix to vary. Judges may
be milder on selected predictions, so compare their agreement only
within this design. The earlier 144 were all judged.

### When agents run code

The [separate comparison](../run/PLAN.md) adds up to 96 files and final
messages to review. In the [51 plain and 49 current runs](../run/runs.csv),
78 files had 449 tests to check beyond straightforward passes. Count
catches, wrong demands, failures on both versions and other outcomes,
including inactive tests. Taking 24 times the average for each model and
request gives about **432 tests in 75 files** and 174 minutes of model time.
This replaces the estimate based on six functions with an earlier guide.

Allow about **46 organiser hours** for two hours of setup, five minutes
per file and message together and five more per flagged test. This is
an untimed estimate for one review, excluding case preparation and
independent second readings.
