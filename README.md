# science-test-review

`scicheck` compares two calculations that should agree. It shows the inputs and both numbers when they differ. It can also read a green test report and show which tests were skipped or marked as expected failures.

## Try a rule in your project

On Linux x86-64, install [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23), Clang 16 or newer and bubblewrap. Build once from this repository. The test suite also needs Python 3, g++ and xmllint from libxml2.

    cd scicheck
    blood check
    blood lint
    blood test
    blood build -o ../scicheck-bin

Use the absolute path to `scicheck-bin` from your own project directory. Make a file called `mean.case` there. This first check only needs Python 3 and its standard library.

    name: mean-order
    language: python
    rule: reversing observations preserves their mean
    setup: from statistics import mean
    sizes: 1 2
    each x: 1 | 2
    result: mean({x})
    reference: mean({x}[::-1])

Run it from the folder where you normally import your project.

    /path/to/scicheck-bin check mean.case

Expect 0 of 6 grid inputs to break the rule and exit status 0. Missing facts appear in the report. Try replacing `mean({x})` on the result line with `int(mean({x}))`. Two inputs now differ. The first is `[1, 2]`, with 1 instead of 1.5. To keep the example, use the following command.

    /path/to/scicheck-bin check mean.case --write-tests tests

This creates `tests/test_mean_order.py` for pytest. Existing files are never overwritten. For `language: cplusplus`, the generated file is a C++17 program that exits 1 on a mismatch. Review generated tests before running them. They include the rule's setup and expressions.

For your own project, replace the setup and expressions with your calls. No package installation, pinned environment or second version is needed. The default commands are `python3` and `g++`. Use a project virtual environment or pass flags one argument at a time.

    /path/to/scicheck-bin check mean.case --python .venv/bin/python
    /path/to/scicheck-bin check variance.case --compiler /usr/bin/g++ --flag -O2 --flag -Iinclude

### Explain the comparison

Add these lines to the original mean rule. The expected number must be a finite numeric literal. Use an independent calculation and state its source. Repeat `example` for additional checks. Only the first and last vertical bars separate the fields.

    scope: finite integer observations from 1 to 2
    units: metres
    rtol: 0
    tolerance reason: these means are exact halves, so no relative allowance is needed
    example: two observations | mean([1, 2]) | 1.5
    example source: by hand, (1 + 2) / 2 = 1.5

The tool checks these examples independently of the grid. It cannot verify the independence of the source. It reports absent facts as missing. The comparison allows an absolute gap of 1e-12 plus `rtol` times the magnitude of the reference. The default `rtol` is zero. Two NaNs match, as do infinities with the same sign.

The grid is exhaustive up to 50,000 combinations before filtering, with list lengths up to 4,096. Use small grids. The six inputs above cover both orders that expose truncation. Random draws could repeat the same order. The tool does not sample or shrink inputs. List sizes and choices from simplest to most complex. The first failure follows that order within each group. `one` selects a whole value, `each` fills a list, and `distinct` requires a minimum number of different elements. A missing `sizes` defaults to 1. Replay-only setup steps, probes and expected outcomes are ignored by `check`.

## Read a test report

Install `xmllint` from libxml2. Pass one JUnit XML file to list skips, expected failures, unexpected passes and failures with the reasons the runner supplied. Pass two in chronological order to see changes, additions, disappearances and unresolved outcomes.

    /path/to/scicheck-bin audit after.xml
    /path/to/scicheck-bin audit before.xml after.xml --format html > review.html

The reader matches classname and test name, using the suite path when classname is absent. Duplicate identities are ambiguous and stop the comparison. Use UTF-8 JUnit with a testsuite or testsuites root and no DTD. The reader recognizes pytest's `pytest.xfail` and `[XPASS(strict)]` markers. Pytest can record a non-strict unexpected pass as an ordinary pass. XML alone cannot recover that distinction or the test runner's process exit code. Replay records the process statuses separately.

## Review and share evidence

Both commands accept multiple output formats. Text is the default. Use `--format json` for a JSON object with `exit_status` and `findings`, or `--format html` for a single offline page. Reports go to stdout. Each invocation also saves JSON or an error in a new directory under `.scicheck/runs`. Set `--log-dir DIR` to change the parent. Check these files for private project data before sharing them.

Keep decisions in a plain file and pass it with `--decisions decisions.txt`. Use the rule name or the test ID from the report. The three fields are status, reviewer and reason. Status can be accepted, rejected or undecided.

    mean-order: rejected | Iris | this instrument reports whole metres
    module::test_sum: accepted | Lee | investigate overflow before release

Exit 0 means no outstanding finding requires action under the recorded decisions. Exit 1 means a rule broke or an audit found a failure, skip, expected failure, unexpected pass or disappearance. Rejected findings stay visible and do not set exit 1. Exit 2 means the check could not run, for example because input was malformed, a command crashed or output was incomplete. A passing grid says nothing about untested inputs.

