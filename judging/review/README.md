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

The [fresh trial](../advice/PLAN.md#use-the-experts-time) scores test files.
Each expert has two sessions to check the science and two for disputed
catches and the audit. Each four-hour session includes a 20-minute break.
Nobody has timed these tasks. We will time practice before fixing the
number of cases.

- At 35 minutes per worked answer, six fit per session. The expert
  independently derives the answer and checks the rules, domain and
  tolerances. With twelve cases this takes 420 of 440 working minutes.
- At 15 minutes per disputed item, two sessions hold 28. Allow six for
  the fixed sample, including rejected catches. That leaves 22 for
  pivotal doubts. At 20 minutes each the allowance falls to 16.
- In the [rehearsal](../run/#how-we-checked), independent readers
  differed on 19 of 406 test decisions in 112 files. At 19 per 112
  files, 48 deciding files per field would bring about eight differences
  before checking which could change the verdict. Even twice that rate
  plus six samples gives about 22 items. This is a scenario, not an
  upper bound. Disputes can cluster, and audits can reopen decisions.
  Report missed reviews. Unread doubts stay open.

## What an independent engineer checks

The [audit](../advice/PLAN.md#check-the-authors-judgements) covers at
most 96 files, one candidate each. The engineer needs the rule, the
assertion and inputs, controls and both traces per version. Separate
marked from unmarked runs. Show the failing element on valid inputs alone.
Hide the request, model, votes and reason for selection. Ask for yes, no
or open and one line linking the failure to its cause. This is the same question a
field expert answers on an individual disputed or sampled assertion.

Six sessions allow 22 working hours after breaks. Allow two hours to
practise and ten minutes per selection, including reading the file.
Even 96 would take 16 hours, leaving four for queries. These are
untimed estimates. At 15 minutes each, only 80 would fit after
practice. Check capacity before registration. Reopened decisions
may also increase the field experts’ workload.

## What the two judges read

Both the organiser and an independent AI reader check all files and
messages under random IDs. They judge causes and warnings separately.
The original [prediction exercise](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/review/README.md#how-much-time-would-a-field-expert-need)
had different units and a different sample.

For planning, count every item except a straightforward pass on both
versions. The [saved runs](../run/runs.csv) give these rates.

| Request | GPT items / files | Claude items / files | Expected items for 24 cases |
|---|---:|---:|---:|
| Plain | 49/26 | 131/25 | 171 |
| Complete instructions | 76/24 | 193/25 | 261 |
| Existing guide | No data | No data | 261 assumed |

Multiply each model’s rate by 24 before summing. The existing guide
gets the higher observed workload. One session per model, case and
request gives **144 files and about 694 flagged items** before rounding
the rows. Allow two hours for setup, five minutes per file including its
message and five more per flagged item. That makes **72 organiser hours**.
These times are guesses for one human review with a separate AI reading.
A second run for plain and ours would bring 240 files and about 116 hours.
Time a rehearsal and reduce the case count before registration if needed.
