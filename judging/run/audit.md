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
