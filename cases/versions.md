# Is it in the version I have?

From the clone's root, run `python -B check-installed.py` in your research
environment. It installs nothing. Failures come first. **Got** is the
value in your failed assertion. The published example and the version
that passed come from our tests. A patched build can behave differently
under the same version number.

**Could not check** means a call or import failed, for example because
pytest is missing. **Not installed** lists absent libraries once, but the
counts are per test. Exit 2 means a check was blocked or all libraries
were absent. Otherwise 1 means a failure and 0 means all checks that ran
passed. A pass covers only those inputs.

[Python](#choose-your-package) · [C++](#boost-stan-math-and-mlpack) · [Julia](#julia) · [R](#r) · [Fortran](#fortran)

Choose your library above and look for your **exact version**. **Wrong**
means we saw the error on that input. **Repaired** means the test passed
on the listed inputs. We cannot tell from these checks what happens on
an unlisted version, even between two entries. A fix in the source may
still be missing from a release.

**All 51 tests failed before the fix and passed afterwards** on the
versions in their headers. The Linux logs cover [30 Python tests](https://github.com/vahiidl/green-but-wrong/actions/runs/53172566197)
and [21 tests in other languages](https://github.com/vahiidl/green-but-wrong/actions/runs/52211905583).
All three batches of Python tests passed. The separate checks for the index
and installed packages failed in that run because two records were missing.
See [macOS and Windows results](#python-on-macos-and-windows) or
[how the other languages ran on Linux](#other-languages-on-linux).

On the [newest releases we checked on 27 December 2026](#release-checks-on-27-december-2026),
42 passed, [six still failed](releases.md) and one did not compile.
Boost 1.93.0, for example, still gave 12 instead of 18 for
[inverse Gaussian kurtosis](boost-math-inverse-gaussian.cpp).
[Try it in an empty folder](releases.md#boostmath-1930).

<details>
<summary>What a passing test tells you about your own data</summary>

We cover [a small set of examples](README.md). An unlisted package may
still have errors. Check your own inputs before drawing conclusions.

For example, pandas 3.0.0 passed the rolling variance test after one large
reading left the window but [can still fail after several](https://github.com/pandas-dev/pandas/issues/72910).
The [test](2-pandas-rolling-variance.py#L12-L26) allows 0.1% for four windows.
The [wider rule](2-pandas-rolling-variance.case#L19-L20) allows 1% because
[random inputs](../random/RESULT.md#tolerances-that-changed) gave errors up to 0.4%.

</details>

## Tools for the standalone tests

The two commands in each test header use the versions we checked. Run
them in separate empty folders with a copy of the test in each. For Python, copy each
`uv run` command without the leading `#`.
Where a command uses `git clone --revision`, use git 2.49 or newer.

| Test | What you need |
|---|---|
| Python | [uv](https://docs.astral.sh/uv/) on Linux, macOS or Windows (PowerShell 7). It fetches Python, pytest and the library. xarray and GeoCAT also need git. The pinned RDKit versions lack [Intel Mac builds](#python-on-macos-and-windows). |
| C++ | Linux with `g++` (C++17) and git. mlpack uses curl, GNU tar, xz and ar in place of git. |
| Julia and R | Linux with Docker and, except for Distributions.jl and performance, git. The Julia integer mean test also uses `sed`. |
| Fortran | Linux with gfortran, gcc, CMake, Make, uv, curl and GNU tar. |

## Try it in your Python environment

For one package, run the pytest command below its table from the root of
the clone or unpacked archive. For a single test, keep only its path after
`-q`. Dask needs both array and dataframe dependencies for the pair.

If an assertion fails, compare the value with the calculation in the
linked test. A collection error can stop every test. Check the dependencies
listed at the top of the file before drawing conclusions.

<details>
<summary>Check a dependency upgrade in two Python environments</summary>

Keep the current environment. Install the proposed upgrade in a second
one. Record both sets of package versions. Use the same checkout and
the same test files in both. Change `-q` to `-v` in your package command
to see each test name. For example, activate each environment in turn
and run this from the repository root.

```bash
python -m pytest -v cases/2-pandas-rolling-variance.py cases/pandas-duration-median.py cases/pandas-quantile-bins.py cases/pandas-rolling-sem.py
```

Match **names and outcomes** before comparing numbers. Here is what we
saw in clean environments with Python 3.12 and pytest 8.4.2.

| Environment | What ran | What to check |
| --- | --- | --- |
| pandas 2.3.3, NumPy 2.2.6 | Four assertion failures | Rolling standard error gave 0.7071 instead of 0.5. |
| pandas 3.0.0, NumPy 2.2.6 | Same four passed | The [same assertion](pandas-rolling-sem.py) now accepts the result. |
| pandas missing | Four collection errors, no tests ran | Fix the import before comparing. |

A skipped or missing test tells you nothing about its result. Two passes
can also hide a change within tolerance. Check your lab's own inputs
before switching.

</details>

<details>
<summary>Compare a whole pip freeze or requirements.txt file locally</summary>

Activate your Python environment and run this from the repository root in Bash on Linux.
Replace `python -m pip freeze` with `cat requirements.txt` for a file.
Only plain `name==version` lines count. The command skips ranges, comments,
URLs and environment markers. It reads the list locally.

```bash
printf 'Only listed cases. Any other version = not tested by us in this comparison.\n'
printf 'Package|Yours|Wrong|Repaired|Function and example (test)\n'
python -m pip freeze | grep -E '^[a-zA-Z0-9._-]+==[a-zA-Z0-9.!+_-]+$' |
  LC_ALL=C awk -F '==' '{gsub(/[-_.]+/, "-", $1); print tolower($1) "|" $2}' |
  LC_ALL=C sort |
  LC_ALL=C join -t '|' - <(grep -E '^[a-z0-9][a-z0-9-]*[|]' cases/versions.md)
```

This matches package names such as `geocat.comp` and `geocat-comp`.
Read **Yours** against **Wrong** and
**Repaired** for each input. If you see only the headings, check for errors
and make sure your list has plain pins for packages below.

</details>

## Other languages on Linux

On 28 December 2026 the [four Linux jobs](https://github.com/vahiidl/green-but-wrong/actions/runs/52211905583)
at [`7fb7c0c`](https://github.com/vahiidl/green-but-wrong/commit/7fb7c0cb3c22e10ca8a71159041b705249e47cc8)
ran both commands from each test on Ubuntu 24.04 x86-64, each in a fresh
folder containing only that file. All 21 tests (10 C++, 5 Julia, 5 R and
1 Fortran) failed on the affected version with the value in the header
and passed on the repair. Stan prints ln(4) as 1.38629, rounded to six
significant digits. Open a job and expand the test name to see the numbers.

## Python on macOS and Windows

On 28 December 2026 we ran [the installed checks](https://github.com/vahiidl/green-but-wrong/actions/runs/52218396426)
at [`9524a6d`](https://github.com/vahiidl/green-but-wrong/commit/9524a6d0353eadc143c610c804630672144b554a)
on macOS 15 (Apple silicon and Intel) and Windows Server 2025 x64.
With Python 3.12 and NumPy 2.2.6, all four pandas checks failed on 2.3.3
and passed on 3.0.0. Both NumPy checks passed each time. The libraries
for the other 22 checks were absent.

In a separate run that day we tried both `uv run` commands from each Python test,
each in a fresh folder with only the test file. The
[three desktop jobs](https://github.com/vahiidl/green-but-wrong/actions/runs/52209924025)
used uv 0.13.12 and PowerShell 7. We compared them with
[Linux x86-64](https://github.com/vahiidl/green-but-wrong/actions/runs/52209546427)
at the same [commit](https://github.com/vahiidl/green-but-wrong/commit/c780c466bd43457498c1adac6cd30c924755a83e)
(`c780c46`). These are the versions in the headers, separate from the newest releases below.

**All 28 cases ran on Apple silicon and Windows x64. On the Intel Mac, 27 ran.**
Every test that ran failed on the affected version and passed after the fix.
On Intel Macs the two RDKit commands cannot install the package. PyPI has
no Intel Mac build for [2026.9.1](https://pypi.org/project/rdkit/2026.9.1/#files)
or [2026.9.2](https://pypi.org/project/rdkit/2026.9.2/#files).

<details>
<summary>Results by test on macOS 15 and Windows Server 2025</summary>

**Same** means the same failing assertion and observed value as Linux,
then a pass. **Different number** means the assertion still failed but
the displayed number differed. A pass establishes agreement within the
test’s tolerance. We did not compare every bit of passing results.

| Test | Apple silicon | Intel Mac | Windows |
|---|---|---|---|
| [1-xarray-weighted-mean](1-xarray-weighted-mean.py) | Same | Same | Same |
| [2-pandas-rolling-variance](2-pandas-rolling-variance.py) | Different number | Same | Same |
| [3-sklearn-bayesian-ridge](3-sklearn-bayesian-ridge.py) | Same | Same | Same |
| [4-sklearn-median-error](4-sklearn-median-error.py) | Same | Same | Same |
| [astropy-linear-clip](astropy-linear-clip.py) | Same | Same | Same |
| [astropy-masked-limit](astropy-masked-limit.py) | Same | Same | Same |
| [astropy-polar-angle](astropy-polar-angle.py) | Same | Same | Same |
| [astropy-refraction-units](astropy-refraction-units.py) | Same | Same | Same |
| [dask-cumulative-product](dask-cumulative-product.py) | Same | Same | Same |
| [dask-lookup-partitions](dask-lookup-partitions.py) | Same | Same | Same |
| [geocat-vapor-slope](geocat-vapor-slope.py) | Same | Same | Same |
| [mdanalysis-frames](mdanalysis-frames.py) | Same | Same | Same |
| [mdanalysis-speed](mdanalysis-speed.py) | Same | Same | Same |
| [numpy-repeated-axis](numpy-repeated-axis.py) | Same | Same | Same |
| [numpy-zero-weight](numpy-zero-weight.py) | Same | Same | Same |
| [pandas-duration-median](pandas-duration-median.py) | Same | Same | Same |
| [pandas-quantile-bins](pandas-quantile-bins.py) | Same | Same | Same |
| [pandas-rolling-sem](pandas-rolling-sem.py) | Same | Same | Same |
| [pvlib-sunrise](pvlib-sunrise.py) | Same | Same | Same |
| [rdkit-chain](rdkit-chain.py) | Same | Cannot install | Same |
| [scanpy-group-scores](scanpy-group-scores.py) | Same | Same | Same |
| [scipy-integer-minimum](scipy-integer-minimum.py) | Same | Same | Same |
| [scipy-noncentral-t](scipy-noncentral-t.py) | Different number | Same | Same |
| [scipy-tukey-support](scipy-tukey-support.py) | Same | Same | Same |
| [scipy-yule-weights](scipy-yule-weights.py) | Same | Same | Same |
| [sklearn-grid-score](sklearn-grid-score.py) | Same | Same | Same |
| [statsmodels-equivalence](statsmodels-equivalence.py) | Same | Same | Same |
| [statsmodels-fdr-order](statsmodels-fdr-order.py) | Same | Same | Same |

Since the [earlier run](https://github.com/vahiidl/green-but-wrong/actions/runs/52200220985),
Dask shows both products, `[1.5, 3.75]` against `[1, 2]`, where it showed
only `3.75` against `2`. The printed allowances changed from 1e−12 to
7.8e−13 for Bayesian ridge and to 5e−13 for the rolling standard error
(also in the README example),
and from 0.001 to 1e−8 bits for RDKit.

The [README example](../README.md) also failed at 0.7071 and passed at
0.5. In the [classroom demonstration](../docs/exercise.md#after-the-exercise--ten-minutes-with-a-projector)
the labels passed twice and the bin code changed from 1 to 0.
The [worked example](../judging/worked/) and the [withdrawn RidgeCV
example](../docs/candidates/after-v1.md#ridgecv-correction) matched
their Linux runs too. Both remain outside the 51 cases.

</details>

### Why two numbers changed on Apple silicon

<details>
<summary>Rounding changed the values for pandas and SciPy. Both tests still caught the errors.</summary>

| Affected calculation | Linux, Intel Mac and Windows | Apple silicon | Expected |
|---|---:|---:|---:|
| [pandas 2.3.3 rolling variance](2-pandas-rolling-variance.py) | 0.3294270831781129 | 0.33047904578658444 | 1/3 |
| [SciPy 1.14.1 noncentral t probability](scipy-noncentral-t.py) | 5.469783222631199e−6 | 5.4697832222711895e−6 | ≈5.470301138228316e−6 |

The SciPy reference is `(erfc(2)/2)²`. The test prints 5.470301138228313e−6
on both Macs and 5.470301138228315e−6 on Linux and Windows. That rounding
difference is much smaller than the 5.5e−12 allowance.

The Apple silicon builds combine a multiplication and an addition or
subtraction into one instruction that rounds once. The Intel Mac builds
round the product first. We checked the instructions in the Python 3.12
wheels and reproduced both pairs of values on Linux.

- [pandas subtracts a large product](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/_libs/window/aggregations.pyx#L399-L409)
  when 10⁷ leaves the window. Rounding the product first leaves 0.4921875
  in the sum of squared deviations. A fused subtraction leaves 0.494291425216943.
  The last reading then gives the two variances above.
- [SciPy sums terms of opposite signs](https://github.com/scipy/scipy/blob/v1.14.1/scipy/special/cdflib.c#L5263-L5348).
  Compiling that file with Clang 23 on x86-64 at `-O3 -march=native`
  and switching `-ffp-contract=off` to `on` reproduced the change in
  `cdftnc_which1(-1, 1, 4)`. Both values miss the same tail probability.

</details>

## Release checks on 27 December 2026

We tried all 49 tests on the projects’ newest stable releases. **42 passed**.
[Six still gave the wrong number](releases.md), five in Boost and one in
Fortran stdlib. The repaired commits passed in both
[Boost](TESTED.md) and [Fortran stdlib](../docs/candidates/after-v1.md#fortran-stdlib--the-middle-of-a-logarithmic-grid).
The mlpack test did not compile. The commands in the tests use the original versions.

[Saved output](release-checks.txt) covers the separate [GitHub run](https://github.com/vahiidl/green-but-wrong/actions/runs/52054923774)
for Python and Boost and a local repeat of the six failures. For other
release checks we kept the table alone.

**GeoCAT-comp is outside the six.** Its newest GitHub release passed,
but the latest version on [PyPI](https://pypi.org/project/geocat-comp/2026.4.0/),
2026.4.0, still gave [0.14466955 instead of about 0.144746 at 68 °F](geocat-vapor-slope.py).

### Python releases

All 28 tests passed on Python 3.13.18 with the versions below. Each package
name links to the inputs and commands. We installed each package separately
from PyPI except where noted.

| Package | Release | Tests passed |
|---|---|---:|
| [astropy](#astropy) | 8.0.3 | 4 |
| [dask](#dask) | 2026.11.0 | 2 |
| [geocat-comp](#geocat-comp) | [2026.11.0](https://github.com/NCAR/geocat-comp/releases/tag/v2026.11.0) | 1 |
| [mdanalysis](#mdanalysis) | 2.11.0 | 2 |
| [numpy](#numpy) | 2.5.5 | 2 |
| [pandas](#pandas) | 3.1.2 | 4 |
| [pvlib](#pvlib) | 0.16.2 | 1 |
| [rdkit](#rdkit) | 2026.9.3 | 1 |
| [scanpy](#scanpy) | 1.13.1 | 1 |
| [scikit-learn](#scikit-learn) | 1.10.0 | 3 |
| [scipy](#scipy) | 1.18.1 | 4 |
| [statsmodels](#statsmodels) | 0.15.0 | 2 |
| [xarray](#xarray) | 2026.12.0 | 1 |

**Scanpy** passed with scikit-learn 1.7.2. With scikit-learn 1.10.0
the test stopped before computing a score because `LogisticRegression`
no longer accepts `multi_class`.

### Boost, Stan Math and mlpack

[Boost 1.93.0](https://github.com/boostorg/boost/releases/tag/boost-1.93.0)
still gave five wrong answers here. We used the [Math](https://github.com/boostorg/math/tags)
and [Histogram](https://github.com/boostorg/histogram/tags) headers and matching Boost dependencies.

| Boost function and input | Wrong | Repaired | 1.93.0 result |
|---|---|---|---|
| [Histogram integer::index of 1 on an unsigned axis starting at 2](boost-histogram-unsigned.cpp) | 1.92.0, 1.93.0 | Not released yet | 3 instead of −1 |
| [Math median, binomial with 3 trials and p = ¼](boost-math-binomial.cpp) | 1.92.0, 1.93.0 | Not released yet | 0 instead of 1 |
| [Math pdf, gamma at zero with shape 1 and scale ½](boost-math-gamma.cpp) | 1.92.0, 1.93.0 | Not released yet | 0 instead of 2 |
| [Math kurtosis_excess, hypergeometric with one draw and two successes in four](boost-math-hypergeometric.cpp) | 1.92.0, 1.93.0 | Not released yet | 1 instead of −2 |
| [Math kurtosis, inverse Gaussian with mean and scale 1](boost-math-inverse-gaussian.cpp) | 1.92.0, 1.93.0 | Not released yet | 12 instead of 18 |
| [Histogram weighted_mean::variance, merge (1, 2) with (1, 4)](5-boost-histogram-merge.cpp) | 1.75.0 | 1.76.0 | Passed |
| [Histogram variable::value, circular axis at index 1.5](boost-histogram-circular.cpp) | 1.92.0 | 1.93.0 | Passed |
| [Math median_absolute_deviation of 1 and 3](boost-math-mad.cpp) | 1.82.0 | 1.83.0 | Passed |

| Library, function and input | Wrong | Repaired | Newest release |
|---|---|---|---|
| [Stan Math log_falling_factorial, 3 picks from 4](stan-log-falling-factorial.cpp) | 2.9.0 | 2.10.0 | [5.4.0](https://github.com/stan-dev/math/releases/tag/v5.4.0) passed |
| [mlpack BatchNorm::Forward after a binary reload](mlpack-batch-norm.cpp) | Not tested | Not tested | [4.9.0](https://github.com/mlpack/mlpack/releases/tag/4.9.0) not tested |

Stan Math 5.4.0 moved the header from `prim/scal/fun` to `prim/fun`.
We changed only that include in the test and compiled with `-pthread`.

The mlpack test did not compile.
[3.4.2](https://github.com/mlpack/mlpack/tree/3.4.2) used Boost serialization
instead of cereal. [4.0.0](https://github.com/mlpack/mlpack/tree/4.0.0)
contains the fix. Both 4.0.0 and 4.9.0 lack `mlpack::ann::BatchNorm`.
We have a result only for the [two commits](../docs/candidates/new-cases.md#mlpack-2999).

### Julia

| Package, function and input | Wrong | Repaired | Newest release |
|---|---|---|---|
| [Statistics.jl mean of two copies of 2⁶²](julia-integer-mean.jl) | 1.4.0 | 1.5.0 | 1.11.5 passed |
| [Statistics.jl mean of a range centred on −3 × 2⁶¹](julia-range-mean.jl) | 1.10.0, 1.11.0 | 1.11.1 | 1.11.5 passed |
| [Statistics.jl quantile of Int16 values −20000 and 20000](julia-quantile-width.jl) | 1.9.0 | 1.10.0 | 1.11.5 passed |
| [Statistics.jl quantile! of a column with alpha 0 and beta 1](julia-quantile-shape.jl) | 1.11.1 | 1.11.4 | 1.11.5 passed |
| [Distributions.jl quantile at the upper limit of a truncated normal](distributions-truncated-quantile.jl) | 0.25.95 | 0.25.96 | [0.25.137](https://github.com/JuliaStats/Distributions.jl/releases/tag/v0.25.137) passed |

Use the [Statistics.jl tags](https://github.com/JuliaStats/Statistics.jl/tags).
The Julia runtime can bundle a different revision. We checked the loaded
source path on Julia 1.4.2 for the two oldest tags and 1.9.4 for the rest.
For Distributions.jl we used Julia 1.9.4 and, for 0.25.137, 1.11.7.

### R

| Package, function and input | Wrong | Repaired | Newest release |
|---|---|---|---|
| [matrixStats rowVars on an array with a supplied mean](r-array-variance.R) | 0.57.0 | 0.58.0 | 1.6.0 passed |
| [matrixStats weightedVar of 1 and 3 with counts 2 and 2](r-frequency-variance.R) | 0.14.2 | 0.15.0 | 1.6.0 passed |
| [matrixStats weightedMad with indices 1 to 3](r-mad-subset.R) | 1.5.0 | 1.6.0 | 1.6.0 passed |
| [matrixStats x_OP_y adding 1 to 1.5 with commute = TRUE](r-mixed-addition.R) | 1.5.0 | 1.6.0 | 1.6.0 passed |
| [performance r2_nagelkerke with missing predictor values](performance-nagelkerke.R) | 0.13.0 | 0.14.0 | 0.20.0 passed |

We used CRAN sources for [matrixStats](https://github.com/HenrikBengtsson/matrixStats/tree/1.6.0)
on R 4.1.3 and [performance](https://github.com/easystats/performance/releases/tag/v0.20.0)
on R 4.4.3. For performance 0.20.0 we used insight 1.6.0, datawizard 1.4.1 and bayestestR 0.20.0.

### Fortran

| Library, function and input | Wrong | Repaired | Newest release |
|---|---|---|---|
| [stdlib logspace, three points from 4⁰ to 4¹ with integer exponents](fortran-logspace.f90) | 0.8.0, 0.8.1 | Not released yet | [0.8.1](https://github.com/fortran-lang/stdlib/releases/tag/v0.8.1) gave 1 instead of 2 in the middle |

In 0.8.0 the CMake target was `math` and the library was `libmath.a`.
In 0.8.1 the build command in the test worked unchanged apart from the tag.

## Choose your package

[How to run the Python tests](#try-it-in-your-python-environment) · [Newest Python releases](#python-releases)

<!-- blood run scicheck.versions.main -->

[astropy](#astropy) · [dask](#dask) · [geocat-comp](#geocat-comp) · [mdanalysis](#mdanalysis) · [numpy](#numpy) · [pandas](#pandas) · [pingouin](#pingouin) · [pvlib](#pvlib) · [rdkit](#rdkit) · [scanpy](#scanpy) · [scikit-learn](#scikit-learn) · [scipy](#scipy) · [statsmodels](#statsmodels) · [xarray](#xarray)

## astropy

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
astropy|7.0.0|7.0.1|[represent_as from cylindrical to spherical at radius 1 m and height 10⁸ m](astropy-polar-angle.py)
astropy|7.0.1|7.0.2|[LinearStretch with slope 2 and clipping on pixel 0.75](astropy-linear-clip.py)
astropy|7.0.1|7.0.2|[MinMaxInterval.get_limits on 1, 2, 10 with 10 masked](astropy-masked-limit.py)
astropy|7.0.1|7.0.2|[erfa.ufunc.apio with Astropy quantities, polar motion 1 arcsec and refraction 0.0002 rad](astropy-refraction-units.py)

```bash
python -m pytest -q cases/astropy-linear-clip.py cases/astropy-masked-limit.py cases/astropy-polar-angle.py cases/astropy-refraction-units.py
```

## dask

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
dask|2025.9.2|2025.10.0|[cumprod on 1.5, 2.5 in separate chunks with an int64 accumulator](dask-cumulative-product.py)
dask|2026.3.0|2026.6.0|[Series.map on product IDs 2, 0 with prices 2, 5, 11 split across two partitions](dask-lookup-partitions.py)

```bash
python -m pytest -q cases/dask-cumulative-product.py cases/dask-lookup-partitions.py
```

## geocat-comp

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
geocat-comp|PyPI 2026.4.0, tag v2026.04.0, commit 59122e9|tag v2026.11.0, commit f862408|[saturation_vapor_pressure_slope at 68 °F](geocat-vapor-slope.py)

```bash
python -m pytest -q cases/geocat-vapor-slope.py
```

## mdanalysis

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
mdanalysis|2.10.0|2.11.0|[GNMAnalysis on 4 frames of 3 points split between 2 workers](mdanalysis-frames.py)
mdanalysis|2.9.0|2.10.0|[units.convert from 1 Å/fs to Å/ps](mdanalysis-speed.py)

```bash
python -m pytest -q cases/mdanalysis-frames.py cases/mdanalysis-speed.py
```

## numpy

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
numpy|2.1.1|2.1.2|[fft.rfftn on a 2 × 2 array of ones with axes (0, 0, 1) and lengths (2, 4, 2)](numpy-repeated-axis.py)
numpy|2.1.2|2.1.3|[quantile at zero on 0, 1, 2 with weights 0, 0, 1 and inverted CDF](numpy-zero-weight.py)

```bash
python -m pytest -q cases/numpy-repeated-axis.py cases/numpy-zero-weight.py
```

## pandas

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
pandas|2.3.3|3.0.0|[groupby().median() on 1 s, 9 s and a missing duration](pandas-duration-median.py)
pandas|2.3.3|3.0.0|[qcut on 0, 1, 2, 3 with three bins](pandas-quantile-bins.py)
pandas|2.3.3|3.0.0|[rolling(2).sem() on 0, 1](pandas-rolling-sem.py)
pandas|2.3.3|3.0.0|[rolling(3).var() on 10⁷, 1, 2, 1](2-pandas-rolling-variance.py)

```bash
python -m pytest -q cases/2-pandas-rolling-variance.py cases/pandas-duration-median.py cases/pandas-quantile-bins.py cases/pandas-rolling-sem.py
```

## pingouin

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
pingouin|0.6.1|0.7.0|[chi2_independence on counts [[15, 5], [5, 15]] and one missing pair, without Yates’ correction](pingouin-cramer-missing.py)

```bash
python -m pytest -q cases/pingouin-cramer-missing.py
```

## pvlib

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
pvlib|0.15.2|0.16.0|[sun_rise_set_transit_spa at 40° N, 80° W on 1 January 2000 at 19:00 UTC−05](pvlib-sunrise.py)

```bash
python -m pytest -q cases/pvlib-sunrise.py
```

## rdkit

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
rdkit|2026.9.1|2026.9.2|[AvgIpc on an unbranched chain of 120 carbon atoms](rdkit-chain.py)

```bash
python -m pytest -q cases/rdkit-chain.py
```

## scanpy

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
scanpy|1.9.3|1.9.4|[rank_genes_groups with logistic regression on groups of size 2, 4, 8 in reverse order](scanpy-group-scores.py)

```bash
python -m pytest -q cases/scanpy-group-scores.py
```

## scikit-learn

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
scikit-learn|1.6.1, 1.7.2|1.8.0|[median_absolute_error on errors 1, 2 with weights 1, 1](4-sklearn-median-error.py)
scikit-learn|1.6.1|1.7.0|[GridSearchCV with a zero predictor, targets 0, 1 and validation weights 1, 3](sklearn-grid-score.py)
scikit-learn|1.6.1|1.7.2, 1.8.0|[BayesianRidge.fit with weights 1, 2, 1 and one update](3-sklearn-bayesian-ridge.py)

```bash
python -m pytest -q cases/3-sklearn-bayesian-ridge.py cases/4-sklearn-median-error.py cases/sklearn-grid-score.py
```

## scipy

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
scipy|1.14.1|1.15.0|[special.logsumexp on 0, −42, −42](scipy-logsumexp.py)
scipy|1.14.1|1.15.0|[special.nctdtr with one degree of freedom, noncentrality 4 and x = −1](scipy-noncentral-t.py)
scipy|1.14.1|1.15.0|[stats.tukeylambda.support at shape 0.5](scipy-tukey-support.py)
scipy|1.15.3|1.16.0|[cdist with Yule distance and four weights of 0.5](scipy-yule-weights.py)
scipy|1.15.3|1.16.0|[stats.tmin on int64 values 2⁵³ + 1 and 2⁵³ + 3](scipy-integer-minimum.py)

```bash
python -m pytest -q cases/scipy-integer-minimum.py cases/scipy-logsumexp.py cases/scipy-noncentral-t.py cases/scipy-tukey-support.py cases/scipy-yule-weights.py
```

## statsmodels

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
statsmodels|0.13.5|0.14.0|[fdrcorrection_twostage with BKY on p-values 0.5, 0.1](statsmodels-fdr-order.py)
statsmodels|0.13.5|0.14.0|[tost_proportions_2indep with 30/100 and 50/100 at margins ±0.2](statsmodels-equivalence.py)

```bash
python -m pytest -q cases/statsmodels-equivalence.py cases/statsmodels-fdr-order.py
```

## xarray

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
xarray|PyPI 2026.9.0, tag v2026.09.0, commit 6a18b1d02329|PyPI 2026.12.0, tag v2026.12.0, commit f12ea29d55a6|[weighted().mean() on 1, 1, 2 with uint8 weights 1, 1, 255](1-xarray-weighted-mean.py)

```bash
python -m pytest -q cases/1-xarray-weighted-mean.py
```
