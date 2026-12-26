# Contributing

Read README.md, RESULT.md, one file in `cases/` and one in `languages/` first.

## Rules
- **Everything we write is Blood** or a plain data file. Projects under test keep their own language, and the program may generate a minimal call into them. Test files written by AI agents are evidence. They are kept under `blind/`.
- **Claim only what a log shows.** Report failures and things that did not reproduce as plainly as successes.
- **Do not send findings to other projects in this project's name.** Read the rules of that project first, including its rules on AI-written reports. A person writes the report.
- **Small commits**, each with one purpose and passing checks. The message says what changed and why.
- Write short, plain sentences. No wrappers that do nothing, no comments that repeat the code, no tests that cannot fail.

## Checks
In `scicheck/`: `blood check`, `blood lint`, `blood test`. Then replay the cases you touched with `./replay CASE...`, or `./replay again CASE...` without installing again.

The Blood compiler keeps its cache outside the project. Set `BLOOD_CACHE_DIR` if you want it somewhere else.

## What makes a good case
- A real bug in a widely used project, fixed by its maintainers, that **returned a wrong number without an error**.
- The version just before the fix and the one just after, pinned. Prefer the fix's parent commit where building is practical, otherwise the two nearest releases.
- One rule a scientist would accept without knowing the bug, not one written around it.
- The rule breaks before and holds after, on the same inputs. The tolerance has a reason.
- Scope, units and a worked example whose answer does not come from the library under test.
- The project's own tests for that function are run on both versions when practical. Record the result either way.
- Name the file `<project>-<topic>.case`. Record every candidate you tried, including those that did not reproduce, in `docs/candidates/<area>.md` with links.
