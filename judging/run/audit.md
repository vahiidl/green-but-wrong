# Can another reader check the cause of a failure?

**Rehearsal plan, 28 December 2026, before the independent reading.**
Use the [22 complete functions](runs.csv) at [601f323](https://github.com/vahiidl/green-but-wrong/tree/601f323804872473f6d7997f07a46dda278b0868/judging/run).
Keep the plain and current requests only. Use public totals for the
decision check but draw only from files with published tests. Report
how many files this leaves out. Do not collect any new tests.

## Draw one assertion per eligible file

1. Take every `check-catch` in the saved verdicts and every candidate
   from [replaying expected failures](xfail.json) with the mark removed.
   Check the repeated outcomes against the saved records. Exclude files
   with no candidates. The record gives settled decisions, not the
   original vote pairs by assertion. Use those settled catches as the
   agreed pool for this exercise. In the [study](../advice/PLAN.md#check-the-authors-judgements)
   use the two locked votes before resolving disagreements.
2. Sort file paths in Unicode order. Within each, put catches first
   and sort each group by decoded pytest ID. Supply one line per file
   to [the draw](../advice/audit.blood) in `DIR/pools`, with path,
   number of catches and number of candidates separated by single spaces.
   From `judging/advice` run `blood run -- audit DIR 702812`.
3. With seed **702812**, advance the Park–Miller generator once per
   file. Draw from catches if any, otherwise from all candidates. The
   output gives one-based positions in shuffled review order. Use
   separate random IDs. Publish the selection and votes after review.

## Read and compare

Give one fresh AI reader the rule, assertion with context, controls and
both repeated results, including unmarked results where needed. Hide
paths, writer, request, prior decisions and selection category. Ask for
yes, no or open with one reason, and record missing evidence. Style
or public examples could give clues. This exercise cannot replace an
outside engineer or tell us how long a person needs.

Compare the first votes to the settled record. Count open as disagreement.
Reopen each challenged decision and those relying on the same disputed
condition in the same case across both requests. Report direct and
related counts separately. Keep every other decision fixed. A file with
another confirmed catch still scores one. Test whether changing one
reopened decision can switch the [two-check verdict](../advice/PLAN.md#decide-once)
for any fixed settlement of the other doubts. Use all 22 cases, with
unavailable files fixed at their published scores. This is a check of
the review procedure only. It cannot establish an effect on fresh cases.

## What the reader found

Of 88 matched files, **37** had public candidates, **30** of those
selections agreed with the settled record and **seven** were challenged.
The [plan and seed](https://github.com/vahiidl/green-but-wrong/commit/a9260c0f14244a32914aad25bf9ea88d030bce07)
were public before the reading. Of the 72 published files, 35 had no
candidate. We left out 16 unavailable files, including ten credited ones.
We cannot check agreement there.

We replayed the 37 files and drew from 216 candidates. Fourteen files
were plain and 23 had instructions. Ten selections needed the expected
failure mark lifted. A fresh AI reader saw the rule, controls, test code,
first failure trace and both attempts’ outcomes under a random ID.
The [first votes and reasons](audit.tsv) follow the review order.
Record paths are relative to this directory. The reader accepted 28 of
35 credited items, agreed on both rejections and left none open.

These are the conditions we judged similar after reading the objections.
Both accepted and rejected decisions can depend on the same condition.

| Disputed condition | Challenged | Other decisions to reopen |
|---|---:|---:|
| A polar motion field fails before refraction is checked | 1 | 6 |
| The conversion uses milliseconds or microseconds instead of femtoseconds | 3 | 14 |
| A cutoff removes a value despite the rule against trimming | 1 | 1 |
| The noncentral t probability uses the opposite shift at zero | 1 | 2 |
| Fractional weights change a Yule distance but leave it nonzero | 1 | 1 |

To reproduce the groups in table order, use the polar motion parameters
`xp` and `yp` in 09, all non-femtosecond conversions in 27, both calls
actually dropping a value in 42, the three zero arguments in 43 and
the two `w1` rows in 45.

**None of the 31 decisions could switch the verdict.** Other confirmed
tests still caught the error in each affected file except the two
instructed minimum files. One credited test removed −5, while a rejected
test also removed a value. Leaving both open gives 29 to 31 catches
against 15. All four settlements pass both checks with the other scores
fixed. Even here the scope matters. Opening every candidate in all 11
files touched by these conditions instead would leave the verdict unsettled.

The original scores stand as recorded. This check illustrates how reviewers can
disagree about the boundary of an error. Specify whether a cutoff that
removes nothing counts as trimming. Show the failing element in isolation,
each trace and the link to the cause. Comments, names and repeated helpers
can give clues even without labels. An AI reading cannot substitute for
independent human review or estimate how long it takes.
