# All cases

Each link in the first column opens one small test that needs nothing else
from this repository. Copy it to an empty folder and run the two commands at
its top. The first fails and prints the wrong number. The second passes.

Each rule is short here. The `scope` line in the `.case` file says for which inputs and
settings it holds. Every scope also assumes ordinary sizes: in the repaired version's calculation all squares,
products, sums and quotients stay well inside the range of their number type.

"Wrong" and "Right" come from that test, rounded to at most six digits. How to work
out the right number by hand is in the test. "The old test" says what the
project's closest test did with the wrong number before the fix
([how we decided](../reasons/METHOD.md), versions and full results of the [first 39](TESTED.md) and the
[eight later ones](../docs/candidates/new-cases.md)):

- **never tried it:** the test ran no input that goes wrong.
- **accepted it:** the test compared the wrong number and passed.
- **never looked:** the test ran the input but did not compare this number.
- **expected or off:** the comparison failed as expected, or was switched off.

A star marks the eight cases [added after the first 39](../README.md#what-this-does-not-show)
in v1.0. A dagger (†) marks [cases added since v1.0](../docs/candidates/after-v1.md).

## Means and sums

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Widening the weights' number type must not change the weighted mean](1-xarray-weighted-mean.py) | xarray, Python | 512 | 1.99222 | never tried it | [fix](https://github.com/pydata/xarray/pull/11868) · [case](1-xarray-weighted-mean.case) |
| [Converting exactly representable integers to double precision must preserve their mean](julia-integer-mean.jl) | Statistics.jl, Julia | −4.61169e+18 | 4.61169e+18 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/25) · [case](julia-integer-mean.case) |
| [Listing every element of an integer range must preserve its mean](julia-range-mean.jl) | Statistics.jl, Julia | 2.30584e+18 | −6.91753e+18 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/150) · [case](julia-range-mean.case) |
| [Reversing the operands must preserve the sum of a matrix and an integer](r-mixed-addition.R) | matrixStats, R | 2 | 2.5 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d) · [case](r-mixed-addition.case) |
| [A chunked cumulative product with an integer accumulator must agree with NumPy using that accumulator](dask-cumulative-product.py) | dask, Python | 3.75 | 2 | never tried it | [fix](https://github.com/dask/dask/pull/12097) · [case](dask-cumulative-product.case) |
| [Three logarithmically spaced points must have the geometric mean in the middle](fortran-logspace.f90) | stdlib †, Fortran | 1 | 2 | never tried it | [fix](https://github.com/fortran-lang/stdlib/pull/1129) · [case](fortran-logspace.case) |

## Variance, standard error and spread

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [One earlier value that has left the window must not affect the rolling variance](2-pandas-rolling-variance.py) | pandas, Python | 0.329427 | 0.333333 | never tried it | [fix](https://github.com/pandas-dev/pandas/pull/63048) · [case](2-pandas-rolling-variance.case) |
| [The standard error in a complete window equals its sample standard deviation divided by the square root of its size](pandas-rolling-sem.py) | pandas, Python | 0.707107 | 0.5 | accepted it | [fix](https://github.com/pandas-dev/pandas/pull/63181) · [case](pandas-rolling-sem.case) |
| [Splitting the data in two and merging must give the same variance as using all of it at once](5-boost-histogram-merge.cpp) | Boost.Histogram, C++ | 1.66667 | 2 | accepted it | [fix](https://github.com/boostorg/histogram/pull/311) · [case](5-boost-histogram-merge.case) |
| [Specifying the same rows and their means must give the same variance for array and matrix storage](r-array-variance.R) | matrixStats, R | 2.5 | 1.66667 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/fdab1bc6d2957ddd30388a8818b89471bb316f1f) · [case](r-array-variance.case) |
| [Frequency weights must give the same sample variance as repeating each observation](r-frequency-variance.R) | matrixStats, R | 2 | 1.33333 | expected or off | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b121ae781446037d3d9bc43701c57d96584de1d0) · [case](r-frequency-variance.case) |
| [Adding a constant to all observations must preserve their median absolute deviation](boost-math-mad.cpp) | Boost.Math, C++ | 2 | 1 | never tried it | [fix](https://github.com/boostorg/math/commit/0852c16a2a23f25e284b796a9f69cf98ff86bea9) · [case](boost-math-mad.case) |
| [Selecting observations by index must give the same median absolute deviation as subsetting first](r-mad-subset.R) | matrixStats, R | 3 | 1 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d) · [case](r-mad-subset.case) |

## Medians, quantiles and extremes

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [The zeroth quantile with integer weights must equal the minimum after repeating each value by its weight](numpy-zero-weight.py) | numpy, Python | 0 | 2 | never tried it | [fix](https://github.com/numpy/numpy/pull/27549) · [case](numpy-zero-weight.case) |
| [Giving every sample the same positive whole weight must give the same median error as giving no weights, with the midpoint of the two middle errors](4-sklearn-median-error.py) | scikit-learn, Python | 1 | 1.5 | expected or off | [fix](https://github.com/scikit-learn/scikit-learn/pull/30787) · [case](4-sklearn-median-error.case) |
| [The midpoint median duration of one group ignores missing observations, if the midpoint is a whole second](pandas-duration-median.py) | pandas, Python | 1 s | 5 s | never tried it | [fix](https://github.com/pandas-dev/pandas/pull/57957) · [case](pandas-duration-median.case) |
| [Reshaping a sample into one column must preserve its quantiles with the same interpolation settings](julia-quantile-shape.jl) | Statistics.jl, Julia | 4 | 3 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/205) · [case](julia-quantile-shape.case) |
| [Widening signed integers must preserve the sample quantile](julia-quantile-width.jl) | Statistics.jl, Julia | −32768 | 0 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/145) · [case](julia-quantile-width.case) |
| [Adding a common integer offset must shift the untrimmed minimum by that exact offset](scipy-integer-minimum.py) | scipy, Python | 0 after subtracting 2⁵³ | 1 | never tried it | [fix](https://github.com/scipy/scipy/pull/22628) · [case](scipy-integer-minimum.case) |
| [Masking a pixel must give the same upper display limit as removing it](astropy-masked-limit.py) | astropy, Python | 10 | 2 | never tried it | [fix](https://github.com/astropy/astropy/pull/17927) · [case](astropy-masked-limit.case) |

## Counting into bins

These are about quantile bins, circular axes and unsigned integers. None is about a
decimal bin width or a value on the last edge.

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [For n + 1 equally spaced values, the first of n right-closed quantile bins contains exactly two values](pandas-quantile-bins.py) | pandas, Python | 1 | 2 | never looked | [fix](https://github.com/pandas-dev/pandas/pull/59409) · [case](pandas-quantile-bins.case) |
| [Within one period, circular and ordinary axes with the same edges must give the same coordinates](boost-histogram-circular.cpp) | Boost.Histogram, C++ | 2 | 3 | never tried it | [fix](https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711) · [case](boost-histogram-circular.case) |
| [Nonnegative integer data must land in the same bins on signed and unsigned axes with the same limits](boost-histogram-unsigned.cpp) | Boost.Histogram, C++ | 3 | −1 | never tried it | [fix](https://github.com/boostorg/histogram/pull/447) · [case](boost-histogram-unsigned.case) |

## Probability distributions

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [At least half the probability must lie at or below the reported binomial median](boost-math-binomial.cpp) | Boost.Math, C++ | 0 | 1 | never tried it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-binomial.case) |
| [A gamma distribution with shape one must have the same density as an exponential with the same mean](boost-math-gamma.cpp) | Boost.Math, C++ | 0 | 2 | never tried it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-gamma.case) |
| [One draw without replacement must have the same excess kurtosis as a Bernoulli trial with the same success probability](boost-math-hypergeometric.cpp) | Boost.Math, C++ | 1 | −2 | accepted it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-hypergeometric.case) |
| [Kurtosis must equal excess kurtosis plus three](boost-math-inverse-gaussian.cpp) | Boost.Math, C++ | 12 | 18 | accepted it | [fix](https://github.com/boostorg/math/commit/faab8e6ce7d7fd47e9321fb773cd554db3c4f09f) · [case](boost-math-inverse-gaussian.case) |
| [Evaluating the noncentral t cumulative probability at its quantile must recover the requested probability](scipy-noncentral-t.py) | scipy, Python | 5.46978e-06 | 5.4703e-06 | accepted it | [fix](https://github.com/scipy/scipy/pull/21728) · [case](scipy-noncentral-t.case) |
| [For positive shape the upper Tukey lambda endpoint must equal the limit of its quantile function as probability approaches one](scipy-tukey-support.py) | scipy, Python | +∞ | 2 | accepted it | [fix](https://github.com/scipy/scipy/pull/21371) · [case](scipy-tukey-support.case) |
| [The quantile at probability one of a normal truncated to a closed interval equals its upper bound](distributions-truncated-quantile.jl) | Distributions.jl \*, Julia | ∞ | 1 | accepted it | [fix](https://github.com/JuliaStats/Distributions.jl/pull/1727) · [case](distributions-truncated-quantile.case) |
| [The log falling factorial equals the natural log of the product of the requested number of descending integers](stan-log-falling-factorial.cpp) | Stan Math \*, C++ | ln 4 | ln 24 | accepted it | [fix](https://github.com/stan-dev/math/pull/189) · [case](stan-log-falling-factorial.case) |
| [Average information content of a carbon chain equals the entropy of its path counts](rdkit-chain.py) | RDKit †, Python | 1.40068 bits | 3.75927 bits | never tried it | [fix](https://github.com/rdkit/rdkit/pull/9657) · [case](rdkit-chain.case) |

## Tests, scores and fitted models

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Concluding equivalence requires passing both one-sided tests, so the combined p-value is the larger of the two](statsmodels-equivalence.py) | statsmodels, Python | 1.84326e-09 | 0.5 | never tried it | [fix](https://github.com/statsmodels/statsmodels/pull/8333) · [case](statsmodels-equivalence.case) |
| [Reversing the list of hypotheses must preserve the adjusted p-value for each hypothesis (two-stage false discovery rate)](statsmodels-fdr-order.py) | statsmodels, Python | 0.21 | 0.525 | never tried it | [fix](https://github.com/statsmodels/statsmodels/pull/8623) · [case](statsmodels-fdr-order.case) |
| [A grid search scoring a constant zero prediction must include the validation weights in the mean squared error](sklearn-grid-score.py) | scikit-learn, Python | 0.5 | 0.75 | never looked | [fix](https://github.com/scikit-learn/scikit-learn/pull/30743) · [case](sklearn-grid-score.case) |
| [Positive integer frequency weights must give the same Bayesian ridge slope as repeating each row that many times, after equally many updates](3-sklearn-bayesian-ridge.py) | scikit-learn, Python | 0.717949 | 0.784314 | expected or off | [fix](https://github.com/scikit-learn/scikit-learn/pull/30644) · [case](3-sklearn-bayesian-ridge.case) |
| [Adding a constant to all targets shifts each leave-one-out prediction, stored in target units, by that constant when fitting an intercept](sklearn-ridge-scale.py) | scikit-learn, Python | −0.583333 | 4.66667 | never looked | [fix](https://github.com/scikit-learn/scikit-learn/pull/29842) · [case](sklearn-ridge-scale.case) |
| [Nagelkerke R squared is zero when each observed predictor value has the same response proportions](performance-nagelkerke.R) | performance \*, R | 0.9 | 0 | never tried it | [fix](https://github.com/easystats/performance/pull/804) · [case](performance-nagelkerke.case) |
| [With one constant unit feature, no intercept and no penalty, the difference between two multinomial scores equals the log ratio of their group counts](scanpy-group-scores.py) | scanpy \*, Python | −1.3863 | 1.3863 | never tried it | [fix](https://github.com/scverse/scanpy/pull/2589) · [case](scanpy-group-scores.case) |
| [At the running mean, a batch normalization layer must predict its saved shift after a binary reload](mlpack-batch-norm.cpp) | mlpack \*, C++ | 0 | 3 | never tried it | [fix](https://github.com/mlpack/mlpack/pull/2999) · [case](mlpack-batch-norm.case) |

## Units, dates and coordinates

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [A constant speed covers 1000 times as much distance in a picosecond as in a femtosecond](mdanalysis-speed.py) | MDAnalysis \*, Python | 0.001 Å/ps | 1000 Å/ps | accepted it | [fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [case](mdanalysis-speed.case) |
| [Converting cylindrical coordinates to spherical coordinates and back must preserve distance from the axis](astropy-polar-angle.py) | astropy, Python | 0 nrad | 10 nrad | never tried it | [fix](https://github.com/astropy/astropy/pull/17693) · [case](astropy-polar-angle.case) |
| [Changing the unit of polar motion must leave the atmospheric refraction coefficient unchanged](astropy-refraction-units.py) | astropy, Python | 9.69627e-10 rad | 0.0002 rad | never tried it | [fix](https://github.com/astropy/astropy/pull/17742) · [case](astropy-refraction-units.case) |
| [The local date of sunrise equals the local date requested at every hour of a day with a fixed UTC offset](pvlib-sunrise.py) | pvlib \*, Python | 2 January | 1 January | accepted it | [fix](https://github.com/pvlib/pvlib-python/pull/2820) · [case](pvlib-sunrise.case) |
| [The saturation vapour pressure slope agrees with the derivative of FAO 56 equation 11 within the rounding in equation 13](geocat-vapor-slope.py) | geocat-comp \*, Python | 0.144670 kPa/°C | 0.144746 kPa/°C, 0.144740 as rounded in FAO 56 | accepted it | [fix](https://github.com/NCAR/geocat-comp/pull/880) · [case](geocat-vapor-slope.case) |

## Tables, images and transforms

| What must hold (links to the test) | Project | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| [Looking up prices in partitions must give the same total as looking them up together](dask-lookup-partitions.py) | dask, Python | `[NaN, NaN]`, 0 cents | `[11, 2]`, 13 cents | never looked | [fix](https://github.com/dask/dask/pull/12432) · [case](dask-lookup-partitions.case) |
| [A clipped linear stretch of normalized pixels must equal clipping the transformed intensities to the display range](astropy-linear-clip.py) | astropy, Python | 1.5 | 1 | never tried it | [fix](https://github.com/astropy/astropy/pull/17943) · [case](astropy-linear-clip.case) |
| [The real parts of the zero-index coefficients from real and complex FFTs must agree for the same ordered transforms of a real image](numpy-repeated-axis.py) | numpy, Python | `4+0j` | `6-2j` | never tried it | [fix](https://github.com/numpy/numpy/pull/27471) · [case](numpy-repeated-axis.case) |
| [Scaling all feature weights by the same positive factor must preserve Yule distance](scipy-yule-weights.py) | scipy, Python | 0 | 1 | never tried it | [fix](https://github.com/scipy/scipy/pull/23110) · [case](scipy-yule-weights.case) |
| [Parallel analysis must keep one eigenvector row per frame and one column per selected atom](mdanalysis-frames.py) | MDAnalysis †, Python | 2 × 6 | 4 × 3 | never looked | [fix](https://github.com/MDAnalysis/mdanalysis/pull/5495) · [case](mdanalysis-frames.case) |
