# Can people use these tasks and instructions?

**Draft of 28 December 2026.** Twelve people who write research software
try the tasks on paper. With six people per group, even [a large benefit
could be hard to detect](../power/README.md#first-gain-detected-in-at-least-eight-trials-out-of-ten).
We use this pilot to find out which tasks people misunderstand and how
long they take. It cannot establish that the advice works for people.

## Choose the text

Compare the two [advice texts](../run/PLAN.md) by confirmed catches
across all scheduled test files, including verified expected failures. Use the one with more catches.
If tied, use the one with fewer confirmed wrong rejections. If still
tied, use ours. Plain stays the comparison even if it did best.
If the [model comparison](../advice/PLAN.md) showed no gain or left
the verdict open, say so and run the pilot with the same choice.
Count one wrong rejection per file with a confirmed false alarm.
Doubtful rejections never break a tie. Give people the chosen text
unchanged and tell them to skip steps requiring tools.

## Run the session

People work individually. Allow four hours including a break. Everyone
tries the same three functions with the plain request. Then randomly
assign six people to receive the chosen text and six to continue plain.
Both groups try the same matched set of three other functions. Each
block has two errors and one correct function. People may skip tasks
or stop.

## Report combined results only

For each person, calculate the change in the share of errors caught
(second block minus first). Report the difference in mean changes
(advice minus plain) with the [pooled 95% interval](../power/PLAN.md#people)
as a rough estimate.
The calculation assumes six complete pairs of blocks per group. If any
are missing, report the counts and gaps and leave the comparison open.

Count catches and false alarms separately. Any wrong prediction on a
correct function is a false alarm. Report minutes per task, counts of
misunderstandings by topic, tasks skipped and how many people stopped.
Publish only group totals, timings and the combined comparison. Never
publish names, individual answers, results or quotations.
