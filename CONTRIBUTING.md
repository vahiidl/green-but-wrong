# Add a case

[Open an issue](https://github.com/vahiidl/green-but-wrong/issues/new?template=new-case.yml)
with a link to the public repair and a small test. No compiler or fork needed.

## Add a check to an existing case

1. Try another input for the same error. Show the arithmetic in a comment,
   as in the [unsorted NumPy example](cases/numpy-zero-weight.py).
2. Read the commands at the top. They run with your permissions. From the
   repository root with Bash, GNU `timeout` and [uv](https://docs.astral.sh/uv/),
   run `./check-case cases/numpy-zero-weight.py` with your filename.
   An earlier assertion may stop the test. Put yours first to
   check the failure, then restore the order and run again.
3. Open a pull request with just that file. AI help is welcome. Say what you used it for
   and check the answer yourself. We check the calculation and both runs,
   then merge or explain what needs changing.

## When we accept a case

- A [new example](cases/README.md) gives a wrong number without an error or
  warning about it. A wrong count such as the [length of a vector](cases/mdanalysis-frames.py)
  qualifies, as do NaN and infinity where a finite answer exists. Crashes
  and rounding in the last digits do not.
- The affected manual or a definition lets you work out the answer without
  the library. Check for another reading. We [withdrew RidgeCV](docs/candidates/after-v1.md#ridgecv-correction)
  because the manual specified standardized predictions.
- The test fails before the repair and passes afterwards on Linux using
  public code and data. For an unrepaired error, tell the project first
  and keep the details out of this repository.

## Your steps

Send **one file** for a new case.

1. Copy a test in `cases/` from the same project if possible. See [Python](cases/pandas-rolling-sem.py),
   [C++ with several Boost libraries](cases/boost-histogram-unsigned.cpp),
   [Fortran](cases/fortran-logspace.f90), [Julia](cases/distributions-truncated-quantile.jl)
   or [R](cases/performance-nagelkerke.R). Julia and R need a Docker image that supports both versions.
2. In the header give `Fix:`, `Report:` if available, the wrong value and both
   commands using the new filename alone. Check release tags. Specify the last affected and first fixed stable
   versions. For an unreleased fix, use its parent commit and the fix.
3. State the rule and show the arithmetic in a comment. A smaller input of
   your own is fine. Say which part of the report it illustrates. Near zero,
   use `pytest.approx(expected, rel=limit, abs=0)` for a purely relative check.
4. Read both commands. They run with your permissions. From the root
   with Bash, GNU `timeout` and [your language tools](cases/versions.md#tools-for-the-standalone-tests),
   run `./check-case cases/pandas-rolling-sem.py` with your own filename.
   Even after “Good”, compare the wrong value and its sign with the header.
5. Fill in the [pull request form](.github/pull_request_template.md).
   Describe any AI assistance and check the number yourself. The commit
   stays in your name. We can credit you in the README on request.
   Tests use the [MIT licence](LICENSE).

## What we do then

An edited test can pass automated checks (CI) alone.
For a new Python test, leave CI failures about the case list and
`check-installed.py` to us. We add those records.
See the [worked example](judging/worked/README.md#make-the-next-one).

1. Check both runs, links and arithmetic. [CI](.github/workflows/checks.yml)
   runs the Python tests. For C++, Julia, R and Fortran, review the header
   commands first, then choose [Run workflow](https://github.com/vahiidl/green-but-wrong/actions/workflows/native.yml)
   on the branch you reviewed. Record the affected
   manual, other readings and objections in [contracts](docs/contracts.md).
2. Link the [old assertion and fixture](reasons/METHOD.md) in the [index](cases/README.md).
   Write the matching [rule with dates](docs/rules.md#case-index), pin Python packages
   in [envs](envs/) where needed and [replay](docs/checker.md#replay-recorded-cases)
   the case. Try [random inputs](random/METHOD.md) on the repair. Narrow the
   scope or explain why we cannot take the case if the rule fails.
3. For Python, add the example in [versions.blood](scicheck/versions.blood).
   Replace the tables below the marker in [versions](cases/versions.md) with
   the output of `(cd scicheck && blood run scicheck.versions.main)`.
   Check the installed results and update the expected counts in
   [CI](.github/workflows/checks.yml) and [desktop runs](.github/workflows/desktop.yml).
4. From the root with [Blood](docs/checker.md#1-build-once), run
   `(cd scicheck && blood run scicheck.dataset.main) > cases.csv.new && mv cases.csv.new cases.csv`.
   Update the counts in the README, index, [data guide](docs/data.md) and website.
   Check with `python3 -m unittest scicheck/test_dataset.py`. The [weekly release check](.github/workflows/releases.yml) never updates these pages.

## Other help

[Correct a statement](https://github.com/vahiidl/green-but-wrong/issues/new?template=wrong-statement.yml) ·
[Report a command that fails](https://github.com/vahiidl/green-but-wrong/issues/new?template=tool-problem.yml) ·
[Build the checker](docs/checker.md)

Link to other people's code and issues instead of copying them. Describe
the calculation fairly and report failures as plainly as successes.
