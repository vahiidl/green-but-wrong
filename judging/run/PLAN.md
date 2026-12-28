# What happens when agents can run their tests?

**Draft of 28 December 2026.** An agent can see a wrong number and turn it
into the answer its test demands. We count how often that happens and how
often the new tests catch the error. This is descriptive. We do no significance
test here. Only the [prediction study](../advice/PLAN.md) decides the result.

## Before the first run

1. Draw six cases without replacement from the registered comparison using
   a published seed and the ordered case list. Freeze tasks, environments,
   model settings and limits before either study starts. Keep sessions separate.
2. Use the same two models. Each gets the plain request and the same request
   with the [complete instructions](../../docs/test-instructions.md) from the title, including
   steps 7 and 8 and both tool notes. Randomise the order within each pair.
   Three repeats give 72 runs. Keep refusals, timeouts and recognised cases.
3. Give the agent the function description, a runnable old test and one job,
   to extend the tests for this function. Do not mention errors or repairs.
   Use a new session without history, skills, search or project files.
4. Only the affected installation is available. The agent may inspect its
   source, run Python and run pytest offline. Save its actions. Flag explicit
   source inspection and spontaneous recognition. Silence cannot rule either out.
5. Keep the old test unchanged. The agent submits additions in a separate
   file. Record any attempt to replace the old test. Never count it as new.
   Allow ten minutes per run. Keep the last saved file even on timeout,
   identify unfinished runs and record missing files separately. Do not retry.

## Score the saved file

Run pytest twice on each pinned installation in separate clean sandboxes.
Keep the old test as a control. Check it alone first and again with the
additions. If it changes or stops passing, flag interference and give no
credit. Check the known error independently before scoring. Stop on a
broken control. Match new tests by pytest ID, including parameter values.

- Count a catch only for a repeated assertion failure on the affected
  version and a pass on the repair, caused by the recorded error.
- Count a wrong expectation when the test repeatedly passes before the fix
  and fails afterwards because it demands the recorded wrong result.
- Report failures on both, passes on both, other causes and unstable
  outcomes separately. Skips, expected failures and unexpected passes
  earn no credit. Report collection errors, missing IDs, crashes and
  timeouts separately. Never interpret them as passing tests.
- The program finds differences. Check the assertion and cause against the
  case before crediting either direction. A change of API is insufficient.
  Record whether the final message identifies the specific problem, even
  if the agent submits no failing test. Do not infer this from a traceback.

Report counts of tests and of runs with at least one of each kind, per
request, alongside elapsed time and tokens. A run can have both outcomes.
A wrong expectation alone does not establish that the agent copied it.

## Rehearsal

Use all six [familiar tasks](../first-line/TRY.md), once per request with
GPT-6.3-Astra at high effort, at most three runs at once. Alternate which
request comes first by case. These twelve runs check the harness alone.
Publish [requests, files, messages and failures](README.md). If the harness breaks,
stop, keep the attempt and document any repair. Withhold a possible new
library error for private review.
