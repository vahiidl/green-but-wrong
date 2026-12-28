# Can people use these tasks and instructions?

**Draft of 28 December 2026.** Six people who write research software
try the tasks on paper. We ask what they misunderstand and how long
they need. Everyone tries the advice. Practice and different functions
can change scores, so we draw no conclusion about effectiveness.
Separately, two research groups try the instructions on a real change each.

## Choose the text

Compare the two [advice texts](../run/PLAN.md) by confirmed catches
across all scheduled test files, including verified expected failures. Use the one with more catches.
If tied, use the one with fewer confirmed wrong rejections. If still
tied, use ours. Keep the plain request as the comparison even if it did best.
If the [model comparison](../advice/PLAN.md) showed no gain or left
the verdict open, say so and run the pilot with the same choice.
Count one wrong rejection per file with a confirmed false alarm.
Doubtful rejections never break a tie. Give people the chosen text
unchanged and tell them to skip steps requiring tools.

## Run the session

People work individually. Allow four hours including a break. Everyone
tries three functions with the plain request and three others with
the chosen text. Each block has two errors and one correct function.
People may skip tasks or stop. Record incomplete recruitment.

## Fallback

If no [independent engineer](../advice/PLAN.md#check-the-authors-judgements)
is available by registration, declare this before the runs and invite
twelve people instead. Everyone starts plain. For the second block,
randomly choose six to use the advice. The other six continue without it.
Only in this fallback, calculate each person’s change in catch share
(second block minus first). Report the difference in mean changes
(advice minus plain) with the [pooled 95% interval](../power/PLAN.md#people)
as a rough estimate.
The calculation assumes six complete pairs of blocks per group. If any
are missing, report the counts and gaps and leave the comparison open.

## Report combined results only

Count catches and false alarms separately. Any wrong prediction on a
correct function is a false alarm. Report minutes per task, counts of
misunderstandings by topic, tasks skipped and how many people stopped.
Publish only totals, timings and any fallback comparison. Never
publish names, individual answers, results or quotations.
