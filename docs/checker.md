# Repeat the cases, or check a rule of your own

You do not need this program to use the tests in `cases/`. It installs the
versions before and after each fix, tries many small inputs on both and writes
the [logs](../logs/). It can also check a rule you write for your own code.

**Status:** early. `scicheck check` supports Python and C++ on Linux x86-64. Fortran, R and Julia are replay only. It is written in [Blood](https://github.com/anomalyco/blood), which is itself pre-alpha, so use exactly version 0.0.23.

## First ten minutes

### 1. Build once

Use Linux x86-64 with [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23), Clang 16 or newer, bubblewrap at `/usr/bin/bwrap` with user namespaces enabled, and Python 3. Install git to record checkout details. C++ checks need a C++17 compiler. Replay of JUnit results needs `xmllint` from libxml2. The Blood test suite needs both tools and NumPy.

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

### 3. Break the rule

Replace the entire `result` line in `mean.case` with this line. Leave the reference unchanged.

    result: int(mean({x}))

Run it again.

    "$SCICHECK" check mean.case

Expect exit 1. Two of six inputs break the rule. The first is `[1, 2]`, with 1 instead of 1.5.

## Check the intended copy

Run `"$SCICHECK" --version` or `"$SCICHECK" -V` to see the checker version. Reports include the same information. The build command above records the Git revision in a clone. A source archive or a plain `blood build` gives `Git unknown`.

Run from the root of the project you want to test. Replace the setup and expressions with your calls. Add one `under test` key to identify the Python module or C++ header. For example, a rule using `setup: import mypackage.stats as stats` can include this line.

    under test: mypackage.stats

For C++, use the include path without quotes or brackets, for example `under test: myproject/variance.hpp`. The program reads Python's loaded module `__file__` in the same process, or the compiler's dependency file. It refuses an unloaded module, a missing or ambiguous header, and any resolved copy outside the current folder. Python packages in `site-packages` or `dist-packages` also require explicit permission even inside a project virtual environment. To deliberately test an installed release, add `--allow-installed`. The report labels the external copy. Omitting the key leaves the path unknown.

Python checks use `--python` first, then the active environment's `$VIRTUAL_ENV/bin/python`, then `python3`. The report says which one was selected. In a project with a `src/` layout, use an editable install in that environment or add `--import-dir src` to search that folder before the project root. Import errors list the interpreter and search paths. Use `--allow-installed` only when the installed copy is your intended target. C++ checks use `g++` by default. Pass compiler arguments one at a time.

Replace `variance.case` with your rule file. The first two examples use a Python rule and the last uses a C++ rule.

    "$SCICHECK" check variance.case --python .venv/bin/python
    "$SCICHECK" check variance.case --import-dir src
    "$SCICHECK" check variance.case --compiler /usr/bin/g++ --flag -O2 --flag -Iinclude

The report records the project directory, Git revision and working tree state before this run, tool version and exact command arguments. Untracked files count as changes. Put `.scicheck/` in your project's ignore file or use `--log-dir` outside the checkout. Without Git information, the revision and working tree state are unknown. Command arguments include temporary paths that expire at the end of the run.

## Read the numbers

The [rule reference](rules.md) lists every key and includes runnable Python and C++ examples.

The grid counts combinations before filters. Selected counts those that survive `distinct`. Ran counts returned pairs. Comparable counts pairs of finite numbers by default. Broken counts mismatches, including nonfinite disagreements. These counts can overlap. A partially comparable grid is labelled partial. If no pair is comparable and nothing broke, the check is incomplete, even if a separate worked example matches. An infinite or missing answer against a finite one is a broken rule.

Two NaNs or two infinities of the same sign match. The report counts them separately. If the rule justifies including either in the comparable total, document why in `scope` and specify `nonfinite pairs: nan`, `nonfinite pairs: infinity` or `nonfinite pairs: nan | infinity`. Every other nonfinite pairing breaks the rule. For finite values the allowed gap is `atol` plus `rtol` times the magnitude of the reference. Both default to zero. Explain a positive allowance in `tolerance reason`.

Each `example` has a label, an expression and an independently calculated finite number. Only the first and last vertical bars separate fields. Repeat the key for additional examples. State where the answer came from in `example source`. The tool checks the number but cannot verify that the source was independent. Missing facts appear as missing.

The grid is exhaustive up to 50,000 combinations before filtering, with list lengths up to 4,096. List sizes and choices from simplest to most complex. The first failure follows that order within each group. `one` selects a whole value, `each` fills a list, and `distinct` requires a minimum number of different elements. A missing `sizes` defaults to 1. Replay installation steps, probes and expected outcomes are ignored by `check`.

## Review and share evidence

Text is the default. Use `--format json` for a JSON object with `exit_status` and `findings`. Reports go to stdout. Each run also saves JSON or an error in a new directory under `.scicheck/runs`. Set `--log-dir DIR` to change the parent. Check these files for private project data and machine paths before sharing them.

| Exit | Meaning |
|---|---|
| 0 | No outstanding findings. A passing grid says nothing about untested inputs. |
| 1 | A rule broke. |
| 2 | The check was incomplete, used an unintended copy or could not run. Examples include malformed input, a crash or incomplete output. |

## Isolation and limits

**Checked code can read every file in the project, including secrets. This isolation does not protect against hostile code.** Choose a narrow project folder free of secrets. Treat rules, language files and compiler flags as executable code.

Python and C++ project checks use Linux bubblewrap by default with a cleared environment, no external network, a read-only project, system tools, a temporary home and a writable scratch directory. The selected virtual environment, uv interpreter directory and absolute `-I/path` include directories can be visible read-only. If bubblewrap cannot run, checks stop. Only use `--no-isolation` with trusted code. This exposes the host environment, writable files and network. Reports label this mode.

R and Julia replay checks use pinned Docker images with a local Unix socket on the host. Containers have no network, a read-only root and input mounts, no added privileges and a writable temporary filesystem. Replay installation steps run on the host and may download packages.

The local timeout is 30 seconds per command, adjustable with `--timeout SECONDS`. Rule files are limited to 64 KiB, individual expanded fields to 1 MiB, and the grid to 32 MiB of expressions and labels. Other local input files and captured streams are limited to 8 MiB each.

## Replay recorded cases

From the root of this repository, run one command at a time. A fresh replay
replaces the versions in `.replay/envs/`, even if another run is using them.
To replay the whole collection you also need git, uv, g++ with C++17,
gcc, gfortran, CMake, Make, curl, GNU tar, xz, ar and Docker.

    ./replay list                         # validate and count inputs without running projects
    ./replay xarray-weighted-mean         # install and replay one case
    ./replay again xarray-weighted-mean   # use the existing versions
    ./replay                              # install and check every case

Allow about 10 GB for `.replay/` (we measured 9.7 GiB with `du -sh .replay`), plus space for the uv cache, Python downloads
and Docker images.

`SCICHECK_JOBS=2` limits replay to two concurrent project commands. The default is 12. Replay stores separate runs in `.replay/runs/` and refreshes the corresponding files in `logs/`. The summary labels earlier results from cases outside a partial run. Worked examples provide evidence on broken versions and must match on fixed versions. Replay exit 0 means the recorded expectations matched.

In the [summary](../logs/summary.txt), **partial** means fewer pairs were
comparable than selected. For example, all 1,116 xarray inputs ran on the
repaired version. The 70 matching NaN pairs left 1,046 finite comparisons.
A nonfinite disagreement still breaks the rule.

## How it works

| Folder | Contents |
|---|---|
| `scicheck/` | The program, written in Blood |
| `cases/` | Two files per case: a test that runs alone, and a `.case` file with the rule, inputs, versions and expected outcome |
| `languages/` | One file per language: how to install, call and test a project |
| `envs/` | Pinned Python packages |
| `logs/` | Latest recorded output by case |
| `random/` | Random inputs that test where each rule holds |
| `reasons/` | Why the old tests did not notice |
| `judging/`, `bench/` | Our trials and the comparison with other tools |
| `docs/` | This page, the rule reference and notes on every candidate |

For each case the program lists every input in a small grid, in the order listed, and asks each version of the project for two numbers that should agree. "Smallest" means first in that order, not smallest of all possible inputs.

Each replay writes a short program in the project language to `logs/generated/`, and what it installed and compiled to `logs/setup/` and `logs/build-*`. Those three stay on your machine. The repository keeps the summary, the results of each rule and those of the old tests.
