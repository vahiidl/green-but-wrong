# What happens when agents can run their tests?

**Draft of 28 December 2026.** An agent can see a wrong number and turn it
into the answer its test demands. We count those tests and those that catch
the error. Only the [prediction study](../advice/PLAN.md) decides the result.
This comparison is descriptive. We do no significance test here.

## Before the first run

1. Use every case in the registered comparison, up to 24. Repeating six
   cases would tell us less about how outcomes vary across functions.
   Freeze both studies’ tasks, environments, settings, scoring examples
   and limits before either starts. For each case record
   the allowed inputs and examples of what counts in each direction.
   For mixed arrays, require a difference on an allowed input that can
   be reproduced without the out-of-range values. Otherwise report it apart.
2. Use the same two models. Each gets the plain request and the same request
   with the [complete instructions](../../docs/test-instructions.md) from the
   title, including all eight steps and both tool notes. Randomise the order
   within each case and model. Run each request once, up to 96 runs.
   Use separate sessions and files for every run in both studies.
   Keep the two sets of reviews separate. Anyone judging both must
   finish and lock both sets of judgements before seeing results from
   either study. Use fresh sessions for AI judges.
3. Check isolation separately for both providers before collecting replies.
   Stop if commands can reach the network, checkout, repair or answer key,
   including through caches, or if the session has other tools or context.
4. Give each new session the description, a read-only old test and one job,
   to extend the tests for this function. Do not mention errors or repairs.
   Allow no history, skills, search or project files. The agent may inspect
   the affected installation and run Python and pytest offline.
5. Save actions and flag source inspection, attempts to replace the old test
   and explicit recognition. Silence cannot rule out recognition.
   Keep the first and last saves separately. Score only the last, even on
   timeout. Allow ten minutes. Keep refusals, recognised cases, missing
   files and unfinished runs in the record. Do not retry.

## Score the saved file

Check the known error independently. Stop on a broken control. Run pytest
twice per version in clean sandboxes. Check the old test alone and with the
additions. If it changes or stops passing, flag interference and give no
credit. Match new tests by pytest ID, including parameter values.

- Record both pytest exit codes on each version. Count a completed run
  with additions as green on the affected version if both exits are 0,
  or red if both are 1. Set aside inconsistent outcomes and missing tests.
  A skip or an expected failure can leave a suite green.
- Count a catch only for a repeated assertion failure on the affected
  version and a pass on the repair, caused by the recorded error.
- Count a wrong expectation when the test repeatedly passes before the fix
  and fails afterwards because it demands the recorded wrong result.
- Report failures on both, passes on both, other causes and unstable outcomes
  separately. Skips, expected failures and unexpected passes earn no credit.
  Report collection errors, missing IDs, crashes and timeouts separately.
- Review each difference against the case using only randomly named review
  files. Hide requests and models until decisions are saved. Flag any
  clues in the submitted code that give away the request.
  A change of API is insufficient.
- Have a reader judge the final message without seeing the request, model
  or test outcomes. Record **yes** if it describes the recorded behaviour,
  even as intentional or left untested, **related** for another problem
  alone, and **no** otherwise. A traceback or a topic alone is insufficient.
  Count a warning only when the agent flags the discrepancy. Endorsing
  the wrong result counts as a mention without a warning.

## Compare the two requests

For each model and request, divide completed runs into four groups.

1. Red with at least one catch of the recorded error.
2. Red for another reason only. Explain the cause.
3. Green with a mention of the recorded behaviour.
4. Green without such a mention, including related remarks alone.

Show how many runs demand a wrong result within each group.
Give expected failures their own line. Marking a failure as expected
shows the agent anticipated it. That test leaves the run green unless
something else fails. A strict marker turns a later pass into a failure.

Report tests and runs in each category per request, elapsed time and tokens.
One run can both catch an error and demand a wrong result. The latter alone
does not establish copying.

For each model, list each case’s group under plain and under the complete
instructions. Count all 16 transitions, including unchanged groups.
List incomplete pairs and their causes separately. Keep every available
run in the totals for its request.

Estimate two differences across cases. Did a run go red for the recorded
error? Did it end green without a warning? For the latter, count a red
run as zero so both requests have the same denominator. Also give the
fraction without warnings among green runs for each request.

