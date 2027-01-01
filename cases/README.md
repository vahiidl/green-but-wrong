# All cases

[Means, sums and products](#means-sums-and-products)\
[Variance, standard error and spread](#variance-standard-error-and-spread)\
[Medians, quantiles and extremes](#medians-quantiles-and-extremes)\
[Counting into bins](#counting-into-bins)\
[Probability distributions](#probability-distributions)\
[Tests, scores and fitted models](#tests-scores-and-fitted-models)\
[Units, dates and coordinates](#units-dates-and-coordinates)\
[Tables, images and transforms](#tables-images-and-transforms)

[Download CSV](../cases.csv?raw=1) · [Data guide](../docs/data.md)

Copy the test from the first column into two separate empty folders.
Run the first command in one folder, the second in the other.
For [Python on Linux, macOS or Windows (PowerShell 7)](versions.md#python-on-macos-and-windows),
copy the `uv run` lines without the leading `#`. For other languages,
use the header commands in Bash on Linux. The first prints
the wrong result and fails. The second passes.
On Intel Macs the RDKit versions cannot be installed with these commands.
On Apple silicon [two wrong values differ from Linux](versions.md#why-two-numbers-changed-on-apple-silicon).

[Check your release](versions.md).
The last column flags **unreleased fixes** as of 27 December 2026.
Swipe across the table on a phone.

<details>
<summary>Values, old checks and case files</summary>

We show the arithmetic for each example. Some tests also compare two
calculations. Linux values show at most six digits. The linked old test
or note may use a different input.

- **never tried it:** the test ran no input that goes wrong.
- **accepted it:** the test compared the wrong number and passed.
- **never looked:** the test ran the input but did not compare this number.
- **expected or off:** the comparison failed as expected or did not run.

In each `.case` file, `scope` says where the rule should hold and `sizes`
lists the lengths tried in replay. The standalone test can use fewer examples.
We assume intermediate calculations neither overflow nor underflow after
repair. We chose the tolerances. For example, [pandas warns](https://github.com/pandas-dev/pandas/blob/v2.3.3/doc/source/user_guide/window.rst#L70-L76)
that earlier large readings can still affect later windows.

</details>

<details>
<summary>When we added each case (* and †)</summary>

A star marks the eight cases [added after the first 39](../docs/data.md#how-the-cases-were-chosen)
in v1.0. A dagger (†) marks later additions.

See the [project evidence](../docs/contracts.md), [method](../reasons/METHOD.md) and results for the
[first 38 retained cases](TESTED.md), [eight more in v1.0](../docs/candidates/new-cases.md)
and [five since v1.0](../docs/candidates/after-v1.md#additions).

</details>

## Means, sums and products

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Storing the same small counts in a wider type must preserve the weighted mean](1-xarray-weighted-mean.py) | `weighted().mean()` · xarray, Python | 512 | 1.99222 | [never tried it](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/xarray/tests/test_weighted.py#L187-L197) | [fix](https://github.com/pydata/xarray/pull/11868) · [case](1-xarray-weighted-mean.case) |
| [Converting exactly representable integers to double precision must preserve their mean](julia-integer-mean.jl) | `mean` · Statistics.jl, Julia | −4.61169e+18 | 4.61169e+18 | [never tried it](https://github.com/JuliaStats/Statistics.jl/blob/542f57eabb869099880fdb925c83617199d21bc7/test/runtests.jl#L72-L77) | [fix](https://github.com/JuliaStats/Statistics.jl/pull/25) · [case](julia-integer-mean.case) |
| [Listing every element of a short range must preserve its mean even near the Int64 limits](julia-range-mean.jl) | `mean` · Statistics.jl, Julia | 2.30584e+18 | −6.91753e+18 | [never tried it](https://github.com/JuliaStats/Statistics.jl/blob/a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9/test/runtests.jl#L190-L198) | [fix](https://github.com/JuliaStats/Statistics.jl/pull/150) · [case](julia-range-mean.case) |
| [Reversing the operands must preserve the sum of a fractional matrix entry and an integer](r-mixed-addition.R) | `x_OP_y` · matrixStats, R | 2 | 2.5 | [never tried it](https://github.com/HenrikBengtsson/matrixStats/blob/e93156780b17468b6aa63b91cd61f7869984c830/tests/x_OP_y.R#L78-L98) | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d) · [case](r-mixed-addition.case) |
| [Multiplying in chunks, in sequence, must match NumPy when both store running products as integers](dask-cumulative-product.py) | `cumprod` · dask, Python | 3.75 | 2 | [never tried it](https://github.com/dask/dask/blob/860685b866baf8b09b686036081b99cbe6662394/dask/array/tests/test_reductions.py#L627-L648) | [fix](https://github.com/dask/dask/pull/12097) · [case](dask-cumulative-product.case) |
| [Three positive, logarithmically spaced points must have the geometric mean in the middle](fortran-logspace.f90) | `logspace` · stdlib †, Fortran | 1 | 2 | [never tried it](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/test/math/test_logspace.f90#L211-L240) | [fix](https://github.com/fortran-lang/stdlib/pull/1129) · [not released yet](versions.md#fortran) · [case](fortran-logspace.case) |
| [Small positive terms beside 1 must give a positive logarithm](scipy-logsumexp.py) | `logsumexp` · scipy †, Python | 0 | 1.14990e-18 | [never tried it](https://github.com/scipy/scipy/blob/f20fb1de05de7d9d033001963f47d4d7885b2145/scipy/special/tests/test_logsumexp.py#L59-L63) | [fix](https://github.com/scipy/scipy/pull/21597) · [case](scipy-logsumexp.case) |

## Variance, standard error and spread

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [After one large reading leaves the window, we allow 0.1% error in the sample variance here and 1% in replay](2-pandas-rolling-variance.py) | `Rolling.var` · pandas, Python | 0.329427 | 0.333333 | [never tried it](https://github.com/pandas-dev/pandas/blob/446d8098f4f2dab87d043eea993a85cc2b95cd35/pandas/tests/window/test_rolling.py#L1088-L1109) · a different outlier passed | [fix](https://github.com/pandas-dev/pandas/pull/63048) · [case](2-pandas-rolling-variance.case) |
| [For n independent, identically distributed readings, estimate the standard error of the window mean as the sample standard deviation divided by √n](pandas-rolling-sem.py) | `Rolling.sem` · pandas, Python | 0.707107 | 0.5 | [accepted it](https://github.com/pandas-dev/pandas/blob/0894be8522eebf06c6bb08dca7ad7d3ab9f9749a/pandas/tests/window/test_rolling.py#L1075-L1082) | [fix](https://github.com/pandas-dev/pandas/pull/63181) · [case](pandas-rolling-sem.case) |
| [Splitting the data in two and merging must give the same variance as using all of it at once](5-boost-histogram-merge.cpp) | `weighted_mean::variance` · Boost.Histogram, C++ | 1.66667 | 2 | [accepted it](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/test/storage_adaptor_test.cpp#L229-L238) | [fix](https://github.com/boostorg/histogram/pull/311) · [case](5-boost-histogram-merge.case) |
| [Specifying the same rows and their means must give the same variance for array and matrix storage](r-array-variance.R) | `rowVars` · matrixStats, R | 2.5 | 1.66667 | [never tried it](https://github.com/HenrikBengtsson/matrixStats/blob/1855ccdbcda625bdeaca1e6512fc3738941f67fc/tests/rowVars.R#L46-L74) | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/fdab1bc6d2957ddd30388a8818b89471bb316f1f) · [case](r-array-variance.case) |
| [Frequency weights must give the same sample variance as repeating each observation](r-frequency-variance.R) | `weightedVar` · matrixStats, R | 2 | 1.33333 | [expected or off](https://github.com/HenrikBengtsson/matrixStats/blob/d4bbd78689dd0ad2b30faf559a06c996e6971f7a/tests/weightedVar.R#L65-L71) | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b121ae781446037d3d9bc43701c57d96584de1d0) · [case](r-frequency-variance.case) |
| [Adding a constant must preserve the median absolute deviation when the center shifts too](boost-math-mad.cpp) | `median_absolute_deviation` · Boost.Math, C++ | 2 | 1 | [never tried it](https://github.com/boostorg/math/blob/7ce0570e4475669dffa33b8e147265af72c65fe4/test/univariate_statistics_backwards_compatible_test.cpp#L612-L620) | [fix](https://github.com/boostorg/math/commit/0852c16a2a23f25e284b796a9f69cf98ff86bea9) · [case](boost-math-mad.case) |
| [Selecting observations by index must give the same median absolute deviation as subsetting first](r-mad-subset.R) | `weightedMad` · matrixStats, R | 3 | 1 | [never tried it](https://github.com/HenrikBengtsson/matrixStats/blob/9e3c8acdd055454d7bbae337bfc462ad0b3a3e7f/tests/weightedVar_etal_subset.R#L3-L32) | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d) · [case](r-mad-subset.case) |

**What does a weight of 2 mean?** Take readings 1 and 3, each with
weight 2. The mean is 2. Each squared distance from it is 1.

- **Frequency weights** count observations. The sample is 1, 1, 3, 3,
  so the sample variance is 4 / (4 − 1) = **4/3**.
- **Reliability weights** here give two readings equal importance.
  Doubling both weights adds no observations. The ordinary sample
  variance of those two readings is 2 / (2 − 1) = **2**.

Our [matrixStats test](r-frequency-variance.R) assumes counts. The maintainer
[added the comparison as a comment](https://github.com/HenrikBengtsson/matrixStats/commit/4e764940175a1fa622b388de4503aa3bb61aa674)
after the [report](https://github.com/HenrikBengtsson/matrixStats/issues/72#issuecomment-146642369)
and enabled it with the fix.
The [old manual](../docs/contracts.md) left the meaning open. The fix
specified counts. [NIST Dataplot, equation 2-24](https://www.itl.nist.gov/div898/software/dataplot/refman2/ch2/weighvar.pdf)
uses a different divisor and gives **2** here.
You can check both calculations with [NumPy 2.1](https://numpy.org/doc/2.1/reference/generated/numpy.cov.html)
using `np.cov([1, 3], fweights=[2, 2], ddof=1)` and then replacing
`fweights` with `aweights`.

## Medians, quantiles and extremes

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Treating integer weights as counts, the zeroth quantile is the minimum after repetition](numpy-zero-weight.py) | `quantile` · numpy, Python | 0 | 2 | [never tried it](https://github.com/numpy/numpy/blob/83c34d57e26e25f8ec69995bc2228f07ff21efab/numpy/lib/tests/test_function_base.py#L3948-L3963) | [fix](https://github.com/numpy/numpy/pull/27549) · [case](numpy-zero-weight.case) |
| [Using the midpoint median, equal positive whole weights must give the same median error as no weights](4-sklearn-median-error.py) | `median_absolute_error` · scikit-learn, Python | 1 | 1.5 | [expected or off](https://github.com/scikit-learn/scikit-learn/blob/aa8b11324399a6c80324f46ce367a43b02471441/sklearn/metrics/tests/test_common.py#L1485-L1493) · [exclusion](https://github.com/scikit-learn/scikit-learn/blob/aa8b11324399a6c80324f46ce367a43b02471441/sklearn/metrics/tests/test_common.py#L556-L562) | [fix](https://github.com/scikit-learn/scikit-learn/pull/30787) · [case](4-sklearn-median-error.case) |
| [The group median skips missing durations when the observations and median are whole seconds](pandas-duration-median.py) | `GroupBy.median` · pandas, Python | 1 s | 5 s | [never tried it](https://github.com/pandas-dev/pandas/blob/e9381aedb7ea950b499ca37ef27c3c48fa3fac9d/pandas/tests/groupby/test_numeric_only.py#L52-L86) · [NaT with mean](https://github.com/pandas-dev/pandas/blob/e9381aedb7ea950b499ca37ef27c3c48fa3fac9d/pandas/tests/groupby/aggregate/test_aggregate.py#L1470-L1478) | [fix](https://github.com/pandas-dev/pandas/pull/57957) · [case](pandas-duration-median.case) |
| [Reshaping a sample into one column must preserve its quantiles with the same interpolation settings](julia-quantile-shape.jl) | `quantile!` · Statistics.jl, Julia | 4 | 3 | [never tried it](https://github.com/JuliaStats/Statistics.jl/blob/ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d/test/runtests.jl#L731-L734) | [fix](https://github.com/JuliaStats/Statistics.jl/pull/205) · [case](julia-quantile-shape.case) |
| [Widening signed integers must preserve the sample quantile](julia-quantile-width.jl) | `quantile` · Statistics.jl, Julia | −32768 | 0 | [never tried it](https://github.com/JuliaStats/Statistics.jl/blob/bb7063d77a47e3fdc782d33b586d02c12908791e/test/runtests.jl#L595-L596) | [fix](https://github.com/JuliaStats/Statistics.jl/pull/145) · [case](julia-quantile-width.case) |
| [Adding a common integer offset must shift the untrimmed minimum by that exact offset](scipy-integer-minimum.py) | `tmin` · scipy, Python | 0 after subtracting 2⁵³ | 1 | [never tried it](https://github.com/scipy/scipy/blob/3bca7ec1dc19a6598af08e259e075da06ce7ab22/scipy/stats/tests/test_stats.py#L178-L188) | [fix](https://github.com/scipy/scipy/pull/22628) · [case](scipy-integer-minimum.case) |
| [Masking a pixel in a NumPy array must give the same upper display limit as removing it](astropy-masked-limit.py) | `MinMaxInterval.get_limits` · astropy, Python | 10 | 2 | [never tried it](https://github.com/astropy/astropy/blob/f9dfa62676b28a427aa84438ee604a140cc9cda2/astropy/visualization/tests/test_interval.py#L52-L56) | [fix](https://github.com/astropy/astropy/pull/17927) · [case](astropy-masked-limit.case) |

## Counting into bins

These are about quantile bins, circular axes and unsigned integers. None is about a
decimal bin width or a value on the last edge.

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [For n + 1 equally spaced values, the first of n right-closed quantile bins contains exactly two values](pandas-quantile-bins.py) | `qcut` · pandas, Python | 1 | 2 | [never looked](https://github.com/pandas-dev/pandas/blob/5591ef31e08b798bea5309c4adaee20423c5e371/pandas/tests/reshape/test_qcut.py#L178-L188) | [fix](https://github.com/pandas-dev/pandas/pull/59409) · [case](pandas-quantile-bins.case) |
| [Within one period, circular and ordinary axes with the same edges must give the same coordinates](boost-histogram-circular.cpp) | `variable::value` · Boost.Histogram, C++ | 2 | 3 | [never tried it](https://github.com/boostorg/histogram/blob/5f7828d24c5e0e4b8dd7333c7f343122939d5793/test/axis_variable_test.cpp#L106-L115) | [fix](https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711) · [case](boost-histogram-circular.case) |
| [Nonnegative integer data must land in the same bins on signed and unsigned axes with the same limits](boost-histogram-unsigned.cpp) | `integer::index` · Boost.Histogram, C++ | 3 | −1 | [never tried it](https://github.com/boostorg/histogram/blob/f9017f94684583eeef80eb230768c932a8a6e76c/test/axis_integer_test.cpp#L90-L99) | [fix](https://github.com/boostorg/histogram/pull/447) · [not released yet](versions.md#boost-stan-math-and-mlpack) · [case](boost-histogram-unsigned.case) |

## Probability distributions

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [At least half the probability must lie at or below the reported binomial median](boost-math-binomial.cpp) | `median(binomial)` · Boost.Math, C++ | 0 | 1 | [never tried it](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/test/compile_test/test_dist_binomial_incl.cpp#L14-L25) · [type check only](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/test/compile_test/test_compile_result.hpp#L99-L101) | [fix](https://github.com/boostorg/math/pull/1607) · [not released yet](versions.md#boost-stan-math-and-mlpack) · [case](boost-math-binomial.case) |
| [A shape-one gamma and an exponential with the same mean must agree in density, including the right limit at zero](boost-math-gamma.cpp) | `pdf(gamma_distribution)` · Boost.Math, C++ | 0 | 2 | [never tried it](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/test/test_gamma_dist.cpp#L93-L99) | [fix](https://github.com/boostorg/math/pull/1607) · [not released yet](versions.md#boost-stan-math-and-mlpack) · [case](boost-math-gamma.case) |
| [One draw without replacement must have the same excess kurtosis as a Bernoulli trial with the same success probability](boost-math-hypergeometric.cpp) | `kurtosis_excess(hypergeometric)` · Boost.Math, C++ | 1 | −2 | [accepted it](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/test/test_hypergeometric_dist.cpp#L474-L490) | [fix](https://github.com/boostorg/math/pull/1607) · [not released yet](versions.md#boost-stan-math-and-mlpack) · [case](boost-math-hypergeometric.case) |
| [Kurtosis must equal excess kurtosis plus three](boost-math-inverse-gaussian.cpp) | `kurtosis(inverse_gaussian)` · Boost.Math, C++ | 12 | 18 | [accepted it](https://github.com/boostorg/math/blob/cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5/test/test_inverse_gaussian.cpp#L177-L181) | [fix](https://github.com/boostorg/math/commit/faab8e6ce7d7fd47e9321fb773cd554db3c4f09f) · [not released yet](versions.md#boost-stan-math-and-mlpack) · [case](boost-math-inverse-gaussian.case) |
| [We check small noncentral t probabilities and quantile round trips to one part per million](scipy-noncentral-t.py) | `nctdtr` · scipy, Python | 5.46978e-06 | 5.4703e-06 | [accepted it](https://github.com/scipy/scipy/blob/26696e2e3c0017b311b8af5466859b81c6953520/scipy/special/tests/test_cdflib.py#L464-L496) | [fix](https://github.com/scipy/scipy/pull/21728) · [case](scipy-noncentral-t.case) |
| [For positive shape the upper Tukey lambda endpoint must equal the limit of its quantile function as probability approaches one](scipy-tukey-support.py) | `tukeylambda.support` · scipy, Python | +∞ | 2 | [accepted it](https://github.com/scipy/scipy/blob/bd239392a3dfe2463db903fb69f4de67ef16ae89/scipy/stats/tests/common_tests.py#L136-L151) | [fix](https://github.com/scipy/scipy/pull/21371) · [case](scipy-tukey-support.case) |
| [The quantile at probability one of a normal truncated to a closed interval equals its upper bound](distributions-truncated-quantile.jl) | `quantile(truncated(...))` · Distributions.jl \*, Julia | ∞ | 1 | [accepted it](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/test/truncate.jl#L94) | [fix](https://github.com/JuliaStats/Distributions.jl/pull/1727) · [case](distributions-truncated-quantile.case) |
| [The log falling factorial equals the natural log of the product of the requested number of descending integers](stan-log-falling-factorial.cpp) | `log_falling_factorial` · Stan Math \*, C++ | ln 4 | ln 24 | [accepted it](https://github.com/stan-dev/math/blob/81dfdb6df64ebfeb730c9a057f567de33e32adf7/test/unit/math/prim/scal/fun/log_falling_factorial_test.cpp#L5-L18) | [fix](https://github.com/stan-dev/math/pull/189) · [case](stan-log-falling-factorial.case) |
| [For an unbranched carbon chain, count ways to pair neighbours without overlap. Take the entropy of the proportions by pair count](rdkit-chain.py) | `AvgIpc` · RDKit †, Python | 1.40068 bits | 3.75927 bits | [never tried it](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/UnitTestGraphDescriptors_2.py#L108-L137) | [fix](https://github.com/rdkit/rdkit/pull/9657) · [case](rdkit-chain.case) |

## Tests, scores and fitted models

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Concluding equivalence requires passing both one-sided tests, so the combined p-value is the larger of the two](statsmodels-equivalence.py) | `tost_proportions_2indep` · statsmodels, Python | 1.84326e-09 | 0.5 | [never tried it](https://github.com/statsmodels/statsmodels/blob/25473b2c6cd1b88c74c2459aac9d4b337d32b453/statsmodels/stats/tests/test_proportion.py#L813-L843) | [fix](https://github.com/statsmodels/statsmodels/pull/8333) · [case](statsmodels-equivalence.case) |
| [Reversing the list of hypotheses must preserve the adjusted p-value for each hypothesis (two-stage false discovery rate)](statsmodels-fdr-order.py) | `fdrcorrection_twostage` · statsmodels, Python | 0.21 | 0.525 | [never tried it](https://github.com/statsmodels/statsmodels/blob/74bd3d6af477d396c54c82e525837156ca1a7ada/statsmodels/stats/tests/test_multi.py#L312-L327) | [fix](https://github.com/statsmodels/statsmodels/pull/8623) · [case](statsmodels-fdr-order.case) |
| [A grid search scoring a constant zero prediction must include the validation weights in the mean squared error](sklearn-grid-score.py) | `GridSearchCV.fit` · scikit-learn, Python | 0.5 | 0.75 | [never looked](https://github.com/scikit-learn/scikit-learn/blob/ec207984ee290d7ac6dee0d20ef6c5990eca06dd/sklearn/utils/estimator_checks.py#L1513-L1576) · [known limitation](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L1149-L1152) | [fix](https://github.com/scikit-learn/scikit-learn/pull/30743) · [case](sklearn-grid-score.case) |
| [Positive integer frequency weights must give the same Bayesian ridge slope as repeating each row that many times, after equally many updates](3-sklearn-bayesian-ridge.py) | `BayesianRidge` · scikit-learn, Python | 0.717949 | 0.784314 | [expected or off](https://github.com/scikit-learn/scikit-learn/blob/311bf6badd74bb69081eb90e2643f15706d3473c/sklearn/utils/estimator_checks.py#L1512-L1575) · [expected failure](https://github.com/scikit-learn/scikit-learn/blob/311bf6badd74bb69081eb90e2643f15706d3473c/sklearn/utils/_test_common/instance_generator.py#L839-L846) | [fix](https://github.com/scikit-learn/scikit-learn/pull/30644) · [case](3-sklearn-bayesian-ridge.case) |
| [Nagelkerke R squared is zero when each observed predictor value has the same response proportions](performance-nagelkerke.R) | `r2_nagelkerke` · performance \*, R | 0.9 | 0 | [never tried it](https://github.com/easystats/performance/blob/e937846d83dab997191da9c7c6fdc7b38a028f92/tests/testthat/test-r2_nagelkerke.R#L9-L18) | [fix](https://github.com/easystats/performance/pull/804) · [case](performance-nagelkerke.case) |
| [Requesting groups in reverse order must preserve the difference between the logistic regression scores for C and A](scanpy-group-scores.py) | `rank_genes_groups` · scanpy \*, Python | −1.3863 | 1.3863 | [never tried it](https://github.com/scverse/scanpy/blob/ed3b277b2f498e3cab04c9416aaddf97eec8c3e2/scanpy/tests/test_rank_genes_groups_logreg.py#L21-L26) | [fix](https://github.com/scverse/scanpy/pull/2589) · [case](scanpy-group-scores.case) |
| [At the running mean, a batch normalization layer must predict its saved shift after a binary reload](mlpack-batch-norm.cpp) | `BatchNorm::Forward` · mlpack \*, C++ | 0 | 3 | [never tried it](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3611-L3656) | [fix](https://github.com/mlpack/mlpack/pull/2999) · [releases not tested](versions.md#boost-stan-math-and-mlpack) · [case](mlpack-batch-norm.case) |
| [Cramér’s V must count only pairs in the contingency table](pingouin-cramer-missing.py) | `chi2_independence` · pingouin †, Python | 0.493865 | 0.5 | [never looked](https://github.com/raphaelvallat/pingouin/blob/87fbe65d7a6371ac18d8aa217a25cbd26f357a0b/tests/test_contingency.py#L27-L52) · [V on complete data](https://github.com/raphaelvallat/pingouin/blob/87fbe65d7a6371ac18d8aa217a25cbd26f357a0b/tests/test_contingency.py#L85-L94) | [fix](https://github.com/raphaelvallat/pingouin/pull/537) · [case](pingouin-cramer-missing.case) |

## Units, dates and coordinates

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [A speed of 1 Å/fs is 1000 Å/ps](mdanalysis-speed.py) | `units.convert` · MDAnalysis \*, Python | 0.001 Å/ps | 1000 Å/ps | [accepted it](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/testsuite/MDAnalysisTests/utils/test_units.py#L131-L144) | [fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [case](mdanalysis-speed.case) |
| [At a radius of 1 m and height of 10⁸ m, the polar angle must be about 10 nrad](astropy-polar-angle.py) | `CylindricalRepresentation.represent_as` · astropy, Python | 0 nrad | 10 nrad | [never tried it](https://github.com/astropy/astropy/blob/841824ce8f0f83ab24cb6cd801dc2689e65ae06d/astropy/coordinates/tests/test_representation.py#L1437-L1447) | [fix](https://github.com/astropy/astropy/pull/17693) · [case](astropy-polar-angle.case) |
| [Changing the unit of polar motion must leave the atmospheric refraction coefficient unchanged](astropy-refraction-units.py) | `apio` · astropy, Python | 9.69627e-10 rad | 0.0002 rad | [never tried it](https://github.com/astropy/astropy/blob/93b1abc14bc851b478561c06447ab7c8a36243fb/astropy/units/tests/test_quantity_erfa_ufuncs.py#L492-L522) | [fix](https://github.com/astropy/astropy/pull/17742) · [case](astropy-refraction-units.case) |
| [We use the requested local date for sunrise at 40° N, 80° W in UTC−05](pvlib-sunrise.py) | `sun_rise_set_transit_spa` · pvlib \*, Python | 2 January | 1 January | [accepted it](https://github.com/pvlib/pvlib-python/blob/8cc4e838298734b46067e40f00bc24ddb653e5ec/tests/test_solarposition.py#L895-L908) | [fix](https://github.com/pvlib/pvlib-python/pull/2820) · [case](pvlib-sunrise.case) |
| [The saturation vapour pressure slope agrees with the derivative of FAO 56 equation 11 within the rounding in equation 13](geocat-vapor-slope.py) | `saturation_vapor_pressure_slope` · geocat-comp \*, Python | 0.144670 kPa/°C | 0.144746 kPa/°C, 0.144740 using the rounded coefficient 4098 in FAO 56 | [accepted it](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L606-L623) · [scalar tolerance](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L625-L628) | [fix](https://github.com/NCAR/geocat-comp/pull/880) · [case](geocat-vapor-slope.case) |

## Tables, images and transforms

| What must hold (links to the test) | Function · project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Looking up prices in partitions must give the same total as looking them up together](dask-lookup-partitions.py) | `Series.map` · dask, Python | `[NaN, NaN]`, 0 cents | `[11, 2]`, 13 cents | [never looked](https://github.com/dask/dask/blob/55e016a7f19cd7b46f007b53a29c333f4209e9d9/dask/dataframe/tests/test_map.py#L12-L36) · [which check?](../reasons/trials/README.md#dask-lookup-partitions) | [fix](https://github.com/dask/dask/pull/12432) · [case](dask-lookup-partitions.case) |
| [A clipped linear stretch of normalized pixels must equal clipping the transformed intensities to the display range](astropy-linear-clip.py) | `LinearStretch` · astropy, Python | 1.5 | 1 | [never tried it](https://github.com/astropy/astropy/blob/7eae043fac61d29bda237eb5ea22fc6ee9a037b2/astropy/visualization/tests/test_stretch.py#L63-L67) | [fix](https://github.com/astropy/astropy/pull/17943) · [case](astropy-linear-clip.case) |
| [Real and complex FFTs must agree at the origin for the same ordered transforms of a real image](numpy-repeated-axis.py) | `rfftn` · numpy, Python | `4+0j` | `6-2j` | [never tried it](https://github.com/numpy/numpy/blob/e8a6d323eb5de6ca566c0b101af18da703524985/numpy/fft/tests/test_pocketfft.py#L301-L303) | [original fix](https://github.com/numpy/numpy/pull/27466) · [2.1.2 backport](https://github.com/numpy/numpy/pull/27471) · [case](numpy-repeated-axis.case) |
| [Scaling positive weights together preserves Yule distance when all four binary pairs occur](scipy-yule-weights.py) | `cdist(..., "yule")` · scipy, Python | 0 | 1 | [never tried it](https://github.com/scipy/scipy/blob/8dea1e20fc1ab941ae94e7566fc64ab4465c2bf5/scipy/spatial/tests/test_distance.py#L2171-L2181) | [fix](https://github.com/scipy/scipy/pull/23110) · [case](scipy-yule-weights.case) |
| [Parallel analysis must keep one eigenvector row per frame and one column per selected atom](mdanalysis-frames.py) | `GNMAnalysis.run` · MDAnalysis †, Python | 2 × 6 | 4 × 3 | [never looked](https://github.com/MDAnalysis/mdanalysis/blob/release-2.10.0/testsuite/MDAnalysisTests/analysis/test_gnm.py#L32-L65) | [fix](https://github.com/MDAnalysis/mdanalysis/pull/5495) · [case](mdanalysis-frames.case) |
