# What the tests written by AI agents showed

26 December 2026. This is an early experiment from before the collection had its
present form. Nothing else here depends on it.

AI agents wrote the 38 test files in this folder. Each exercises the relevant bug under one of two [scoring rules](METHOD.md). A **failing test** fails because of the bug and passes after the fix. A **marked test** flags the bug in a green run and changes outcome after the fix.

| Bug | Prompt | Failing | Marked |
|---|---|---:|---:|
| xarray weighted mean | Check scientific correctness and leave failures unmarked | 10 | 0 |
| xarray weighted mean | Write tests | 0 | 10 |
| pandas rolling variance | Write tests | 0 | 6 |
| scikit-learn BayesianRidge | Write tests | 0 | 6 |
| Boost.Histogram merge (C++) | Write tests with PASS or FAIL output | 6 | 0 |

The [paired logs](../logs/agent/) show 16 files with failing tests and 22 green runs with expected failures on the affected version. The method covers 18 files for pandas, scikit-learn and Boost.Histogram. We apply the same criteria here to the 20 earlier xarray files.

We cannot verify that each attempt started fresh, that every attempt is here or that the agents were blind to the bug. The [sandbox](sandbox.args) allowed network access. The [installed scikit-learn code](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L827-L835) named the problem with weights.

- **On the final fixed versions**, the logs show 23 ordinary failures. The 14 xarray failures and 5 Boost.Histogram `FAIL` lines also occurred before the fixes. One [Boost test](boost-histogram-merge/sonnet-1/work/test_agent.cpp) prints `FAIL` unconditionally in the default build. The 2 pandas and 2 scikit-learn failures appeared only after the fixes.
- Pytest also counted 70 unexpected passes as failures because the tests had strict `xfail` marks. These are separate from the 23. Neither count measures individual assertions or distinct bugs.
