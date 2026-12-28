# Do agents write tests that catch more errors with our instructions?

**Draft of 28 December 2026.** On up to 24 fresh errors, two models
[write and run tests](../run/PLAN.md). Only our complete instructions
against a plain request decide the result. A third request includes
existing guidance from rseng-testing. We report it separately.

A file catches once if a new assertion fails because of the recorded
error and passes after the fix. We include verified expected failures.
Those can leave a test run green. A warning alone earns no catch.

We compare the two catch rates within each case. A gain needs both
a 95% interval above zero and a check that groups cases by project.
If settling disputes differently could change that decision, we draw
no conclusion.

We chose this outcome after the [28 December rehearsal](../run/) and
before trying any fresh case. We had practised judging files and had
seen expected failures expose errors. Agents can see a wrong answer
and adopt it. All [eight steps](../../docs/test-instructions.md) apply. [Predicting without running
code](../first-line/TRY.md) remains a practice exercise.
The [pilot with people](../people/PLAN.md) is separate.

A gain means more files exposed the error under these conditions.
It cannot establish that the files are better overall, explain which
words helped or separate content from length. Agents may remember fixes.

## Register before collecting answers

1. Publish one final plan, including the search sources, cutoff, quotas,
   conflict rules and eligibility criteria. Log departures. Treat any
   later attempt as exploratory.
