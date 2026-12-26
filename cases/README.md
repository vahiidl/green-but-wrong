# All cases

Each link in the second column opens one small test that needs nothing else
from this repository. Copy it to an empty folder and run the two commands at
its top. The first shows the wrong number, the second the repaired version.

"Wrong" and "Right" come from that test. "The old test" says what the
project's closest test did with the wrong number before the fix
([how we decided](../reasons/METHOD.md), [versions and full results](TESTED.md)):

- **never tried it:** the test ran no input that goes wrong.
- **accepted it:** the test compared the wrong number and passed.
- **never looked:** the test ran the input but did not compare this number.
- **expected or off:** the comparison failed as expected, or was switched off.

## First 39

| Project | What must hold (links to the test) | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| astropy | [A clipped linear stretch of normalized pixels must equal clipping the transformed intensities to the display range](astropy-linear-clip.py) | 1.5 | 1 | never tried it | [fix](https://github.com/astropy/astropy/pull/17943) · [case](astropy-linear-clip.case) |
| astropy | [Masking a pixel must give the same upper display limit as removing it](astropy-masked-limit.py) | 10 | 2 | never tried it | [fix](https://github.com/astropy/astropy/pull/17927) · [case](astropy-masked-limit.case) |
| astropy | [Converting cylindrical coordinates to spherical coordinates and back must preserve distance from the axis](astropy-polar-angle.py) | 0 nrad | 10 nrad | never tried it | [fix](https://github.com/astropy/astropy/pull/17693) · [case](astropy-polar-angle.case) |
| astropy | [Changing the unit of polar motion must leave the atmospheric refraction coefficient unchanged](astropy-refraction-units.py) | 9.69627e-10 rad | 0.0002 rad | never tried it | [fix](https://github.com/astropy/astropy/pull/17742) · [case](astropy-refraction-units.case) |
| Boost.Histogram | [Splitting the data in two and merging must give the same variance as using all of it at once](5-boost-histogram-merge.cpp) | 1.66667 | 2 | accepted it | [fix](https://github.com/boostorg/histogram/pull/311) · [case](5-boost-histogram-merge.case) |
| Boost.Histogram | [Within one period, circular and ordinary axes with the same edges must give the same coordinates](boost-histogram-circular.cpp) | 2 | 3 | never tried it | [fix](https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711) · [case](boost-histogram-circular.case) |
| Boost.Histogram | [Nonnegative integer data must land in the same bins on signed and unsigned axes with the same limits](boost-histogram-unsigned.cpp) | 3 | −1 | never tried it | [fix](https://github.com/boostorg/histogram/pull/447) · [case](boost-histogram-unsigned.case) |
| Boost.Math | [At least half the probability must lie at or below the reported binomial median](boost-math-binomial.cpp) | 0 | 1 | never tried it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-binomial.case) |
| Boost.Math | [A gamma distribution with shape one must have the same density as an exponential with the same mean](boost-math-gamma.cpp) | 0 | 2 | never tried it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-gamma.case) |
| Boost.Math | [One draw without replacement must have the same excess kurtosis as a Bernoulli trial with the same success probability](boost-math-hypergeometric.cpp) | 1 | −2 | accepted it | [fix](https://github.com/boostorg/math/pull/1607) · [case](boost-math-hypergeometric.case) |
| Boost.Math | [Kurtosis must equal excess kurtosis plus three](boost-math-inverse-gaussian.cpp) | 12 | 18 | accepted it | [fix](https://github.com/boostorg/math/commit/faab8e6ce7d7fd47e9321fb773cd554db3c4f09f) · [case](boost-math-inverse-gaussian.case) |
| Boost.Math | [Adding a constant to all observations must preserve their median absolute deviation](boost-math-mad.cpp) | 2 | 1 | never tried it | [fix](https://github.com/boostorg/math/commit/0852c16a2a23f25e284b796a9f69cf98ff86bea9) · [case](boost-math-mad.case) |
| dask | [A chunked cumulative product with an integer accumulator must agree with NumPy using that accumulator](dask-cumulative-product.py) | 3.75 | 2 | never tried it | [fix](https://github.com/dask/dask/pull/12097) · [case](dask-cumulative-product.case) |
| dask | [Looking up prices in partitions must give the same total as looking them up together](dask-lookup-partitions.py) | `[NaN, NaN]`, 0 cents | `[11, 2]`, 13 cents | never looked | [fix](https://github.com/dask/dask/pull/12432) · [case](dask-lookup-partitions.case) |
| matrixStats | [Specifying the same rows and their means must give the same variance for array and matrix storage](r-array-variance.R) | 2.5 | 1.66667 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/fdab1bc6d2957ddd30388a8818b89471bb316f1f) · [case](r-array-variance.case) |
| matrixStats | [Frequency weights must give the same sample variance as repeating each observation](r-frequency-variance.R) | 2 | 1.33333 | expected or off | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b121ae781446037d3d9bc43701c57d96584de1d0) · [case](r-frequency-variance.case) |
| matrixStats | [Selecting observations by index must give the same median absolute deviation as subsetting first](r-mad-subset.R) | 3 | 1 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d) · [case](r-mad-subset.case) |
| matrixStats | [Reversing the operands must preserve the sum of a matrix and an integer](r-mixed-addition.R) | 2 | 2.5 | never tried it | [fix](https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d) · [case](r-mixed-addition.case) |
| numpy | [The real parts of the zero-index coefficients from real and complex FFTs must agree for the same ordered transforms of a real image](numpy-repeated-axis.py) | `4+0j` | `6-2j` | never tried it | [fix](https://github.com/numpy/numpy/pull/27471) · [case](numpy-repeated-axis.case) |
| numpy | [The zeroth quantile with integer weights must equal the minimum after repeating each value by its weight](numpy-zero-weight.py) | 0 | 2 | never tried it | [fix](https://github.com/numpy/numpy/pull/27549) · [case](numpy-zero-weight.case) |
| pandas | [A value that has left the window must not affect the rolling variance](2-pandas-rolling-variance.py) | 0.329427 | 0.333333 | never tried it | [fix](https://github.com/pandas-dev/pandas/pull/63048) · [case](2-pandas-rolling-variance.case) |
| pandas | [The median duration of one group ignores missing observations](pandas-duration-median.py) | 1 s | 5 s | never tried it | [fix](https://github.com/pandas-dev/pandas/pull/57957) · [case](pandas-duration-median.case) |
| pandas | [For n + 1 equally spaced values, the first of n right-closed quantile bins contains exactly two values](pandas-quantile-bins.py) | 1 | 2 | never looked | [fix](https://github.com/pandas-dev/pandas/pull/59409) · [case](pandas-quantile-bins.case) |
| pandas | [The standard error in a complete window equals its sample standard deviation divided by the square root of its size](pandas-rolling-sem.py) | 0.707107 | 0.5 | accepted it | [fix](https://github.com/pandas-dev/pandas/pull/63181) · [case](pandas-rolling-sem.case) |
| scikit-learn | [Positive integer frequency weights must give the same Bayesian ridge slope as repeating each row that many times](3-sklearn-bayesian-ridge.py) | 0.717949 | 0.784314 | expected or off | [fix](https://github.com/scikit-learn/scikit-learn/pull/30644) · [case](3-sklearn-bayesian-ridge.case) |
| scikit-learn | [Giving every sample the same weight must equal giving no weights](4-sklearn-median-error.py) | 1 | 1.5 | expected or off | [fix](https://github.com/scikit-learn/scikit-learn/pull/30787) · [case](4-sklearn-median-error.case) |
| scikit-learn | [A grid search scoring a constant zero prediction must include the validation weights in the mean squared error](sklearn-grid-score.py) | 0.5 | 0.75 | never looked | [fix](https://github.com/scikit-learn/scikit-learn/pull/30743) · [case](sklearn-grid-score.case) |
| scikit-learn | [Adding a constant to all targets shifts each leave-one-out prediction by that constant when fitting an intercept](sklearn-ridge-scale.py) | −0.583333 | 4.66667 | never looked | [fix](https://github.com/scikit-learn/scikit-learn/pull/29842) · [case](sklearn-ridge-scale.case) |
| scipy | [Adding a common integer offset must shift the untrimmed minimum by that exact offset](scipy-integer-minimum.py) | 0 after subtracting 2⁵³ | 1 | never tried it | [fix](https://github.com/scipy/scipy/pull/22628) · [case](scipy-integer-minimum.case) |
| scipy | [Evaluating the noncentral t cumulative probability at its quantile must recover the requested probability](scipy-noncentral-t.py) | 5.46978e-06 | 5.4703e-06 | accepted it | [fix](https://github.com/scipy/scipy/pull/21728) · [case](scipy-noncentral-t.case) |
| scipy | [For positive shape the upper Tukey lambda endpoint must equal the limit of its quantile function as probability approaches one](scipy-tukey-support.py) | +∞ | 2 | accepted it | [fix](https://github.com/scipy/scipy/pull/21371) · [case](scipy-tukey-support.case) |
| scipy | [Scaling all feature weights by the same positive factor must preserve Yule distance](scipy-yule-weights.py) | 0 | 1 | never tried it | [fix](https://github.com/scipy/scipy/pull/23110) · [case](scipy-yule-weights.case) |
| Statistics.jl | [Converting exactly representable integers to double precision must preserve their mean](julia-integer-mean.jl) | −4.61169e+18 | 4.61169e+18 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/25) · [case](julia-integer-mean.case) |
| Statistics.jl | [Reshaping a sample into one column must preserve its quantiles with the same interpolation settings](julia-quantile-shape.jl) | 4 | 3 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/205) · [case](julia-quantile-shape.case) |
| Statistics.jl | [Widening signed integers must preserve the sample quantile](julia-quantile-width.jl) | −32768 | 0 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/145) · [case](julia-quantile-width.case) |
| Statistics.jl | [Listing every element of an integer range must preserve its mean](julia-range-mean.jl) | 2.30584e+18 | −6.91753e+18 | never tried it | [fix](https://github.com/JuliaStats/Statistics.jl/pull/150) · [case](julia-range-mean.case) |
| statsmodels | [Proving equivalence requires passing both one-sided tests, so the combined p-value is the larger of the two](statsmodels-equivalence.py) | 1.84326e-09 | 0.5 | never tried it | [fix](https://github.com/statsmodels/statsmodels/pull/8333) · [case](statsmodels-equivalence.case) |
| statsmodels | [Reversing the list of hypotheses must preserve the adjusted p-value for each hypothesis](statsmodels-fdr-order.py) | 0.21 | 0.525 | never tried it | [fix](https://github.com/statsmodels/statsmodels/pull/8623) · [case](statsmodels-fdr-order.case) |
| xarray | [Widening the weights' number type must not change the weighted mean](1-xarray-weighted-mean.py) | 512 | 1.99222 | never tried it | [fix](https://github.com/pydata/xarray/pull/11868) · [case](1-xarray-weighted-mean.case) |

## Eight added later

| Project | What must hold (links to the test) | Wrong | Right | The old test | |
|---|---|---:|---:|---|---|
| Distributions.jl | [The quantile at probability one of a normal truncated to a closed interval equals its upper bound](distributions-truncated-quantile.jl) | ∞ | 1 | accepted it | [fix](https://github.com/JuliaStats/Distributions.jl/pull/1727) · [case](distributions-truncated-quantile.case) |
| geocat-comp | [The saturation vapour pressure slope agrees with the derivative of FAO 56 equation 11 within the rounding in equation 13](geocat-vapor-slope.py) | 0.144670 | 0.144746 | accepted it | [fix](https://github.com/NCAR/geocat-comp/pull/880) · [case](geocat-vapor-slope.case) |
| MDAnalysis | [A constant speed covers 1000 times as much distance in a picosecond as in a femtosecond](mdanalysis-speed.py) | 0.001 Å/ps | 1000 Å/ps | accepted it | [fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [case](mdanalysis-speed.case) |
| mlpack | [At the running mean, a batch normalization layer must predict its saved shift after a binary reload](mlpack-batch-norm.cpp) | 0 | 3 | never tried it | [fix](https://github.com/mlpack/mlpack/pull/2999) · [case](mlpack-batch-norm.case) |
| performance | [Nagelkerke R squared is zero when each observed predictor value has the same response proportions](performance-nagelkerke.R) | 0.9 | 0 | never tried it | [fix](https://github.com/easystats/performance/pull/804) · [case](performance-nagelkerke.case) |
| pvlib | [The local date of sunrise equals the local date requested, whatever the hour](pvlib-sunrise.py) | 2 January | 1 January | accepted it | [fix](https://github.com/pvlib/pvlib-python/pull/2820) · [case](pvlib-sunrise.case) |
| scanpy | [With one constant unit feature, the difference between two multinomial scores equals the log ratio of their group counts](scanpy-group-scores.py) | −1.3863 | 1.3863 | never tried it | [fix](https://github.com/scverse/scanpy/pull/2589) · [case](scanpy-group-scores.case) |
| Stan Math | [The log falling factorial equals the natural log of the product of the requested number of descending integers](stan-log-falling-factorial.cpp) | ln 4 | ln 24 | accepted it | [fix](https://github.com/stan-dev/math/pull/189) · [case](stan-log-falling-factorial.case) |
