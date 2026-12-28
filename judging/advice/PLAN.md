# Does our advice help models catch fresh errors?

**Draft of 28 December 2026.** The [people pilot](../people/PLAN.md) is separate.
We compare [steps 1–6](../../docs/test-instructions.md) with a plain request
and report rseng-testing separately. A gain means this text helped here.
The [requests](requests.md) cannot separate content from length or structure.

We aim for 12 recent errors in statistics and 12 in earth or physical
science. Each needs a fix and an answer an outside expert can derive
independently. Models may remember repairs.

Two models see the function description and an old test. Each answers
each request in three separate sessions (432 replies for 24 cases).
We ask for three different new inputs, each with a prediction and reason.

A reply earns one catch if any prediction rejects the old result because
of the recorded error, accepts the repair and has a sound reason.
We also count catches without false alarms. Check that any runnable
prediction rejecting the repair is wrong before calling it a false
alarm. Separate catches with only doubtful rejections. Neither secondary
count decides the result.

| Who | What they see and do |
|---|---|
| Program | Tests both versions and shuffles predictions under random IDs. |
| Organiser and AI judge | See task, checked rules, input, prediction and reason. Vote independently before seeing outputs, then check causes. |
| Outside expert | Checks every doubt and split plus sampled agreements without seeing votes. |

The program hides request, model and order until votes lock. The organiser
keeps the key closed. Style can give clues. Prefer an AI judge from a
company outside the comparison. Otherwise use a fresh session.

We average each case’s difference in catch rates (ours minus plain,
six replies each), including zeros. A gain requires an approximate 95%
interval above zero, assuming independent cases, and a passing
[sign flip test by project](../power/).

Each open reply can add one catch at most. We check all settlements independently.
If verdicts differ, we say
“Too many answers remain unsettled to draw a conclusion.” Otherwise we say
“Our advice increased catches on these cases”
or “We did not show a gain on these cases.” We report open answers
and the range of possible gains or losses.

<details>
<summary>How to run the comparison</summary>

## Before collecting replies

Everything can change in [practice](../first-line/TRY.md). Register one comparison
here before preparing cases. Log deviations. Later attempts are exploratory.

1. Name each field’s reviewers and
   [capacity](../review/#how-much-time-would-a-field-expert-need). Publish search
   sources, cutoff, eligibility and conflict rules. Freeze prompts, guides,
   parser, failure rules, borderline judging examples, sampling algorithm,
   seed commitments and analysis.
2. Record both model snapshots, system messages, sampling
   settings, reasoning and output limits, timeout and unsupported settings.
3. Exclude examples, practice and advice development cases.
   Prefer fixes after both training cutoffs, then newest merges first,
   breaking ties by URL. With unknown cutoffs use merge order alone.
   Publish earliest evidence and explain exclusions.
4. Fill quotas in order, one case per repair. Skip fields without experts.
   Expert and organiser must agree on each [sourced rule and answer](../worked/#make-the-next-one).
   Explain which source prevails or exclude. Verify the error and a passing
   neighbour on both versions. State conventions in each task.
5. Projects sharing code or repair lineage share an ID. Before runs
   publish counts and hashes of the ordered roster,
   tasks, domains, tolerances, versions and adapters.

## Run and score

- Randomise request order within case, model and repeat.
  Give writers no judging rules, files, tools or history. Afterwards ask about
  recognition. Flag positive, ambiguous or missing responses. Include
  all cases. Also report results excluding cases either model recognised.
  This second result cannot change the decision.
- Save attempts by ID. Retry only empty transport failures once.
  Failures, refusals, partial replies, extra prose and invalid triples score
  zero without runnable slots. Duplicates keep their positions. Rescore only saved
  replies, for example after fixing the scorer. Never collect replacements.
  Publish both scores.
- Judges mark supported, contradicted or open. After votes lock, sample
  one agreed acceptance and one agreed rejection per request per field where
  available, using ID order and an expert-held seed. Objections reopen
  similar decisions across requests. Disputes need unanimous written agreement.

Never replace cases. Stop inference and publish partial results for missing
records, fewer than two cases, unusable versions, persistent control failures
or invalid rules.

## Run the analysis

Fresh tasks need new adapters. Use Blood 0.0.23 in `judging/advice`.

1. Put N (2–24) ordered `task project` pairs in `DIR/cases`, one per line.
2. Save six final [tables](../first-line/TRY.md#read-the-table) as
   `A1 A2 A3 B1 B2 B3` for two models and three repeats. Use roster order,
   plain then guide (ours) only. Include totals and zero rows for failures.
   Count only unresolved possible catches as unsettled.
3. `blood run -- analyse DIR N`

## Decide once

Use a two-sided Student interval (N−1 degrees of freedom). Zero variance
cannot show a gain. Sum differences within projects and flip whole project
signs independently. At most 5% of assignments may give an absolute total
as large or larger. This assumes independent symmetric project effects
under no gain and needs at least six nonzero projects.

Publish replies, keys, votes, decisions, failures, mechanical and first-input
catches, and the share of runnable predictions wrongly rejecting repairs.
Separate doubtful rejections. Report case wins, ties and losses. For each
case give model runtime, organiser time and judge time in minutes. Omit
per-reply timings.
Recalculate the mean counting failed plain replies as catches.

</details>