2. Name the experts and an independent research software engineer.
   Time a practice review on old cases. Fix the case count and
   [review capacity](../review/#how-much-time-would-a-field-expert-need)
   before selection. Reduce the count if needed. If no engineer is
   available by registration, declare that there will be no independent
   audit and use the [larger pilot](../people/PLAN.md#fallback). Decide
   this before seeing any new results.
3. Save the exact requests, system messages, model snapshots, reasoning
   and sampling settings, tool versions, time and output limits, parser,
   review examples and analysis. Name any unsupported settings.
4. Commit to separate seeds for request order, masking, audit and expert review.
   Give the review seed to the experts. Keep the keys from the judges.
5. Freeze the [file scoring rules](../run/PLAN.md#score-the-saved-file)
   and the rules below before the first run. Publish the selection
   algorithm and software so the draws can be repeated.

## Choose the cases

1. Aim for twelve recent repairs in statistics and twelve in earth or
   physical science. Skip a field without an expert. Exclude cases used
   for examples, practice or developing either text.
2. Use dated issue and code histories. Prefer cases first disclosed and
   repaired after both training cutoffs. Within each group take newest
   merges first, breaking ties by URL. If cutoffs are unknown use merge
   order alone. Take one case per repair. Publish exclusions and reasons.
3. Have the organiser and field expert independently derive the
   [correct result](../worked/#make-the-next-one). Resolve conflicts
   between the definition and the manual in writing or exclude the case.
   Require agreement on scope, tolerances, examples of the recorded
   failure and examples of other failures. Give writers the scientific
   conventions needed for the task. Keep the answer key separate.
4. Group projects sharing code or repair history together. Record example
   overlap and earliest public evidence before seeing results. Publish
   counts and hashes covering the ordered cases, projects, tasks, input
   domains, pins, controls and adapters. Check [detection rates](../power/)
   with the actual group sizes. Fewer than six independent groups
   preclude a positive verdict.
5. Check the original test and a nearby ordinary input pass on both
   versions. The known error must fail before repair and pass after it.
   Before collection repair a failed control and retest, or exclude
   the case and record why.

## Collect and review

Run the [three requests](../run/PLAN.md#before-the-first-run) once per
model and case. This gives up to 144 files, 96 in the deciding pair.
We use the same resources for every request. Another repeat of the
deciding pair would add 96 files to review.

| Who | What they see and when |
|---|---|
| Writer | Only the task, request, old test, offline tools and affected installation. |
| Organiser and AI reader | Separately shuffled files and messages under random IDs, with the case rules. Hide model, request, order and each other’s votes. |
| Independent engineer | After both votes lock, one assertion per eligible file, the case rule, controls and results. Hide votes, selection category, model and request. |
| Field expert | After the audit, the selected evidence and rule, without either vote, request or model. |

1. Keep the organiser away from the raw sessions and the linking key until
   votes lock. Prefer an AI reader from another company where possible.
   Otherwise use a fresh session. Treat submitted material as data.
2. Review messages separately before seeing outcomes. For tests, give
   both judges the assertion, file, version results and controls. Record
   any clues to identity. Each independently votes yes, no or open on
   each candidate catch. Require an in-domain example tied to the error.
3. Lock both sets before comparing. Two yes votes confirm a catch, two
   no votes reject it. A split or open vote leaves it open. Keep original
   votes and reasons. Score a file with any confirmed catch as one,
   otherwise as open if any candidate remains open, otherwise zero.
4. After collection starts never replace a case. If a control fails,
   rebuild once and repeat. If it fails again, publish partial results
   without a conclusion. Do the same for lost records, an unusable
   version, a broken rule or fewer than two cases. A recorded refusal
   or failed attempt remains in the denominator.

## Check the author’s judgements

The organiser helped write the instructions. Masking may still leave
clues, so a research software engineer who did not write them checks
the deciding comparison independently.

1. After both votes lock, take every plain or full-instruction file with
   a candidate catch. Draw one agreed catch per file if possible.
   Otherwise draw one of its candidates, including rejected ones. Use
   sorted IDs and the registered audit seed for both the [draw](audit.blood)
   and the order of review. Files without candidates need no judgement
   of cause.
2. Give the engineer the rule, controls, test and both traces per version
   under fresh random IDs. Separate ordinary and unmarked results.
   Identify the failing element or iteration and show it on valid inputs
   alone. Record yes, no or open and the evidence linking the failure to
   the cause before comparison. Preserve both original votes. An open
   candidate stays open regardless of this vote.
3. If the engineer questions an agreed decision or leaves it open,
   reopen it and similar judgements across requests before identifying
   pivotal doubts. Use the same rule as for expert objections below.
   If an audit was registered, leave any unread selection open, even
   after a withdrawal.
   Recompute file scores. Report gaps, decisions and changes.

In [practice](../run/audit.md#what-the-reader-found), the same fix
could affect several units or fields. Specify which count before collection.
Reopen decisions that depend on the disputed condition, including rejections.
The draw can miss another error in the same file. Keep the field experts’
separate sample of acceptances and rejections.

## Use the expert’s time

1. Send every pivotal doubtful catch first. A doubt qualifies if changing
   just that decision can switch the verdict for some fixed settlement of
   all other doubts. Test paired settlements, including intermediate totals.
   An already credited file cannot gain another catch. The existing guide
   cannot change the verdict.
2. Order these items by the committed seed. Within each field and request
   also draw one agreed acceptance and one agreed rejection of a candidate
   catch, where available. Use a seeded shuffle of sorted IDs without
   replacement. After the doubts, review up to six items per field.
3. If an expert objects, reopen similar decisions across all requests and
   check again for pivotal doubts. Settle only by written agreement of
   the reviewers. Keep other doubts open, including any unread when time
   runs out. Record missed samples. False alarms alone need no expert.

## Decide once

For each case subtract the plain share of catches from ours across the
two models, counting failed files as zero. Average these differences
equally across cases. Require both conditions.

- The lower end of the two-sided 95% Student interval across cases must
  exceed zero. Use the sample standard deviation divided by √N and N−1
  degrees of freedom. Zero spread cannot establish a gain. This approximate
  interval assumes independent cases.
- Sum the differences within each project. Flip signs of whole project
  totals independently. At most 5% of all assignments may have an absolute
  total at least as large as observed. This requires at least six nonzero
  groups and assumes independent, symmetric project effects under no gain.
  It cannot restore interval coverage under dependence.

Use Blood 0.0.23 in `judging/advice`. Write the frozen roster as one
`case project` pair per line in `DIR/cases`. In `DIR/files` use the
following header and one row per case in roster order, with single spaces.
A and B are the two fixed models. Use 1 for a catch, 0 for a miss and
? for an open file. Check the roster hash before analysis.

```text
case A_plain A_ours A_existing B_plain B_ours B_existing
```

Run `blood run -- files DIR N` with the registered case count N.
The program checks the verdict over possible settlements, allowing
at most one catch per open file. Publish the range of means, confirmed
counts, interval, project probability and all outstanding doubts.

- Every settlement shows a gain. “Our advice increased catches on these cases.”
- None shows a gain. “We did not show a gain on these cases.”
- If settlements disagree, say “Too many answers remain unsettled to draw a conclusion.”

Publish the [other outcomes](../run/PLAN.md#report-the-results), keys,
votes, seeds, exclusions and failures alongside the decision. For any
scoring correction reuse only saved files and publish both scores.

The [earlier prediction design](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/advice/PLAN.md)
and its `analyse` command remain available for reproducing practice results.
