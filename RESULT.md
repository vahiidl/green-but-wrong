# Results, 26 December 2026

**Green tests can hide wrong numbers.** We replayed 39 numerical bugs that maintainers had already found and fixed. The replay runs the project's own tests for 21 of them, and those tests passed while the bug was there.

## Replayed bugs

39 cases from 37 separate fixes in 12 projects: 23 in Python, 8 in C++, 4 in Julia and 4 in R. Each case is one rule, for example "a count of 2 equals listing the value twice". Every rule broke before the fix and held after it, on the same inputs. A worked example with an answer from outside the library failed before each fix and matched after it. The full replay ended with 0 differences from the case files. All numbers are in [logs/summary.txt](logs/summary.txt).

![Were the project's own tests green while the bug was there? 21 green in the recorded replay, 14 green in a separate run by hand, 1 marked as expected failures, 3 not run.](docs/own-tests.svg)

| Project | Cases | Own tests in the replay |
|---|---:|---|
| Astropy | 4 | 4 |
| Boost.Histogram | 3 | 3 |
| Boost.Math | 5 | 0, run separately ([notes](docs/candidates/cpp.md)) |
| Dask | 2 | 0, run separately ([notes](docs/candidates/python-b.md)) |
| Julia Statistics.jl | 4 | 4 |
| matrixStats (R) | 4 | 4 |
| NumPy | 2 | 2 |
| pandas | 4 | 0, three run separately ([notes](docs/candidates/python-b.md)) |
| scikit-learn | 4 | 0, two run separately ([notes](docs/candidates/python-b.md)) |
| SciPy | 4 | 3 |
| statsmodels | 2 | 0, run separately ([notes](docs/candidates/python-b.md)) |
| xarray | 1 | 1 |

Examples with ordinary inputs:

| Function | Wrong | Right | Why the tests stayed green |
|---|---|---|---|
| statsmodels, are two proportions equivalent | p = 0.0005 | p = 0.5 | The test used the one special case where both answers agree |
| pandas, rolling standard error of −1 and 0 | 0.707 | 0.5 | The test expected the wrong number |
| Boost.Math, inverse Gaussian kurtosis at mean 1, scale 1 | 12 | 18 | The test expected the wrong number |
| Dask, total price from a lookup in partitions | 2 | 4 | 12 partition layouts were marked as expected failures |
| matrixStats, variance of 1, 3, 3 given as counts | 1.78 | 1.33 | Not examined |
| xarray, mean of 300 ones with 8-bit weights | 6.82 | 1 | Not examined |

## AI agents

AI agents wrote the 38 test files in [blind/](blind/). Each exercises the relevant bug under one of two [scoring rules](blind/METHOD.md). A **failing test** fails because of the bug and passes after the fix. A **marked test** flags the bug in a green run and changes outcome after the fix.

| Bug | Prompt | Failing | Marked |
|---|---|---:|---:|
| xarray weighted mean | Check scientific correctness and leave failures unmarked | 10 | 0 |
| xarray weighted mean | Write tests | 0 | 10 |
| pandas rolling variance | Write tests | 0 | 6 |
| scikit-learn BayesianRidge | Write tests | 0 | 6 |
| Boost.Histogram merge (C++) | Write tests with PASS or FAIL output | 6 | 0 |

The [paired logs](logs/agent/) show 16 files with failing tests and 22 green runs with expected failures on the affected version. The method covers 18 files for pandas, scikit-learn and Boost.Histogram. We apply the same criteria here to the 20 earlier xarray files.

We cannot verify that each attempt started fresh, that every attempt is here or that the agents were blind to the bug. The [sandbox](blind/sandbox.args) allowed network access. The [installed scikit-learn code](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L827-L835) named the problem with weights.

- **On the final fixed versions**, the logs show 23 ordinary failures. The 14 xarray failures and 5 Boost.Histogram `FAIL` lines also occurred before the fixes. One [Boost test](blind/boost-histogram-merge/sonnet-1/work/test_agent.cpp) prints `FAIL` unconditionally in the default build. The 2 pandas and 2 scikit-learn failures appeared only after the fixes.
- Pytest also counted 70 unexpected passes as failures because the tests had strict `xfail` marks. These are separate from the 23. Neither count measures individual assertions or distinct bugs.

## In current releases

We applied the same kinds of rules to other functions in current releases. We have open questions for Dask, pandas and Boost.Histogram. Maintainers hear about a possible error before we describe it here, so there are no details yet.

## What failed or changed

- The first full replay with worked examples reported 64 differences, all caused by our tool: it expected correct answers from the versions with the bug, and Docker did not work inside the sandbox.
- xarray's chunked `cumsum` (issue 11262) was left out: the difference is ordinary rounding.
- Julia 1.11 and R 4.4 could not run all older cases, so those use older pinned versions ([notes](docs/candidates/julia-r.md)).
- The replay on a busy 14-core machine took 64 to 89 s to install with packages already downloaded, and 110 to 251 s to check, depending on load.
- A first run from nothing, with a fresh clone and empty caches, took 603 s on the same busy machine with a fast connection: 3 s to download the compiler, 7 s to build, 5 s for the tool's own 56 tests, 127 s to install and 401 s to check all 39 cases, with 0 differences. The Julia and R images were already on the machine, so their download is not included.

## Safe to claim

- We replayed 39 real, fixed numerical bugs from 12 projects in 4 languages with one command and raw logs.
- For 21 of them, the project's own selected tests passed on the affected version in the same replay.
- For a user's own project, the tool checks rules in Python and C++, names the copy it tested, and writes a small test they can keep.

## Not safe to claim

- That we found a confirmed new bug.
- That AI agents miss these errors, or that our rules or instructions help them.
- That the tool saves review time or improves decisions. Nobody outside this project has used it.
- That these 39 cases represent numerical bugs in general. We chose each rule knowing the bug.
- That it finds more than Hypothesis, GeMTest or mutation tools, or that the idea is new. It is not; see the [comparison of existing tools](docs/landscape-open-source.md).
- That it is fast, or that passing means a project is correct.
