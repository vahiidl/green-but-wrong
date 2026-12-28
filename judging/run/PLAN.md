# What happens when agents can run their tests?

**Draft of 28 December 2026.** An agent can see a wrong number and turn it
into the answer its test demands. We count those tests and those that catch
the error. Only the [prediction study](../advice/PLAN.md) decides the result.
This comparison is descriptive. We do no significance test here.

## Before the first run

1. Draw six cases without replacement from the registered comparison using
   a published seed and the ordered case list. Before either study starts,
   fix the tasks, environments, settings and limits. For each case record
   the allowed inputs and examples of what counts in each direction.
   For mixed arrays, require a difference on an allowed input that can
   be reproduced without the out-of-range values. Otherwise report it apart.
2. Use the same two models. Each gets the plain request and the same request
   with the [complete instructions](../../docs/test-instructions.md) from the
   title, including all eight steps and both tool notes. Randomise the order
   within each pair. Three repeats give 72 runs.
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

- Count a run as green if it adds tests and all pass twice on the affected version.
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
  A change of API is insufficient. Then record whether the final message
  identifies the problem, even without a failing test. A traceback is insufficient.

Report tests and runs in each category per request, elapsed time and tokens.
One run can both catch an error and demand a wrong result. The latter alone
does not establish copying.

The [twelve rehearsal runs](README.md) followed the [earlier draft](https://github.com/vahiidl/green-but-wrong/blob/05ccc7c38946189554241babde0d3dfd8952c1ad/judging/run/PLAN.md).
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