## Isolation and limits

Treat rules, language files, compiler flags and generated tests as executable code. By default project checks use Linux bubblewrap with a cleared environment, no external network, a read-only project, system tools, a temporary home and a writable scratch directory. The selected virtual environment, uv interpreter directory and absolute `-I/path` include directories can be visible read-only. Files inside mounted folders, including project secrets, remain readable. Choose a narrow project directory free of secrets. This reduces accidental exposure. It is not a security boundary against hostile code. The local timeout is 30 seconds per command, adjustable with `--timeout SECONDS`. Rule files are limited to 64 KiB, individual expanded fields to 1 MiB, and the grid to 32 MiB of expressions and labels. Other local input files and captured streams are limited to 8 MiB each.

If bubblewrap cannot run, project checks stop. Only use `--no-isolation` with trusted code. This exposes the host environment, writable files and network. Reports label this mode. Replay installation runs on the host and may download packages. The subsequent checks use isolation by default.

## Replay recorded cases

[RESULT.md](RESULT.md) describes the initial five bugs and the limits of that evidence. From this repository, use the following commands. Fresh installs also need git, [uv](https://docs.astral.sh/uv/) and the relevant compiler.

    ./replay list                         # validate and count inputs without running projects
    ./replay xarray-weighted-mean         # install and replay one case
    ./replay again xarray-weighted-mean   # use the existing versions
    ./replay                              # install and check every case

`SCICHECK_JOBS=2` limits replay to two concurrent project commands. The default is 12. Replay stores separate runs in `.replay/runs/` and refreshes the corresponding files in `logs/`. The summary labels earlier results from cases outside a partial run. Replay exit 0 means the recorded expectations matched. It can include agent test failures. Inspect the before and after statuses.

## How it works

| Folder | Contents |
|---|---|
| `scicheck/` | The program, written in Blood |
| `cases/` | One file per bug: the rule, the inputs to try, the versions, the expected outcome |
| `languages/` | One file per language: how to install, call and test a project |
| `envs/` | Pinned Python packages |
| `blind/` | Prompts, sandbox and full record of 20 AI agent runs |
| `logs/` | Latest recorded output by case |

For each case the program lists every input in a small grid, in the order listed, and asks each version of the project for two numbers that should agree. "Smallest" means first in that order, not smallest of all possible inputs.

**Generated code.** We write everything in Blood, but a Python or C++ library can only be called from its own language. The program therefore writes a short Python or C++ file per case: the setup lines from the case file, then one print line per input. They are in `logs/generated/`. The tests in `blind/` are Python written by AI agents; they are evidence, not part of the tool.

**Languages with a recorded working run:** Python and C++. R, Julia and Fortran are planned.

## What is new, and what is not

Not new:

- Comparing two runs that should agree is metamorphic testing. [GeMTest](https://github.com/tum-i4/gemtest) offers it for Python with pytest.
- Searching for inputs and reporting the simplest failure is what [Hypothesis](https://github.com/HypothesisWorks/hypothesis) does, with far better generation and shrinking than our fixed grid. Trying all small inputs first is the idea behind SmallCheck.
- [fest](https://github.com/sakost/fest), [mutmut](https://github.com/boxed/mutmut) and [cosmic-ray](https://github.com/sixty-north/cosmic-ray) measure a test suite by making small changes to the code. We do not do that. They can judge any Python code; we only check rules someone wrote down.

Different here, as a combination:

- Rules are data files with a plain-language statement, separate from any programming language.
- Each replay case is tied to a real bug and shown to break before the fix and hold after it.
- The same program checks projects in Python and C++.

We have not compared our results with any of these tools, and we do not claim to find more bugs or run faster.

## Add a case

Copy a file in `cases/`. `each` fills a list with every combination of the choices, `one` uses one choice as it is, and `distinct` skips lists with too few different values. Unknown keys are refused.

## Credits

The bugs were found and fixed by the projects' own contributors: [xarray 11867](https://github.com/pydata/xarray/issues/11867) and its [fix](https://github.com/pydata/xarray/pull/11868) (Pranav Somalraju), [pandas 52407](https://github.com/pandas-dev/pandas/issues/52407) and its [fix](https://github.com/pandas-dev/pandas/pull/63048), scikit-learn fixes [30644](https://github.com/scikit-learn/scikit-learn/pull/30644) (Antoine Baker) and [30787](https://github.com/scikit-learn/scikit-learn/pull/30787) (Lucy Liu), and [Boost.Histogram 310](https://github.com/boostorg/histogram/issues/310) (reported by henryiii) with its [fix](https://github.com/boostorg/histogram/pull/311). The probes in the xarray and Boost cases are taken from those issues.

Code is under the [MIT licence](LICENSE). Documents (`*.md`) are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tested projects keep their own licences and are downloaded, not included.
