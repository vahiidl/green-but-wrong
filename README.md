# Green but Wrong

**A test suite can be green while the numbers are wrong.** This project collects real cases of that and has a small tool, `scicheck`, to look for it in your own project.

The mean of 300 ones is 1. With weights of one stored as 8-bit integers, xarray gave this until December 2026, while its own tests for that function passed:

| | Sum of the weights | Weighted mean |
|---|---:|---:|
| xarray before the fix | 44 | **6.82** |
| xarray after the fix | 300 | **1.0** |

You write one rule that must hold, such as "a count of 2 equals listing the value twice". `scicheck` tries small inputs, shows the first one that breaks the rule with both numbers, and writes a regression test you can keep. It also lists what a green test report hides: skipped tests, expected failures and tests that disappeared.

![Were the project's own tests green while the bug was there? One square per replayed bug. 21 green in the recorded replay, 14 green in a separate run by hand, 1 marked as expected failures, 3 not run.](docs/own-tests.svg)

[39 replayed bugs](RESULT.md) · [Write a rule](docs/rules.md) · [What this does not show](RESULT.md#not-safe-to-claim) · [Roadmap](ROADMAP.md)

**Status:** early. `scicheck check` supports Python and C++ on Linux x86-64. R and Julia are replay only. It is written in [Blood](https://github.com/anomalyco/blood), which is itself pre-alpha, so use exactly version 0.0.23. Nobody outside the project has used it yet.

## First ten minutes

### 1. Build once

Use Linux x86-64 with [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23), Clang 16 or newer, bubblewrap at `/usr/bin/bwrap` with user namespaces enabled, and Python 3. Install git to record checkout details. For the last step use an environment with [pytest](https://docs.pytest.org/en/stable/getting-started.html). C++ checks need a C++17 compiler. JUnit audits need `xmllint` from libxml2. The Blood test suite needs both of those tools.

Run these commands from the repository root in one terminal. Keep the same terminal for the rest of the walkthrough.

    blood --version
    cd scicheck
    blood run scicheck.builder.main -- ../scicheck-bin
    cd ..
    export SCICHECK="$PWD/scicheck-bin"
    "$SCICHECK" --help

To run the tool's own tests, use `blood check`, `blood lint` and `blood test` inside `scicheck/`.

### 2. Check one rule

Change to a small project folder of your choice. Save these lines in `mean.case` there. This rule uses only the Python standard library. The check runs offline.

    name: mean-order
    language: python
    rule: reversing observations preserves their mean
    scope: finite integer observations from 1 to 2
    units: metres
    rtol: 0
    tolerance reason: these means are exact halves, so no relative allowance is needed
    setup: from statistics import mean
    sizes: 1 2
    each x: 1 | 2
    result: mean({x})
    reference: mean({x}[::-1])
    example: two observations | mean([1, 2]) | 1.5
    example source: by hand, (1 + 2) / 2 = 1.5

Run the check.

    "$SCICHECK" check mean.case

Expect 6 comparable inputs, 0 broken, a worked answer of 1.5 and exit 0. The path under test is unknown because the rule names no project module.

### 3. Break the rule and keep a test

Replace the entire `result` line in `mean.case` with this line. Leave the reference unchanged.

    result: int(mean({x}))

Run it again.

    "$SCICHECK" check mean.case --write-tests tests

Expect exit 1. Two of six inputs break the rule. The first is `[1, 2]`, with 1 instead of 1.5. The tool writes `tests/test_mean_order.py` and refuses to overwrite an existing file. Read the file, then run it in a Python environment with pytest installed.

    python3 -m pytest -q tests/test_mean_order.py

Expect one failure. In this example the truncation is in the rule itself. Remove the `int(...)` around the calculation in the generated test and run pytest again. Expect one pass. For a bug inside your project, leave the test unchanged and fix the project code instead.

The generated test contains the setup, expressions, rule, input and tolerance. It runs without scicheck. For `language: cplusplus`, the test is a C++17 program that exits 1 on a mismatch. Review any generated test before running it outside isolation.

## Check the intended copy

Run `"$SCICHECK" --version` or `"$SCICHECK" -V` to see the checker version. Reports include the same information. The build command above records the Git revision. A plain `blood build` also works, but then reports the revision as unknown.

Run from the root of the project you want to test. Replace the setup and expressions with your calls. Add one `under test` key to identify the Python module or C++ header. For example, a rule using `setup: import mypackage.stats as stats` can include this line.

    under test: mypackage.stats

For C++, use the include path without quotes or brackets, for example `under test: myproject/variance.hpp`. The program reads Python's loaded module `__file__` in the same process, or the compiler's dependency file. It refuses an unloaded module, a missing or ambiguous header, and any resolved copy outside the current folder. Python packages in `site-packages` or `dist-packages` also require explicit permission even inside a project virtual environment. To deliberately test an installed release, add `--allow-installed`. The report labels the external copy. Omitting the key leaves the path unknown.

Python checks use `--python` first, then the active environment's `$VIRTUAL_ENV/bin/python`, then `python3`. The report says which one was selected. In a project with a `src/` layout, use an editable install in that environment or add `--import-dir src` to search that folder before the project root. Import errors list the interpreter and search paths. Use `--allow-installed` only when the installed copy is your intended target. C++ checks use `g++` by default. Pass compiler arguments one at a time.

    "$SCICHECK" check variance.case --python .venv/bin/python
    "$SCICHECK" check variance.case --import-dir src
    "$SCICHECK" check variance.case --compiler /usr/bin/g++ --flag -O2 --flag -Iinclude

The report records the project directory, Git revision and working tree state before this run, tool version and exact command arguments. Untracked files count as changes. Put `.scicheck/` in your project's ignore file or use `--log-dir` outside the checkout. Without Git information, the revision and working tree state are unknown. Command arguments include temporary paths that expire at the end of the run.

## Read the numbers

The [rule reference](docs/rules.md) lists every key and includes runnable Python and C++ examples.

The grid counts combinations before filters. Selected counts those that survive `distinct`. Ran counts returned pairs. Comparable counts pairs of finite numbers by default. Broken counts mismatches, including nonfinite disagreements. These counts can overlap. A partially comparable grid is labelled partial. If no pair is comparable and nothing broke, the check is incomplete, even if a separate worked example matches. An infinite or missing answer against a finite one is a broken rule.

Two NaNs or two infinities of the same sign match. The report counts them separately. If the rule justifies including either in the comparable total, document why in `scope` and specify `nonfinite pairs: nan`, `nonfinite pairs: infinity` or `nonfinite pairs: nan | infinity`. Every other nonfinite pairing breaks the rule. For finite values the allowed gap is 1e-12 plus `rtol` times the magnitude of the reference. The default `rtol` is zero.

Each `example` has a label, an expression and an independently calculated finite number. Only the first and last vertical bars separate fields. Repeat the key for additional examples. State where the answer came from in `example source`. The tool checks the number but cannot verify that the source was independent. Missing facts appear as missing.

The grid is exhaustive up to 50,000 combinations before filtering, with list lengths up to 4,096. List sizes and choices from simplest to most complex. The first failure follows that order within each group. `one` selects a whole value, `each` fills a list, and `distinct` requires a minimum number of different elements. A missing `sizes` defaults to 1. Replay installation steps, probes and expected outcomes are ignored by `check`.

## Read a test report

Pass one JUnit XML file to list skips, expected failures, unexpected passes and failures with the reasons the runner supplied. Pass two in chronological order to see persistent failures first, then new failures, missing tests, marked tests and finally the count of tests now passing. JSON and HTML also list those newly passing tests. Supply the actual test runner exit codes when known. Omitted codes appear as unknown.

    "$SCICHECK" audit after.xml
    "$SCICHECK" audit before.xml after.xml --before-exit 0 --runner-exit 1 --format html > review.html

A testcase without a result marker passed. A non-strict unexpected pass looks the same in JUnit XML, so both count as plain passes. If a previously failing, skipped or expected-failure test now passes, it no longer sets exit 1. For a previous expected failure, the XML cannot tell whether the mark remains. A skip without a reason or a test missing from the second report stays unknown and outstanding. Missing information never establishes a repair.

The reader matches classname and test name, using the suite path when classname is absent. Duplicate identities stop the comparison. A report with zero testcases is incomplete and sets exit 2, even if the other report contains tests. Use UTF-8 JUnit with a testsuite or testsuites root and no DTD. The reader recognizes pytest's `pytest.xfail` and `[XPASS(strict)]` markers.

## Review and share evidence

Text is the default. Use `--format json` for a JSON object with `exit_status`, `findings` and audit metadata, or `--format html` for a single offline page. Reports go to stdout. Each run also saves JSON or an error in a new directory under `.scicheck/runs`. Set `--log-dir DIR` to change the parent. Check these files for private project data and machine paths before sharing them.

Keep decisions in a plain file and pass it with `--decisions decisions.txt`. Use the rule name or the test ID from the report. Status can be accepted, rejected or undecided.

    mean-order: rejected | Iris | this instrument reports whole metres
    module::test_sum: accepted | Lee | investigate overflow before release

| Exit | Meaning |
|---|---|
| 0 | No outstanding finding requires action under the recorded decisions. A passing grid says nothing about untested inputs. |
| 1 | A rule broke, an audit found a failure, skip, marked test or unresolved change, or the supplied final runner status was nonzero. Rejected findings stay visible and do not set exit 1. |
| 2 | The check was incomplete, used an unintended copy or could not run. Examples include malformed input, a crash or incomplete output. |

## Isolation and limits

**Checked code can read every file in the project, including secrets. This isolation does not protect against hostile code.** Choose a narrow project folder free of secrets. Treat rules, language files, compiler flags and generated tests as executable code.

Python and C++ project checks use Linux bubblewrap by default with a cleared environment, no external network, a read-only project, system tools, a temporary home and a writable scratch directory. The selected virtual environment, uv interpreter directory and absolute `-I/path` include directories can be visible read-only. If bubblewrap cannot run, checks stop. Only use `--no-isolation` with trusted code. This exposes the host environment, writable files and network. Reports label this mode.

R and Julia replay checks use pinned Docker images with a local Unix socket on the host. Containers have no network, a read-only root and input mounts, no added privileges and a writable temporary filesystem. Replay installation steps run on the host and may download packages.

The local timeout is 30 seconds per command, adjustable with `--timeout SECONDS`. Rule files are limited to 64 KiB, individual expanded fields to 1 MiB, and the grid to 32 MiB of expressions and labels. Other local input files and captured streams are limited to 8 MiB each.

## Replay recorded cases

[RESULT.md](RESULT.md) describes the 39 cases and the limits of that evidence. From this repository, use the following commands. Fresh installs also need git, uv for Python, g++ for C++, and Docker for R and Julia.

    ./replay list                         # validate and count inputs without running projects
    ./replay xarray-weighted-mean         # install and replay one case
    ./replay again xarray-weighted-mean   # use the existing versions
    ./replay                              # install and check every case

The full replay took ten minutes from nothing on a busy 14-core machine. It needs about 8 GB of disk space plus the Docker images.

`SCICHECK_JOBS=2` limits replay to two concurrent project commands. The default is 12. Replay stores separate runs in `.replay/runs/` and refreshes the corresponding files in `logs/`. The summary labels earlier results from cases outside a partial run. Worked examples provide evidence on broken versions and must match on fixed versions. Replay exit 0 means the recorded expectations matched. It can include agent test failures. Inspect the before and after statuses.

## How it works

| Folder | Contents |
|---|---|
| `scicheck/` | The program, written in Blood |
| `cases/` | One file per bug: the rule, the inputs to try, the versions, the expected outcome |
| `languages/` | One file per language: how to install, call and test a project |
| `envs/` | Pinned Python packages |
| `blind/` | Prompts, sandbox and records of AI agent runs |
| `logs/` | Latest recorded output by case |
| `docs/` | Rule reference, notes on every candidate, comparison with existing tools |

For each case the program lists every input in a small grid, in the order listed, and asks each version of the project for two numbers that should agree. "Smallest" means first in that order, not smallest of all possible inputs.

Each replay generates a short program in the project language under `logs/generated/`. The agent tests under `blind/` are recorded evidence.


## When to use something else

None of the ideas here are new, and good tools exist:

- Comparing two runs that should agree is metamorphic testing. [GeMTest](https://github.com/tum-i4/gemtest) offers it for Python with pytest.
- Use [Hypothesis](https://github.com/HypothesisWorks/hypothesis) in Python if you want many varied inputs. It generates and shrinks them far better than our fixed grid. Trying all small inputs first is the idea behind SmallCheck.
- [fest](https://github.com/sakost/fest), [mutmut](https://github.com/boxed/mutmut) and [cosmic-ray](https://github.com/sixty-north/cosmic-ray) measure a test suite by making small changes to the code. We do not do that. Use them to judge a test suite as a whole. We only check rules someone wrote down.

What you get here:

- Rules are data files with a plain-language statement, separate from any programming language.
- Each replay case is tied to a real bug and shown to break before the fix and hold after it.
- The same program checks projects in Python and C++, names the copy it tested, and leaves a test that works without it.

Commercial products go further in their own area: [Simulink Test](https://www.mathworks.com/products/simulink-test.html) for models, [Polyspace](https://www.mathworks.com/products/polyspace-code-prover.html) for proofs about C and C++, the [NAG compiler](https://nag.com/fortran-compiler/) for Fortran. We read their documentation and did not try them.

We have not compared our results with any of these tools, and we do not claim to find more bugs or run faster.

## Add a case

Copy a file in `cases/`. `each` fills a list with every combination of the choices, `one` uses one choice as it is, and `distinct` skips lists with too few different values. Unknown keys are refused.

## Credits

The bugs were found and fixed by the projects' own contributors. Every file in `cases/` links to the report and the fix. The first five were [xarray 11867](https://github.com/pydata/xarray/issues/11867) and its [fix](https://github.com/pydata/xarray/pull/11868) (Pranav Somalraju), [pandas 52407](https://github.com/pandas-dev/pandas/issues/52407) and its [fix](https://github.com/pandas-dev/pandas/pull/63048), scikit-learn fixes [30644](https://github.com/scikit-learn/scikit-learn/pull/30644) (Antoine Baker) and [30787](https://github.com/scikit-learn/scikit-learn/pull/30787) (Lucy Liu), and [Boost.Histogram 310](https://github.com/boostorg/histogram/issues/310) (reported by henryiii) with its [fix](https://github.com/boostorg/histogram/pull/311). The probes in the xarray and Boost cases are taken from those issues.

Code is under the [MIT licence](LICENSE). Documents (`*.md`) are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tested projects keep their own licences and are downloaded, not included.
