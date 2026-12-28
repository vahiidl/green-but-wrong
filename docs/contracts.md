# Did the old documentation specify the result we disputed?

This table compares [49 cases](../cases/README.md) with the documentation
available at the time. AI agents checked each project's sources and any
discussion they could find. The third column records objections alongside
our reading. **Conflict** and **Conflicting table** flag contradictions.
**Old value** marks an example that prints the wrong answer.

For instance, the [pandas manual](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/window/rolling.py#L2461-L2494)
gave 0.707107 as the rolling standard error for 0 and 1. That is the
sample standard deviation. For independent readings from the same
distribution, [dividing by √2](../cases/pandas-rolling-sem.py#L15-L19) gives 0.5.

Some objections turn on an assumption the manual leaves open. Look for
`weightedVar` in matrixStats (do weights count observations?) or
[pvlib sunrise](candidates/new-cases.md#pvlib-sunrise) (local day or UTC?).
The last column shows our corrections. “None” means we made no change.

## How we checked

Two other AI readers [worked out the answers](calculations/README.md)
from the inputs and definitions without seeing our values. That checks
the arithmetic under the stated assumptions. A manual can still leave
the assumptions open.

The [original check](https://github.com/vahiidl/green-but-wrong/tree/d7deb90) covered 50 examples. We
[withdrew RidgeCV](candidates/after-v1.md#ridgecv-correction) because its
[manual](https://github.com/scikit-learn/scikit-learn/blob/1.5.2/sklearn/linear_model/_ridge.py#L2577-L2602)
specified standardized predictions.

On 28 December 2026 the agents checked the remaining cases in two groups
of 12 and 37. No old test changed category. Two readers split the 37,
taking 21 each. Their lists overlapped on five cases, one per language.
Neither knew which cases overlapped. On three they agreed on all five questions. For Boost gamma and
R frequency variance, they differed only on whether we fairly described
the project's position. We added context. On all five cases they agreed
on the rule, the independent calculation, the old test and whether the
author of the fix would likely agree. That last answer is an inference.
We asked no authors. We published the joint findings only.

Each case links to the old manual, docstring or source comment. For
two matrixStats cases we found only the commits, [one for subsetting](https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d)
and [one for addition](https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d),
with no separate reports.

| Case and old documentation | Function | What the old text says and how we read it | Correction on 28 December 2026 |
|---|---|---|---|
| [1-xarray-weighted-mean](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/xarray/computation/weighted.py#L26-L52) | `weighted().mean()` | The [guide](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/doc/user-guide/computation.md?plain=1#L425-L437) divides the weighted sum by the sum of weights. | Named the counts and linked the formula. |
| [2-pandas-rolling-variance](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/window/rolling.py#L2380-L2418) | `Rolling.var` | The sample variance uses the current window. The [guide warns](https://github.com/pandas-dev/pandas/blob/v2.3.3/doc/source/user_guide/window.rst#L70-L76) that earlier large values can affect precision. Both tolerances are ours. | Added the precision warning. |
| [3-sklearn-bayesian-ridge](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/linear_model/_bayes.py#L223-L232) | `BayesianRidge` | The [glossary](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/doc/glossary.rst#L1855-L1875) suggests repeating rows for integer weights but questions whether this holds universally. | Linked the expected failure for predictions. Our example checks the slope. |
| [4-sklearn-median-error](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/metrics/_regression.py#L844-L884) | `median_absolute_error` | Sample weights, no tie convention. Also checked [1.7.2](https://github.com/scikit-learn/scikit-learn/blob/1.7.2/sklearn/metrics/_regression.py#L862-L895). We use the midpoint for equal weights. [One contributor questioned the practical impact](https://github.com/scikit-learn/scikit-learn/issues/17370#issuecomment-2414681612) of choosing another median. | Linked the exclusion and stated the tie rule. |
| [5-boost-histogram-merge](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/include/boost/histogram/accumulators/weighted_mean.hpp#L20-L72) | `weighted_mean::operator+=` | Adds another accumulator. No exception for unequal batch means. | Qualified the [old variance](../reasons/trials/README.md). One summary has impossible weights. |
| [astropy-linear-clip](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L56-L80) | `LinearStretch` | The base class promises output in [0, 1] for normalized pixels. The call describes clipping without specifying the order. | Identified the base class as the source. |
| [astropy-masked-limit](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/interval.py#L125-L137) | `MinMaxInterval.get_limits` | Minimum and maximum. The text is silent on masks. We exclude masked pixels. | Specified the NumPy mask. |
| [astropy-polar-angle](https://github.com/astropy/astropy/blob/v7.0.0/astropy/coordinates/representation/cylindrical.py#L17-L32) | `represent_as` | Cylindrical radius is distance to the axis. No near-pole cutoff. | Matched the angle to its input distances. |
| [astropy-refraction-units](https://github.com/astropy/astropy/blob/v7.0.1/astropy/units/quantity_helper/erfa.py#L322-L346) | `apio` | Astropy has a unit adapter here. [ERFA](https://github.com/liberfa/erfa/blob/v2.0.1/src/apio.c#L19-L26) specifies separate angles in radians. | Distinguished an expected failure from unexpected ones. |
| [boost-histogram-circular](https://github.com/boostorg/histogram/blob/5f7828d24c5e0e4b8dd7333c7f343122939d5793/include/boost/histogram/axis/variable.hpp#L208-L218) | `variable::value` | Accepts fractional indices. No separate interpolation rule within one circular period. | None. |
| [boost-histogram-unsigned](https://github.com/boostorg/histogram/blob/f9017f94684583eeef80eb230768c932a8a6e76c/include/boost/histogram/axis/integer.hpp#L32-L43) | `integer::index` | The [axis specification](https://github.com/boostorg/histogram/blob/f9017f94684583eeef80eb230768c932a8a6e76c/doc/concepts/Axis.qbk#L35-L38) assigns −1 below the first bin. | Linked the axis rule. |
| [boost-math-binomial](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/binomial.qbk#L81-L95) | `median` | Binomial docs flag discrete quantile rounding. No rule to take the floor of the mean for the median. | Linked the compile check. It checks types only. |
| [boost-math-gamma](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/gamma.qbk#L102-L122) | `pdf` | **Conflict.** At zero with shape one, the formula gives the right limit 1/scale. The [support comment](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/include/boost/math/distributions/gamma.hpp#L121-L128) implies zero. | Stated the endpoint convention and the conflict. |
| [boost-math-hypergeometric](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/doc/distributions/hypergeometric.qbk#L242-L260) | `kurtosis_excess` | For one draw with two successes in four, the printed formula gives **kurtosis** 1. Subtract 3 for excess kurtosis −2. | Distinguished kurtosis from excess. |
| [boost-math-inverse-gaussian](https://github.com/boostorg/math/blob/cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5/doc/distributions/inverse_gaussian.qbk#L147-L154) | `kurtosis` | **Conflict.** The table gives 12μ/λ, the code 15μ/λ − 3. Both give 12 at unit parameters. The [general definition](https://github.com/boostorg/math/blob/cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5/doc/distributions/non_members.qbk#L297-L322) gives 15μ/λ + 3. | Linked the report and separated the two wrong formulas. |
| [boost-math-mad](https://github.com/boostorg/math/blob/7ce0570e4475669dffa33b8e147265af72c65fe4/doc/statistics/univariate_statistics.qbk#L312-L330) | `median_absolute_deviation` | The default center moves with the sample median. A fixed center need not. | Specified which center shifts. |
| [dask-cumulative-product](https://github.com/dask/dask/blob/2025.9.2/dask/array/reductions.py#L1301-L1314) | `cumprod` | Inherits [NumPy’s accumulator dtype](https://github.com/numpy/numpy/blob/v2.2.6/numpy/_core/fromnumeric.py#L3465-L3470). Both methods are listed. | Named the sequential method. |
| [dask-lookup-partitions](https://github.com/dask/dask/blob/2026.3.0/dask/dataframe/dask_expr/_collection.py#L4233-L4245) | `Series.map` | Inherits [pandas mapping by value](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/series.py#L4645-L4655). No partition restriction stated there. | The name check stopped the comparison. pandas summed the missing values. |
| [distributions-truncated-quantile](https://github.com/JuliaStats/Distributions.jl/blob/v0.25.95/src/truncate.jl#L1-L18) | `quantile` | Truncation includes the upper endpoint. No infinite upper quantile specified. | None. |
| [fortran-logspace](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/doc/specs/stdlib_math.md?plain=1#L186-L237) | `logspace` | Logarithmic spacing and real output with a real base, even for integer endpoints. | The old integer endpoints used a complex base. |
| [geocat-vapor-slope](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/geocat/comp/meteorology.py#L1094-L1126) | `saturation_vapor_pressure_slope` | **Conflict.** Cites FAO 56 equation 13 (4098), but all three printed examples use 4096. | Flagged the example and linked both old tests. |
| [julia-integer-mean](https://github.com/JuliaStats/Statistics.jl/blob/542f57eabb869099880fdb925c83617199d21bc7/src/Statistics.jl#L20-L30) | `mean` | The docstring does not specify overflow. The [first reply](https://github.com/JuliaStats/Statistics.jl/issues/22#issuecomment-586975060) called it expected. [Triage](https://github.com/JuliaStats/Statistics.jl/issues/22#issuecomment-601357306) decided it should not overflow. | Linked the reversal in triage. |
| [julia-quantile-shape](https://github.com/JuliaStats/Statistics.jl/blob/ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d/src/Statistics.jl#L927-L946) | `quantile!` | The formula is for vectors. The [array method](https://github.com/JuliaStats/Statistics.jl/blob/ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d/src/Statistics.jl#L1014-L1016) accepts both parameters. We assume reshaping preserves them. | None. |
| [julia-quantile-width](https://github.com/JuliaStats/Statistics.jl/blob/bb7063d77a47e3fdc782d33b586d02c12908791e/src/Statistics.jl#L1031-L1045) | `quantile` | Interpolation by rank. No narrow integer subtraction specified. | None. |
| [julia-range-mean](https://github.com/JuliaStats/Statistics.jl/blob/a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9/src/Statistics.jl#L20-L30) | `mean` | All elements count. An [overflow check](https://github.com/JuliaStats/Statistics.jl/blob/a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9/test/runtests.jl#L157-L162) covers other collections but omits ranges. | Added earlier reports and the overflow check. |
| [mdanalysis-frames](https://github.com/MDAnalysis/mdanalysis/blob/release-2.10.0/package/MDAnalysis/analysis/gnm.py#L229-L237) | `GNMAnalysis` | Lists times, eigenvalues and eigenvectors. No parallel shape specified. We compare to serial rows. | None. |
| [mdanalysis-speed](https://github.com/MDAnalysis/mdanalysis/blob/release-2.9.0/package/MDAnalysis/units.py#L294-L310) | `units.convert` | **Conflicting table.** The old factor for Å/fs was 1,000 per Å/ps. This reverses the unit conversion. | Named both units and the input speed. |
| [mlpack-batch-norm](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/batch_norm.hpp#L21-L30) | `BatchNorm` | Inference uses learned shifts. The [tutorial](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/doc/tutorials/ann/ann.txt#L697-L720) reuses a saved model for prediction. Neither mentions resetting shifts. | Linked model reuse. The one-layer example is ours. |
| [numpy-repeated-axis](https://github.com/numpy/numpy/blob/v2.1.1/numpy/fft/_pocketfft.py#L1375-L1380) | `rfftn` | After the real transform it calls for the equivalent of `fftn`, which [allows repeats](https://github.com/numpy/numpy/blob/v2.1.1/numpy/fft/_pocketfft.py#L802-L803) and [works backwards](https://github.com/numpy/numpy/blob/v2.1.1/numpy/fft/_pocketfft.py#L747-L754). | Linked the transform order and original repair. |
| [numpy-zero-weight](https://github.com/numpy/numpy/blob/v2.1.2/numpy/lib/_function_base_impl.py#L4414-L4438) | `quantile` | Weighted CDF. Coverage alone does not choose a unique answer at zero. We use integer replication. | Stated the counts assumption. |
| [pandas-duration-median](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/groupby/groupby.py#L2467-L2486) | `GroupBy.median` | Excludes missing values. We use durations that both versions can represent. The old check selects only numeric columns. | Limited duration range and separated mean from median. |
| [pandas-quantile-bins](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/reshape/tile.py#L279-L331) | `qcut` | In the example with four bins, 1 lies exactly on the first cut and goes in the lower bin. | Linked the example at a cut. |
| [pandas-rolling-sem](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/core/window/rolling.py#L2461-L2494) | `Rolling.sem` | **Old value.** The example prints 0.707107 for 0 and 1. The [original request](https://github.com/pandas-dev/pandas/issues/26476) divided the sample standard deviation by √(n−1) instead of √n. | Added the original formula request and sampling assumption. |
| [performance-nagelkerke](https://github.com/cran/performance/blob/538ce30636a5b2377510782fdff9d364448ca449/man/r2_nagelkerke.Rd#L5-L24) | `r2_nagelkerke` | Includes cumulative link models. No extra observations for dropped rows. | The report used multinomial regression. We tried an ordinal model. |
| [pvlib-sunrise](https://github.com/pvlib/pvlib-python/blob/v0.15.2/pvlib/solarposition.py#L393-L410) | `sun_rise_set_transit_spa` | Requires local times but does not define the day. We use the local day at a fixed offset. [Why this was disputed](candidates/new-cases.md#pvlib-sunrise). | Included the case for UTC and the local-day decision. |
| [r-array-variance](https://github.com/HenrikBengtsson/matrixStats/blob/1855ccdbcda625bdeaca1e6512fc3738941f67fc/R/rowVars.R#L5-L24) | `rowVars` | Allows explicit dimensions and supplied means. The [debate about other centers](https://github.com/HenrikBengtsson/matrixStats/issues/187#issuecomment-734436568) does not affect a genuine mean. | Passed integer dimensions explicitly. |
| [r-frequency-variance](https://github.com/HenrikBengtsson/matrixStats/blob/d4bbd78689dd0ad2b30faf559a06c996e6971f7a/R/weightedVar.R#L21-L52) | `weightedVar` | The meaning of the weights is open. We assume counts. A [related test](https://github.com/HenrikBengtsson/matrixStats/blob/d4bbd78689dd0ad2b30faf559a06c996e6971f7a/tests/rowWeightedVars.R#L18-L24) expected equal weights of 2.5 to leave variance unchanged. | The comparison was added as a comment after the report. |
| [r-mad-subset](https://github.com/HenrikBengtsson/matrixStats/blob/9e3c8acdd055454d7bbae337bfc462ad0b3a3e7f/R/weightedMad.R#L1-L37) | `weightedMad` | Inherits subset parameters and takes a scale factor. No different center for an index selection. | Linked the caller that selects the subset. |
| [r-mixed-addition](https://github.com/HenrikBengtsson/matrixStats/blob/e93156780b17468b6aa63b91cd61f7869984c830/R/x_OP_y.R#L17-L42) | `x_OP_y` | Exported but marked internal. Reversing the operands does not call for integer conversion. | Identified the internal function and fractional operand. |
| [rdkit-chain](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/GraphDescriptors.py#L138-L146) | `AvgIpc` | Information in the polynomial coefficients. No different definition for long chains. | Replaced “path counts” with matchings by size. |
| [scanpy-group-scores](https://github.com/scverse/scanpy/blob/1.9.3/scanpy/tools/_rank_genes_groups.py#L490-L506) | `rank_genes_groups` | Scores indexed by group. The generic description says z-scores, but the [logistic branch](https://github.com/scverse/scanpy/blob/1.9.3/scanpy/tools/_rank_genes_groups.py#L332-L352) uses coefficients. Neither permits exchanging groups. | Named the reversed order. The counts are ours. |
| [scipy-integer-minimum](https://github.com/scipy/scipy/blob/v1.15.3/scipy/stats/_stats_py.py#L725-L751) | `tmin` | Minimum of untrimmed values. No integer rounding specified. | None. |
| [scipy-noncentral-t](https://github.com/scipy/scipy/blob/v1.14.1/scipy/special/_add_newdocs.py#L8892-L8909) | `nctdtr` | Noncentral t CDF. Our parameters are within range. The [old check](https://github.com/scipy/scipy/blob/26696e2e3c0017b311b8af5466859b81c6953520/scipy/special/tests/test_cdflib.py#L464-L496) targeted agreement with the Fortran version. | Explained the old reference values. |
| [scipy-tukey-support](https://github.com/scipy/scipy/blob/v1.14.1/scipy/stats/_continuous_distns.py#L10482-L10501) | `tukeylambda.support` | The uniform example gives finite endpoints. No positive-shape rule giving infinity. | Separated the endpoint check from a skip for invalid inputs. |
| [scipy-yule-weights](https://github.com/scipy/scipy/blob/v1.15.3/scipy/spatial/distance.py#L1394-L1420) | `cdist(yule)` | Weighted dissimilarity uses cross-counts. No requirement for whole weights. | Distinguished scalar tests from the compiled calculation. |
| [sklearn-grid-score](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/model_selection/_search.py#L891-L919) | `GridSearchCV.fit` | Parameters go to the scorer as well as the estimator. Sample weights split with the data. The [RidgeCV test marker](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L1149-L1152) already noted missing weights. The test passed because it compared predictions, not scores. | Explained why the marked test passed. |
| [stan-log-falling-factorial](https://github.com/stan-dev/math/blob/81dfdb6df64ebfeb730c9a057f567de33e32adf7/stan/math/prim/scal/fun/log_falling_factorial.hpp#L9-L36) | `log_falling_factorial` | **Conflict.** The [2.9.0 manual](https://github.com/stan-dev/stan/blob/b89288eb4763bfdda382a609d02a900a25c64064/src/docs/stan-reference/functions.tex#L1289-L1313) divides by (x−n)!. The source comment gives a derivative in n independent of x, inconsistent with that formula. | Flagged the derivative conflict. We took the example from the old test. |
| [statsmodels-equivalence](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/proportion.py#L1787-L1797) | `tost_proportions_2indep` | Explicit maximum of the two one-sided p-values. | None. |
| [statsmodels-fdr-order](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/multitest.py#L359-L395) | `fdrcorrection_twostage` | Adjusted values per hypothesis. The [wrapper](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/multitest.py#L89-L92) promises original order. We test the direct call. | Separated the wrapper promise from the direct call. |

Boost’s two formulas contradict the definition
of excess kurtosis. Its [fourth moment](../cases/boost-math-inverse-gaussian.cpp#L15-L21)
gives 18, and 18 − 3 gives the documented excess of 15. MDAnalysis published
a reversed [conversion factor](https://github.com/MDAnalysis/mdanalysis/blob/release-2.9.0/package/MDAnalysis/units.py#L55-L68).
One picosecond contains 1,000 femtoseconds.
