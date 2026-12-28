# Does our advice help models catch fresh errors?

**Draft of 28 December 2026.** We compare [steps 1–6](../../docs/test-instructions.md)
with a plain request on up to 24 errors. We report the rseng-testing
excerpt separately. Only our advice against plain decides the result.

Each reply gives three new inputs with predictions and reasons. It earns
**one catch** if at least one prediction rejects the old result because
of the recorded error, accepts the repair and has a sound reason.

We average the difference in catch rates between our advice and plain
across cases. A gain needs both a 95% interval above zero and a passing
test that groups cases by project. If settling open answers differently
could change the verdict, we draw no conclusion.

Models predict results without running code. A gain would tell us
this text helped at that stage. We cannot tell whether it helps agents
revise tests after a run. The [requests](requests.md) differ in length and
structure as well as content. Models may remember repairs.
The [pilot with people](../people/PLAN.md) is separate.

## Before collecting replies

### Register the comparison

Freeze the tasks for this comparison and the [study with code execution](../run/PLAN.md)
before starting either. Keep their sessions, files and reviews separate.
If the same person judges both, withhold results from both until that
person has locked both sets of decisions.

You can still change anything in [practice](../first-line/TRY.md). Before
preparing cases, publish one plan here for the comparison that will
decide the result. Log any departures from it. Treat later attempts as
exploratory.

1. Name the reviewers for each field. Prefer an AI judge from a company
   whose models are outside the comparison. Otherwise use a fresh session.
