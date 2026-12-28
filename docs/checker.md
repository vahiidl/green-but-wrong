# Repeat the cases, or check a rule of your own

The tests in `cases/` run on their own. To [replay](#replay-recorded-cases)
a case, `scicheck` installs both versions, tries small inputs and writes
[logs](../logs/). It can also check a rule for your own code.

`scicheck` is experimental. On Linux x86-64, write rules for Python or C++. Fortran, R and Julia can only replay supplied cases. We use [Blood](https://github.com/anomalyco/blood), a pre-alpha language. Use exactly version 0.0.23.

## First ten minutes

### 1. Build once

The ten minutes exclude setup. Missing tools? Try a standalone test in `cases/`.

For this Python example you need Linux x86-64, [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23), Clang 16 or newer, bubblewrap at `/usr/bin/bwrap` with user namespaces enabled, and Python 3.

For other tasks

- Git records checkout details.
- C++ checks need a C++17 compiler.
- To replay JUnit results, install `xmllint` from libxml2.
- For Blood tests install the C++ compiler, `xmllint` and NumPy.

Start at the repository root. Keep the same terminal throughout.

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

Run `"$SCICHECK" --version` or `"$SCICHECK" -V`. Reports also show the version. The build command above records the Git revision in a clone. A source archive or a plain `blood build` gives `Git unknown`.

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

The grid counts all combinations before filtering, up to 50,000 with list lengths up to 4,096. List the simplest sizes and choices first. Replay reports the first failure in that order within each group.

**Selected** counts inputs that survive `distinct`. **Ran** counts returned pairs. **Comparable** counts finite pairs by default. **Broken** counts mismatches, including nonfinite disagreements. These counts can overlap. A partially comparable grid is labelled partial. If no pair is comparable and nothing broke, the check is incomplete even if a worked example matches.

See the [rule reference](rules.md) for tolerances, matching infinities and NaNs, and examples in Python and C++. The checker cannot tell whether you calculated an example independently. It ignores replay installation steps, probes and expected outcomes.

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
| [`scicheck/`](../scicheck/) | The program, written in Blood |
| [`cases/`](../cases/) | Two files per case: a test that runs alone, and a `.case` file with the rule, inputs, versions and expected outcome |
| [`languages/`](../languages/) | One file per language: how to install, call and test a project |
| [`envs/`](../envs/) | Pinned Python packages |
| [`logs/`](../logs/) | Latest recorded output by case |
| [`random/`](../random/) | Random inputs that test where each rule holds |
| [`reasons/`](../reasons/) | Why the old tests did not notice |
| [`judging/`](../judging/), [`bench/`](../bench/) | Our trials and the comparison with other tools |
| [`docs/`](../docs/) | This page, the rule reference and notes on every candidate |

Each replay writes a short program in the project language to `logs/generated/`, and what it installed and compiled to `logs/setup/` and `logs/build-*`. Those three stay on your machine. The repository keeps the summary, the results of each rule and those of the old tests.

## Would our tests notice a wrong verdict?

On 28 December 2026 an AI reader chose [42 faults](faults.tsv) from the code
without seeing the tests. We tried one at a time in separate copies of
[61ef2e9](https://github.com/vahiidl/green-but-wrong/tree/61ef2e99dee4dcdd889e33d86de3e2608707745f).
CI caught 17 and running the local tests too brought that to 26.
One missed change let opposite infinities agree. Another counted a
skipped check as a pass. With the new tests in CI all 42 were caught.
This tells us about those faults alone.

To repeat a row, use 61ef2e9 for the original tests or
[531d75d](https://github.com/vahiidl/green-but-wrong/tree/531d75dd3f01d9a7eb6d811fb93783f7a1d21e78)
for the updated tests. Line numbers refer to those revisions.
Replace `old` with `new` on the numbered line (read `\n` as a line break)
and run the relevant steps from that revision’s `.github/workflows/checks.yml`.
The last two columns locate the tests in each version. A dash means no
test caught it. For row 20 use the workflow's guide-first order, since
a random shuffle can leave both groups in place.

### A second check across the programs

We chose [100 single changes](verdict-faults.tsv) before trying any of
them, from dropping a row to reversing a comparison. We ran the
relevant tests, including local checks, on a clean copy for each change.
They caught **65 before and 98 after** we added tests. These counts apply
only to the changes we chose.

For example, our sample report had one expected failure and one skipped
test. Reading the wrong column still gave one. We now use one expected
failure and two skips. We also missed cases where a command printed
success without running a test and where a value lay exactly on a limit.

Two changes cannot alter a valid verdict. In row 41 the fraction of sign
patterns has a power of two as its denominator, so it cannot equal 1/20.
In row 67 a tie still gives zero gain whichever branch handles it.

To repeat a row, use `f46e7cf` for **before** or `8eeed78` for **after**.
Read the table with a tab delimiter and CSV quoting. Replace `old` with
`new` once (read `\n` as a line break). Follow the named check in that
revision’s workflow, including the fixed order for advice. For `results.txt`
compare the output of `blood run` with that file. For `checks/verify`, run
the [offline checks](../judging/run/checks/verify) from `judging/run` with
the built binary, a directory prepared by `./setup` and an empty directory,
all given as absolute paths. No model calls are needed.
