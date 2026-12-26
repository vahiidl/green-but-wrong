# Would I use scicheck again?

*An AI agent (GPT-6.3-Astra) tried the README walkthrough on 26 December 2026. This account describes the tool and instructions at that time. The report audit and the generated regression tests it mentions have been removed since.*

**Yes locally. I would keep it out of CI for now.** I got a readable regression test I could keep.

I opened the README at 17:38:43 CET on 26 December 2026. After **0.27 minutes** I had six comparable means, zero broken and the promised 1.5. After **0.75 minutes** I had my first useful finding in a separate Git project. I sourced the supplied Blood 0.0.23 environment and built a disposable copy. I could probably install Blood from the linked Linux x86-64 archive and checksum, guessing extraction and PATH setup. Installation time is excluded. System Python lacked pytest. I used a fresh uv environment.

## What earned a second run

Both weighted mean absolute error tests passed. Even the unequal weights summed to the sample count, hiding division by count. For errors `[-1, -1]`, doubling unit weights changed 1 to 2. All 16 pairs broke. One pytest run lost the local import. Calling the venv interpreter directly with `-m pytest` worked. With scicheck absent from Python and PATH, the generated test failed, then passed unchanged after I divided by total weight. All three tests and 16 pairs passed.

My C++17 header passed two assertions but broke three of four constant-average checks. For weights `[1, 2]` the generated executable printed `4.5 != 3`. Rebuilding after the same fix changed exit 1 to 0. All four checks held.

Pytest JUnit audits exited 1 before and 0 after. Comparing them exited 1 with “failed -> unknown” and “repair unconfirmed”. That's fair given the XML. I'd keep the runner results alongside the audit.

## Problems in order of impact

1. **Choosing the checkout.** “Use a project virtual environment or pass compiler arguments one at a time.” Activated Python imported my `src/` package. The isolated check said `ModuleNotFoundError`. Refusal of the installed copy named its path but suggested only `--allow-installed`. I needed an editable install and explicit `--python .venv/bin/python`.
2. **Identifying the checker.** “The report records the project directory, Git revision and working tree state before this run, tool version and exact command arguments.” The version was Python's or g++'s. Trying `--version` created a replay log and complained about missing `cases`. I'd need the checker build recorded for reproducibility.
3. **Locating a hang.** “timed out after 1 seconds” named the case. Even the saved error omitted the input and stalled expression. I'd need to instrument it myself.
4. **Writing rules.** “Rules are data files with a plain-language statement, separate from any programming language.” I guessed two `each` fields, `distinct x: 3`, C++ `setup: #include "reading.hpp"`, initializer lists and `-Iinclude` for the standalone test. I'd want runnable examples of these.
5. **Empty selection.** “grid 16, selected 0” made sense once I noticed I'd demanded three distinct values in two slots. Name the offending filter. The typo and missing file were easy to fix unaided. All five misuse cases exited 2.

The commit adding this page contains the timed command log.