2. Time a practice review to set each expert’s [review capacity](../review/#how-much-time-would-a-field-expert-need).
3. Publish where you will search for errors, the cutoff and the rules
   for eligibility and conflicts.
4. Save the exact requests, guides and system messages for both models.
5. Record the model snapshots, sampling settings, reasoning and output
   limits and timeout. Note any settings a model does not support.
6. Fix how you will parse replies and handle failures.
7. Give examples of borderline votes so the judges apply the same rules.
8. Publish the analysis and the algorithm for sampling agreements and
   ordering expert reviews. Commit to the seeds now so nobody can choose
   a favourable order later. The expert keeps the review seed.

### Choose the cases

1. Aim for 12 recent errors in statistics and 12 in earth or physical
   science. Skip a field if no expert can check it.
2. Exclude cases used as examples, in practice or to develop the advice.
3. Put fixes merged after both training cutoffs first. Within each group
   take newest merges first, breaking ties by URL. If the cutoffs are
   unknown, use merge order alone with the same tie rule.
4. Fill each field in order, taking one case per repair. Publish the
   earliest evidence for each error and explain exclusions.
5. Ask the expert to derive the answer independently. The expert and
   organiser must agree on the [rule and answer](../worked/#make-the-next-one).
   If a manual and a definition conflict, record which applies and why.
   Exclude the case if they cannot agree.
6. State the scientific conventions in the task so a writer can work
   out the answer without seeing the judges’ rules.
7. Build an adapter for each new task. The rehearsal covers only old tasks.
   Before collecting replies, check two controls. The known error must fail
   on the affected version and pass on the repair. A nearby input must pass
   on both. If a control fails, repair the case and check again or exclude
   it and publish the exclusion.
8. Give projects that share code or a repair history the same project ID.
9. Before running either model, publish counts and hashes covering the
   ordered list of cases, tasks, input domains, tolerances, versions and
   adapters.

## Run and score

### Collect the replies

1. For each case, run each of two models three times under each of three
   requests. Randomise the request order within each case, model and
   repeat. At 24 cases this gives 432 replies.
2. Start a fresh session for every reply. Give the writer its request
   with the function description and old test. Withhold the judging
   rules, files, tools and conversation history.
3. Ask for three different new inputs in order. Keep duplicates in their
   original positions so a later input cannot move into first place.
4. After the reply, ask whether the model recognised the error. Flag
   positive, ambiguous and missing responses. Keep every case in the
   main comparison.
5. Save every attempt by ID. Retry only an empty transport failure, once.
   Score a failed or refused reply, a partial answer, extra prose or an
   invalid triple as zero with no runnable predictions. Never collect
   a replacement.
6. If you need to score again, for example after repairing the scorer,
   use only the saved replies. Publish both scores.

**When to stop.** Once replies have been collected, never replace a case.
If a control fails, rebuild the environment once and repeat the check.
If the same control fails again, stop drawing conclusions and publish
partial results. Do the same if records are missing, fewer than two cases
remain, a version becomes unusable or a rule proves invalid. Keep a
recorded refusal in the comparison as a zero.

### Make one packet for the judges

1. Pool all models, requests and repeats by case. Run each prediction
   on both versions.
2. Have the program give each prediction a random ID and shuffle within
   each case. Keep this shuffled order in the key to replay the draw.
3. Include every possible catch (rejects the old result and accepts the
   repair) and every prediction that rejects the repair, even if it
   rejects both versions.
4. Add decoys from predictions that pass on both versions. Aim for one
   per four entries already included, rounding up across the whole packet.
   Draw one at random per case where available, even if that exceeds the
   target. Then draw from the remaining pool without replacement until
   you reach the target or run out. Record the random seed. Ignore request
   and model throughout the draw.
5. Give both judges the same packet in shuffled order. It says which kinds
   can appear and warns against guessing outcomes. It gives no labels or
   counts.

Judges might be milder if they think a selected prediction is likely to
matter. The same selection rule applies to every hidden request, though
writing style can give clues. Earlier judges saw all 144 predictions.
Their agreement rate cannot be compared directly with agreement on this
selection.

### Judge the predictions

| Who | What they see and when |
|---|---|
| Program | Keeps the full list and the reason each prediction was selected or omitted hidden until votes lock. |
| Organiser and AI judge | Each sees the task, checked rules, input, prediction and reason. Each votes independently before seeing either version’s output. |
| Field expert | Sees the evidence for the selected reasons after votes lock, without the votes, request, model or original position. |

1. As organiser, judge from the packet alone. Keep the selection record,
   seed and key closed until both sets of votes are locked. Do not compare
   entries with the original replies.
2. Have both judges mark each entry as supported, contradicted or open.
   Lock both sets before looking at differences. Record omitted predictions
   as “not judged, passed on both” in both sets.
3. Have the organiser check the cause of each difference. A possible
   catch must accept the repair and reject the old result because of
   the recorded error. Both judges must support the reason to give
   credit. If both contradict it, give no credit. A split or an open
   vote leaves it open.
4. For a prediction rejecting the repair, count a false alarm only if
   both judges voted against it and the rules show the prediction itself
   was wrong. A poor reason alone is insufficient. Report the rest as
   doubtful rejections. Never send these to an expert.
5. Keep the scores and the key linking each ID to its reply. The
   organiser needs these to see which replies could gain a catch.

### Use the expert’s time

1. Start with open reasons that could change the main verdict. To qualify,
   there must be a way to settle the other answers so that changing just
   this reason switches between gain and no gain. Compare settlements
   in pairs, keeping all other decisions the same. A reply already credited
   cannot gain another catch. The rseng-testing replies cannot decide
   the verdict either.
2. Give the expert those reasons in the order fixed by the seed.
3. Only then take the sample. Use the seed and ID order to choose one
   agreed acceptance and one agreed rejection of a possible catch per
   request in each field, where available. In both sets the prediction
   passed on the repair. The judges agreed on whether the reason held.
   The limit of six per expert applies only to this sample.
4. Reopen similar decisions across requests if the expert objects. Settle
   disputes only by unanimous written agreement.
5. Stop reviewing when the allotted time ends. Record any sample missed.
   Keep every unread or unresolved doubt open in the final analysis.

The organiser manages this review and records decisions separately from
the locked votes. The scorer does not select or order expert work.
The analysis checks whether open answers together can change the verdict.

## Run the analysis

Use Blood 0.0.23 in `judging/advice`. The rehearsal compares two
requests at a time. For the descriptive comparison use the same plain
replies and decisions.

1. Set `N` to the number of cases (2–24). Write one `task project` pair
   per line in `DIR/cases`, in the registered order.
2. Save six final [tables](../first-line/TRY.md#read-the-table) in
   `DIR` as `A1 A2 A3 B1 B2 B3` for two models and three repeats. Apply
   the recorded review decisions to copies of the scores. Keep the
   originals so readers can trace every change.
3. Check that the rows follow case order, plain then guide (ours) only.
   Include totals and zero rows for failures. Count only unresolved
   possible catches as unsettled.
4. Run `blood run -- analyse DIR N` with that directory and count.

## Decide once

For each case subtract the plain catch rate from ours, using six replies
on each side including zeros. Give each case equal weight. A gain needs
both checks below.

- The lower end of the approximate two-sided 95% Student interval on
  the mean must exceed zero. Use N−1 degrees of freedom. This interval
  assumes independent cases. Zero variance cannot establish a gain.
- Related cases may move together. Sum differences within each project
  and flip whole project signs independently. At most 5% of assignments
  may give an absolute total as large as the observed one or larger.
  This [test](../power/) assumes independent, symmetric project effects
  under no gain and needs at least six projects with nonzero totals.

Allow each open reply to gain at most one catch. Check all possible
settlements independently, including intermediate totals because the
interval width can change. Use exactly one conclusion.

- If every settlement shows a gain, say “Our advice increased catches on these cases.”
- If none does, say “We did not show a gain on these cases.”
- If they disagree, say “Too many answers remain unsettled to draw a conclusion.”

### Publish the record

1. Publish replies, keys, selection seed, votes, decisions and failures.
   For each judge, report how many decoys they marked as contradicted
   out of all decoys. This checks the judging. A sound number can still
   have a bad reason. Decoy votes never affect the score.
2. Report the mean, interval, project test, case wins, ties and losses,
   open answers and the range of possible gains or losses.
3. Show catches before judging reasons and catches by the first input
   alone. Report the share of runnable predictions wrongly rejecting
   repairs and give doubtful rejections separately.
4. Count caught replies with no repair rejection. Show additional catches
   with only doubtful rejections separately. Neither count decides the result.
5. Report model running time, organiser time and judge time in minutes
   for each case. Omit timings for individual replies.
6. Recalculate the mean treating failed plain replies as catches.
7. Also report the result without cases either model said it recognised.
   Neither recalculation changes the decision.

In the separate study with code execution, both models
write and run tests on every case once per request, plain and with the
complete instructions. These runs (up to 96) have no part in this decision.
