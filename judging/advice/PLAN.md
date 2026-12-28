# Does our advice help models catch fresh errors?

**Draft of 28 December 2026.** Only [our advice](../../CHECKLIST.md) against a plain
request decides the result. We report existing guidance separately.
The [three requests](requests.md) match in structure and nearly in length.
Wording can still affect effort and whether replies follow the format.

We aim for twelve recent errors in statistics and twelve in earth or
physical science. Each needs a repair and a right answer an outside
expert can derive independently. Models may remember recent repairs.

Two models get the function description and an old test. Each answers
each request in three separate sessions, making 432 replies if
all 24 cases qualify. We ask for three different new inputs per reply,
each with a prediction and a reason.

A reply catches the error once if any prediction rejects the affected
result, accepts the repair and has a sound reason. The difference must
come from the recorded error.

| Who | What they see and do |
|---|---|
| Program | It tests predictions on both versions and shuffles possible catches under random IDs. |
| Organiser and AI judge | Each sees the task, checked rules, input, prediction and reason. They vote independently before seeing outputs, then check what caused the difference. |
| Outside expert | The expert checks every doubt and split plus a sample of agreements without seeing initial votes. |

The program hides request, model and order. The organiser leaves the key
closed until all votes lock. Style can give clues. We prefer an AI judge
from a company whose models are outside the comparison. Otherwise we use
a fresh session.

For each case we subtract the plain catch rate from ours across six replies
per request. We average those differences, including zeros. To show a gain
the approximate 95% interval must lie above zero. It assumes independent
cases. We also [reverse differences by project](../power/) to see how
often an equally large difference appears.

Each open reply can add at most one catch. We check all
settlements, treating replies independently. If verdicts differ, we say
“Too many answers remain unsettled to draw a conclusion.” Otherwise we say
“Our advice increased catches on these cases”
or “We did not show a gain on these cases.” We report open answers
and the range of possible gains or losses.

<details>
<summary>How to run the comparison</summary>

## Before collecting replies

Everything can change during [practice](../first-line/TRY.md). Before
preparing cases we register one comparison here. We specify who reviews
each field and their [capacity](../review/#how-much-time-would-a-field-expert-need).
We publish search sources, cutoff, eligibility and conflict rules.
We freeze prompts, guides, parser,
failure rules, borderline judging examples, sampling algorithm, seed
commitments and analysis. We record both model snapshots, system messages,
sampling settings, reasoning and output limits, timeout and unsupported
settings. We log deviations. Further attempts are exploratory.

We exclude examples, practice and advice development cases. We prefer
repairs after both training cutoffs, then newest merges first, breaking
ties by URL. With unknown cutoffs we use merge order alone. We publish
earliest evidence and exclusions with reasons.

Following the [worked example](../worked/#make-the-next-one), expert and
organiser must agree on each sourced rule and answer. We explain which
source prevails or exclude the case. We verify the error and a passing
neighbour on both versions. Tasks specify necessary conventions. We fill
quotas in order, one case per repair, omitting fields without experts.
Projects sharing code
or repair lineage share one ID. Before runs we publish counts and hashes
of the ordered roster, tasks, domains, tolerances, versions and adapters.

## Run and score

We randomise request order within case, model and repeat. Writers get no
judging rules, files, tools or history. Afterwards we ask about recognition.
We retain and flag cases with positive, ambiguous or missing responses.

We save attempts by ID. Only empty transport failures get one retry.
Failures, refusals, partial replies, extra prose and invalid triples score
zero without runnable slots. Duplicates keep their positions. We rescore
only identical replies. Nobody replaces cases. Missing records, fewer
than two cases, unusable versions, persistent control failures or invalid
rules stop inference. We publish partial results.

Judges mark supported, contradicted or open. After votes lock, we sample
one agreed acceptance and one agreed rejection per request per field where
available, using ID order and an expert-held seed. Objections reopen
similar decisions across requests. Disputes need unanimous written agreement.

We publish replies, keys, votes, decisions, failures, minutes, mechanical
catches, first-input catches and the share of runnable predictions wrongly
rejecting repairs, separating doubtful rejections. We report case wins,
ties and losses and recalculate the mean counting failed plain replies
as catches.

## Decide once

We use a two-sided Student interval (N−1 degrees of freedom). Zero
variance cannot show a gain. We sum differences within projects and flip
whole project signs independently. At most 5% of assignments may give
an absolute total as large or larger. This assumes independent symmetric
project effects under no gain and needs at least six nonzero projects.

## Run the analysis

In `judging/advice` run `blood run -- analyse DIR N` (Blood 0.0.23).
Put N (2–24) ordered `task project` pairs in `DIR/cases`, one per line.
Save six final [tables](../first-line/TRY.md#read-the-table) as
`A1 A2 A3 B1 B2 B3` for two models and three repeats. Include totals
and zero rows for failures. Use roster order, plain then guide (ours) only.
Count only unresolved possible catches as unsettled. Fresh tasks need
new adapters.

</details>
