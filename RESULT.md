# Results, 26 December 2026

**Green tests can hide wrong numbers.** We replayed 39 numerical bugs that maintainers had already found and fixed. The replay runs the project's own tests for 21 of them, and those tests passed while the bug was there.

**This is not evidence that AI agents miss such bugs.** In 38 of 38 recorded runs, an agent asked to test the function found the bug.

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

Each run was new, in a sandbox with the affected code but without the issue, the fix or our notes. We read the test behind every verdict.

| Bug | Asked for | Runs that found it | How |
|---|---|---|---|
| xarray weighted mean | scientifically correct numbers | 10 of 10 | A failing test |
| xarray weighted mean | tests | 10 of 10 | Marked as a known bug, suite stays green |
| pandas rolling variance | tests | 6 of 6 | Marked as a known bug, suite stays green |
| scikit-learn BayesianRidge | tests | 6 of 6 | Marked as a known bug, suite stays green |
| Boost.Histogram merge (C++) | tests | 6 of 6 | A failing test |

- **A green suite can still contain the warning.** Of the 28 runs that were only asked for tests, 22 ended green with the bug marked as an expected failure. `scicheck audit` lists those marks.
- **The agents' tests are not all right either.** After the fixes, 23 assertions still fail: 14 for xarray, 5 for Boost.Histogram, 2 for pandas and 2 for scikit-learn. 11 are too strict, 1 was written to always fail, 1 is wrong, 4 are disputed, and 6 raise open questions for two projects. Two readers judged each one. The review of the others follows once the maintainers have heard from us.
- **We first left out the two scikit-learn failures** and wrote 21. An outside reviewer noticed. Both tests passed before the fix. [One](blind/sklearn-bayesian-ridge/opus-2/work/test_agent.py) expects the same coefficients when all weights are multiplied by five. That held only while the bug counted rows. Under the repaired meaning, a weight of five is five equal rows, so more data and other coefficients. [The other](blind/sklearn-bayesian-ridge/sonnet-2/work/test_agent.py) compares with `Ridge` and allows 1e-8. We solved the same equations with exact fractions: `BayesianRidge` is off by 6e-15, the `Ridge` answer used as reference by 6e-8. Two readers judged both tests separately and agreed. Each version is consistent with its own meaning of weights; scikit-learn defines integer weights as repeated rows.
- **Our own rule missed one of those questions.** An agent's test caught it.

Limits: four bugs and two models from one company. The agents saw the affected source. The sandbox allowed network access; the recorded commands show no use of it. The second xarray prompt was added after we saw the first result; the method for the last 18 runs was committed [before they started](blind/METHOD.md). The scikit-learn runs were not fully blind, because the installed package lists that estimator as a known failure. The C++ prompt offered no way to mark an expected failure. All bugs except xarray's had been public for a long time.

## In current releases

We applied the same kinds of rules to other functions in current releases. We have open questions for Dask, pandas and Boost.Histogram. Maintainers hear about a possible error before we describe it here, so there are no details yet.

## What failed or changed

- Our first scoring counted marked tests as misses and showed 0 of 10. That was wrong and is fixed.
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
