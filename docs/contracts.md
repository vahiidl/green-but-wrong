# Did the old documentation specify the result we disputed?

We checked 50 examples at [d7deb90](https://github.com/vahiidl/green-but-wrong/tree/d7deb90),
the 49 current cases and [RidgeCV, which we withdrew](candidates/after-v1.md#ridgecv-correction).
Each case name opens the old manual, docstring or source comment.
Unless marked, we found no text specifying the disputed result. Where
the manual is silent, the rule states our assumption. Check it before reuse.

| Case and affected documentation | Function | What the affected release said and how we read it |
|---|---|---|
| [1-xarray-weighted-mean](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/xarray/computation/weighted.py#L26-L52) | `weighted().mean()` | Weighted reduction. No narrow accumulator specified. |
| [2-pandas-rolling-variance](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/window/rolling.py#L2380-L2418) | `Rolling.var` | The sample variance uses the current window. The [guide warns](https://github.com/pandas-dev/pandas/blob/v2.3.3/doc/source/user_guide/window.rst#L70-L76) that earlier large values can affect precision. Both tolerances are ours. |
| [3-sklearn-bayesian-ridge](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/linear_model/_bayes.py#L223-L232) | `BayesianRidge` | Individual sample weights. Repetition is our interpretation of integer counts. |
| [4-sklearn-median-error](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/metrics/_regression.py#L844-L884) | `median_absolute_error` | Sample weights, no tie convention. Also checked [1.7.2](https://github.com/scikit-learn/scikit-learn/blob/1.7.2/sklearn/metrics/_regression.py#L862-L895). We use the midpoint for equal weights. |
| [5-boost-histogram-merge](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/include/boost/histogram/accumulators/weighted_mean.hpp#L20-L72) | `weighted_mean::operator+=` | Adds another accumulator. No exception for unequal batch means. |
| [astropy-linear-clip](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L56-L80) | `LinearStretch` | The base class promises output in [0, 1] for normalized pixels. The call describes clipping without specifying the order. |
| [astropy-masked-limit](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/interval.py#L125-L137) | `MinMaxInterval.get_limits` | Minimum and maximum. The text is silent on masks. We exclude masked pixels. |
| [astropy-polar-angle](https://github.com/astropy/astropy/blob/v7.0.0/astropy/coordinates/representation/cylindrical.py#L17-L32) | `represent_as` | Cylindrical radius is distance to the axis. No near-pole cutoff. |
| [astropy-refraction-units](https://github.com/astropy/astropy/blob/v7.0.1/astropy/units/quantity_helper/erfa.py#L322-L346) | `apio` | Astropy has a unit adapter here. [ERFA](https://github.com/liberfa/erfa/blob/v2.0.1/src/apio.c#L19-L26) specifies separate angles in radians. |
| [boost-histogram-circular](https://github.com/boostorg/histogram/blob/5f7828d24c5e0e4b8dd7333c7f343122939d5793/include/boost/histogram/axis/variable.hpp#L208-L218) | `variable::value` | Accepts fractional indices. No separate interpolation rule within one circular period. |
| [boost-histogram-unsigned](https://github.com/boostorg/histogram/blob/f9017f94684583eeef80eb230768c932a8a6e76c/include/boost/histogram/axis/integer.hpp#L32-L43) | `integer::index` | Unit steps for integer inputs. No exclusion for unsigned values below the first bin. |
| [boost-math-binomial](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/binomial.qbk#L81-L95) | `median` | Binomial docs flag discrete quantile rounding. No rule to take the floor of the mean for the median. |
| [boost-math-gamma](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/gamma.qbk#L44-L58) | `pdf` | Shape and scale define the density. We use its right limit at zero. |
| [boost-math-hypergeometric](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/hypergeometric.qbk#L242-L260) | `kurtosis_excess` | For one draw with two successes in four, the printed formula gives **kurtosis** 1. Subtract 3 for excess kurtosis −2. |
| [boost-math-inverse-gaussian](https://github.com/boostorg/math/blob/cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5/doc/distributions/inverse_gaussian.qbk#L147-L154) | `kurtosis` | **Yes.** The table gives 12μ/λ and excess 15μ/λ. At unit parameters it repeats the error. See below. |
| [boost-math-mad](https://github.com/boostorg/math/blob/7ce0570e4475669dffa33b8e147265af72c65fe4/doc/statistics/univariate_statistics.qbk#L312-L330) | `median_absolute_deviation` | Centers on the median by default. |
| [dask-cumulative-product](https://github.com/dask/dask/blob/2025.9.2/dask/array/reductions.py#L1301-L1314) | `cumprod` | Inherits [NumPy’s accumulator dtype](https://github.com/numpy/numpy/blob/v2.2.6/numpy/_core/fromnumeric.py#L3465-L3470). Both methods are listed. |
| [dask-lookup-partitions](https://github.com/dask/dask/blob/2026.3.0/dask/dataframe/dask_expr/_collection.py#L4233-L4245) | `Series.map` | Inherits [pandas mapping by value](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/series.py#L4645-L4655). No partition restriction stated there. |
| [distributions-truncated-quantile](https://github.com/JuliaStats/Distributions.jl/blob/v0.25.95/src/truncate.jl#L1-L18) | `quantile` | Truncation includes the upper endpoint. No infinite upper quantile specified. |
| [fortran-logspace](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/doc/specs/stdlib_math.md#L186-L237) | `logspace` | Logarithmic spacing and real output with a real base, even for integer endpoints. |
| [geocat-vapor-slope](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/geocat/comp/meteorology.py#L1094-L1126) | `saturation_vapor_pressure_slope` | FAO 56 equation 13 with Fahrenheit input. Its example uses other temperatures. |
| [julia-integer-mean](https://github.com/JuliaStats/Statistics.jl/blob/542f57eabb869099880fdb925c83617199d21bc7/src/Statistics.jl#L20-L30) | `mean` | The docstring does not specify overflow. The [first reply](https://github.com/JuliaStats/Statistics.jl/issues/22#issuecomment-586975060) called it expected. [Triage](https://github.com/JuliaStats/Statistics.jl/issues/22#issuecomment-601357306) decided it should not overflow. |
| [julia-quantile-shape](https://github.com/JuliaStats/Statistics.jl/blob/ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d/src/Statistics.jl#L927-L946) | `quantile!` | The formula is for vectors. The [array method](https://github.com/JuliaStats/Statistics.jl/blob/ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d/src/Statistics.jl#L1014-L1016) accepts both parameters. We assume reshaping preserves them. |
| [julia-quantile-width](https://github.com/JuliaStats/Statistics.jl/blob/bb7063d77a47e3fdc782d33b586d02c12908791e/src/Statistics.jl#L1031-L1045) | `quantile` | Interpolation by rank. No narrow integer subtraction specified. |
| [julia-range-mean](https://github.com/JuliaStats/Statistics.jl/blob/a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9/src/Statistics.jl#L20-L30) | `mean` | All elements count, including ranges. |
| [mdanalysis-frames](https://github.com/MDAnalysis/mdanalysis/blob/release-2.10.0/package/MDAnalysis/analysis/gnm.py#L229-L237) | `GNMAnalysis` | Lists times, eigenvalues and eigenvectors. No parallel shape specified. We compare to serial rows. |
| [mdanalysis-speed](https://github.com/MDAnalysis/mdanalysis/blob/release-2.9.0/package/MDAnalysis/units.py#L294-L310) | `units.convert` | **Conflicting table.** The old factor for Å/fs was 1,000 per Å/ps. This reverses the unit conversion. |
| [mlpack-batch-norm](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/batch_norm.hpp#L21-L30) | `BatchNorm` | Inference uses training moments and learned shifts. No reset after serialization. |
| [numpy-repeated-axis](https://github.com/numpy/numpy/blob/v2.1.1/numpy/fft/_pocketfft.py#L1321-L1356) | `rfftn` | Transforms the listed axes. Our test uses repeated axes, whose order here is implicit. |
| [numpy-zero-weight](https://github.com/numpy/numpy/blob/v2.1.2/numpy/lib/_function_base_impl.py#L4414-L4438) | `quantile` | Weighted CDF. Coverage alone does not choose a unique answer at zero. We use integer replication. |
| [pandas-duration-median](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/groupby/groupby.py#L2467-L2486) | `GroupBy.median` | Explicitly excludes missing values. |
| [pandas-quantile-bins](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/reshape/tile.py#L279-L300) | `qcut` | Bins by sample quantiles. No rounding down of a cut at an observation specified. |
| [pandas-rolling-sem](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/window/rolling.py#L2461-L2494) | `Rolling.sem` | **Yes.** The example prints 0.707107 for 0 and 1. See below. |
| [performance-nagelkerke](https://github.com/cran/performance/blob/538ce30636a5b2377510782fdff9d364448ca449/man/r2_nagelkerke.Rd#L5-L24) | `r2_nagelkerke` | Includes cumulative link models. No extra observations for dropped rows. |
| [pvlib-sunrise](https://github.com/pvlib/pvlib-python/blob/v0.15.2/pvlib/solarposition.py#L393-L410) | `sun_rise_set_transit_spa` | Localized times required. No instruction to use the next UTC date. |
| [r-array-variance](https://github.com/HenrikBengtsson/matrixStats/blob/1855ccdbcda625bdeaca1e6512fc3738941f67fc/R/rowVars.R#L5-L24) | `rowVars` | Allows supplied means and explicit dimensions for non-matrices. |
| [r-frequency-variance](https://github.com/HenrikBengtsson/matrixStats/blob/d4bbd78689dd0ad2b30faf559a06c996e6971f7a/R/weightedVar.R#L21-L52) | `weightedVar` | Weights are not defined as frequencies. This case assumes counts, not reliability weights. |
| [r-mad-subset](https://github.com/HenrikBengtsson/matrixStats/blob/9e3c8acdd055454d7bbae337bfc462ad0b3a3e7f/R/weightedMad.R#L1-L37) | `weightedMad` | Inherits subset parameters and takes a scale factor. No different center for an index selection. |
| [r-mixed-addition](https://github.com/HenrikBengtsson/matrixStats/blob/e93156780b17468b6aa63b91cd61f7869984c830/R/x_OP_y.R#L17-L26) | `x_OP_y` | Commuting reverses operands. No conversion to integer specified. |
| [rdkit-chain](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/GraphDescriptors.py#L138-L146) | `AvgIpc` | Information in the polynomial coefficients. No different definition for long chains. |
| [scanpy-group-scores](https://github.com/scverse/scanpy/blob/1.9.3/scanpy/tools/_rank_genes_groups.py#L490-L506) | `rank_genes_groups` | Scores indexed by group. The generic description says z-scores, but the [logistic branch](https://github.com/scverse/scanpy/blob/1.9.3/scanpy/tools/_rank_genes_groups.py#L332-L352) uses coefficients. Neither permits exchanging groups. |
| [scipy-integer-minimum](https://github.com/scipy/scipy/blob/v1.15.3/scipy/stats/_stats_py.py#L725-L751) | `tmin` | Minimum of untrimmed values. No integer rounding specified. |
| [scipy-noncentral-t](https://github.com/scipy/scipy/blob/v1.14.1/scipy/special/_add_newdocs.py#L8892-L8909) | `nctdtr` | Noncentral t CDF. The parameters lie within the published range. |
| [scipy-tukey-support](https://github.com/scipy/scipy/blob/v1.14.1/scipy/stats/_continuous_distns.py#L10482-L10501) | `tukeylambda.support` | The uniform example gives finite endpoints. No positive-shape rule giving infinity. |
| [scipy-yule-weights](https://github.com/scipy/scipy/blob/v1.15.3/scipy/spatial/distance.py#L1394-L1420) | `cdist(yule)` | Weighted dissimilarity uses cross-counts. No requirement for whole weights. |
| [sklearn-grid-score](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/model_selection/_search.py#L891-L919) | `GridSearchCV.fit` | Parameters go to the scorer as well as the estimator. Sample weights split with the data. The [RidgeCV test marker](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L1149-L1152) already noted missing weights. The test passed because it compared predictions, not scores. |
| [sklearn-ridge-scale](https://github.com/scikit-learn/scikit-learn/blob/1.5.2/sklearn/linear_model/_ridge.py#L2577-L2602) | `RidgeCV` | **Yes.** Standardized stored predictions. [Removed](candidates/after-v1.md#ridgecv-correction). |
| [stan-log-falling-factorial](https://github.com/stan-dev/math/blob/81dfdb6df64ebfeb730c9a057f567de33e32adf7/stan/math/prim/scal/fun/log_falling_factorial.hpp#L9-L19) | `log_falling_factorial` | Log of the falling factorial. No alternative product definition. |
| [statsmodels-equivalence](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/proportion.py#L1787-L1797) | `tost_proportions_2indep` | Explicit maximum of the two one-sided p-values. |
| [statsmodels-fdr-order](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/multitest.py#L359-L395) | `fdrcorrection_twostage` | Adjusted values for each hypothesis. No separate output ordering for early returns. |

A published example can share a calculation error. pandas printed the sample
deviation for two readings as their standard error. The [calculation](../cases/pandas-rolling-sem.py#L15-L19)
shows why the latter is smaller. Boost’s two formulas contradict the definition
of excess kurtosis. Its [fourth moment](../cases/boost-math-inverse-gaussian.cpp#L15-L21)
gives 18, and 18 − 3 gives the documented excess of 15. MDAnalysis published
a reversed [conversion factor](https://github.com/MDAnalysis/mdanalysis/blob/release-2.9.0/package/MDAnalysis/units.py#L55-L68).
One picosecond still contains 1,000 femtoseconds.

These are errors in the stated quantities. RidgeCV explicitly returned a
different quantity from the one our original rule assumed.