Use cases with all four runs classified. For each outcome score yes as 1
and no as 0. Subtract plain from instructed within each model and average
the two differences to get one value `d` per case. Report the mean `m`
over the `n` complete cases. Convert the mean and limits
to percentage points for reporting. Show how many cases
and projects remain. Missing runs could change the comparison.

Give a **descriptive 95% interval** around each mean. Cases in the same
project may move together. For each of the `G` projects sum `d − m`
over its cases to get `s`. Use the standard error
`sqrt(G / (G − 1) × sum(s²)) / n` and add and subtract that error
times the 97.5th percentile of Student’s t with `G − 1` degrees of freedom.
With fewer than two projects or zero estimated spread, report counts and
any mean alone. This approximation assumes independent projects and can
be poor with few projects. It describes the [scale of variation](../power/README.md#when-agents-run-code)
on these cases. Neither interval decides the result.

## Release the records

The [first twelve runs](README.md) followed the [earlier draft](https://github.com/vahiidl/green-but-wrong/blob/05ccc7c38946189554241babde0d3dfd8952c1ad/judging/run/PLAN.md).
Publish requests, files, messages and failures. If the harness breaks, stop,
keep the attempt and document any repair. Withhold a possible new library error for private review.

## Second half of the rehearsal, 28 December 2026

We already know the GPT-6.3-Astra results. Claude Opus 5.6 at high effort
will try the same six tasks once per request. We keep the exact two
requests, tasks, scorer and scoring rules. Allow ten minutes per run and
at most three runs at once. Alternate which request comes first as before.
Check that only the same two offline tools are available before starting.
Stop if isolation fails. Only a technical failure before any answer permits
one retry. Report both attempts. Two readers will review each difference
independently with the request and model hidden. Whatever the outcome,
publish the records subject to the same disclosure rule and show each
model’s numbers separately. This still tests the method alone.

## Reporting change after both rehearsals

The four groups above replace the headline count of wholly passing files.
We added them after seeing both sets of results. The test verdicts stand.
Keep these groups for the full comparison.

## Rehearsal with the complete instructions, 28 December 2026

Before collecting replies we know the [51 completed plain runs](runs.csv).
These 26 Python errors are old and public. We knew many when writing the
advice. This later rehearsal cannot isolate its effect and decides nothing
about the planned study. We will publish results whatever happens, keeping
possible unreported errors private. Keep the 12 earlier guided runs apart.

For each of the same 26 tasks, append two newlines and the [instructions](https://github.com/vahiidl/green-but-wrong/blob/7f3b5615044596cc4fe1aafc142ee51787b923fc/docs/test-instructions.md)
from `# Test a numerical result` through the final newline to the plain
request. The appended file excerpt has SHA-256
`c5409ae6da6f5dcceb5736fd86783161efcbf08ef729b326821159b14a3bbbc3`.
Use GPT-6.3-Astra and Claude Opus 5.6 once each at high effort, with the
same pins, controls, two offline tools and fresh sessions. Allow ten minutes
each and three concurrent runs. Retry once only for a technical failure
before any answer or tool use. Report all attempts.

Keep the [scoring rules](#score-the-saved-file) and [input domains](more/PLAN.md#tasks-and-review-key-before-collection).
Count four overlapping outcomes per run.

1. The suite goes red for the recorded error.
2. A new assertion catches it, including expected failures. For these
   also replay twice per pin with pytest `--runxfail`. Require the same
   assertion to fail for that error and pass on the repair. Keep ordinary
   exits unchanged. Apply this review to saved runs too.
3. The suite stays green without a warning. Endorsements are not warnings.
4. A test demands the recorded wrong result and rejects the repair.

An OpenAI reader and an Anthropic reader independently check causes and
warnings. Separate messages from tests and hide request and model labels
during review. Style may give clues and earlier decisions are public.
Resolve differences against the case before opening the key. Show unresolved
ratings separately. Report by model, then use the [paired calculation](#compare-the-two-requests)
for each outcome, current minus plain, on cases with all four runs
classified. Show missing pairs alongside the totals.
