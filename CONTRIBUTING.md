# Contributing

Read README.md, RESULT.md, one file in `cases/` and one in `languages/` first.

## Rules
- Write the checker in Blood. Keep cases and language settings in plain data files. The `replay` launcher uses shell. Setup and expressions run in the project's language. Keep AI agents' test files under `blind/` as evidence.
- **Claim only what a log shows.** Report failures and things that did not reproduce as plainly as successes.
- **Do not send findings to other projects in this project's name.** Read the rules of that project first, including its rules on AI-written reports. A person writes the report.
- **Small commits**, each with one purpose and passing checks. The message says what changed and why.
- Write short, plain sentences. No wrappers that do nothing, no comments that repeat the code, no tests that cannot fail.

## Checks
Run `blood check`, `blood lint` and `blood test` in `scicheck/`. Return to the repository root. Run `./replay CASE...` for the cases you touched or `./replay again CASE...` to reuse installed versions.

The Blood compiler keeps its cache outside the project. Set `BLOOD_CACHE_DIR` if you want it somewhere else.

## What makes a good case
- Look for a reported bug that **returned a wrong number without an error**. Link the report and the upstream fix.
- Pin the fix and its parent when practical. Otherwise prefer the nearest releases on either side. Identify any shared pins. For example, [BayesianRidge](cases/3-sklearn-bayesian-ridge.case) and [median error](cases/4-sklearn-median-error.case) share 1.7.2. The [1.7.0 release notes](https://scikit-learn.org/1.7/whats_new/v1.7.html) already list the BayesianRidge fix.
- State a rule a scientist would accept without knowing the bug. Explain the scope, units and tolerance. Give a worked answer independent of the library.
- Show the rule breaking before the fix and holding after it on the same inputs.
- When practical, run the project's own tests for that function on both versions. Save the command, output and exit code. Record skips and expected failures.
- Name the file `<project>-<topic>.case`. Record every candidate you tried, including those that did not reproduce, in `docs/candidates/<area>.md` with links.
