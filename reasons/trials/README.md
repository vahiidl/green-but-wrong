# Trials of the proposed test changes

The [method](../METHOD.md#second-pass) asks whether each edit exposes a
wrong number. A **shown** edit fails on that number before the fix and
passes after. **Not shown** means the test ran but did not meet both
conditions. **Did not run** means the proposed test itself needed repair.
Verdicts concern the edits only.

## Python

[Reader A](../second-pass/reader-a.md) at df06f6e proposed 23 edits.
22 exposed a numerical difference. Dask's cumulative product test stopped
on a chunk type check before it compared the values. [Short outputs](python.txt)
give the environment names, selected comparisons and exit codes.

Use the parent revision linked by the reader. Each case link below opens
a patch against that tree. Apply with `git apply --unidiff-zero` from its root. Use the
case's Python version and install the matching `envs/*.txt` on each side.
Where a case has three pins, use the last broken and first repaired release.

I ran the linked assertions in isolation with pytest. I extracted the
relevant setup and statements from the parent, supplied imports and
selected fixture values, and kept the old assertions on both releases.
I used NumPy seed 0 for otherwise unseeded draws. I recorded comparison
arguments or local values separately. These are selected tests, not suite
results. A patch can require the parameter selection in the last column.
Run just the indicated assertion even if a test continues beyond it.

The dense scikit-learn checks used the parent check body with its
expected-failure mark for the old run. XPASS means the marked check
passed. XFAIL means it failed as expected. The median error selection
probe checked the parent's exclusion set. No old comparison ran for
that metric. The Dask map test used the parent's dynamic mark fixture.

The old example column gives one check or observation from the original
test. The next two numbers are observations from the edited run, rounded
for display. An arrow in the old column separates the two releases.

| Case and patch | Reader | Old before | Old after | Edit before | Edit after | Old example | Number before | Number after | Verdict | Selection and observations |
|---|---|---|---|---|---|---|---|---|---|---|
| [xarray-weighted-mean](a-xarray-weighted-mean.patch) | A | pass | pass | fail | pass | 1.6, 1, NaN | 257 | 1 | shown | All three original pairs matched. The changed mean uses uint8 weights. |
| [pandas-rolling-variance](a-pandas-rolling-variance.patch) | A | pass | pass | fail | pass | last variance 0 | 0.329427083178 | 0.333333333333 | shown | Width three, last variance only. |
| [sklearn-bayesian-ridge](a-sklearn-bayesian-ridge.patch) | A | XFAIL | XPASS | fail | pass | predictions | 3.34920085e-7 | 1.23391618e-7 | shown | First weighted prediction against 1.23391620e-7 for repeated rows. Remove the dense mark and call the parent check directly with max_iter=5. |
| [sklearn-median-error](a-sklearn-median-error.patch) | A | excluded | excluded | fail | pass | excluded | 0.359970695 | 0.363886139 | shown | Median absolute error was excluded from the parameter list. The selection probe recorded a skip. Only the unit-weight assertion ran in isolation. |
| [astropy-linear-clip](a-astropy-linear-clip.patch) | A | pass | pass | fail | pass | slope 1 gives 1 at 1 | 2 | 1 | shown | Last element for slope 2. All 13 original parameters passed. |
| [astropy-masked-limit](a-astropy-masked-limit.patch) | A | pass | pass | fail | pass | limits −20, 60 | 100 | 60 | shown | Upper limit after masking the largest entry. |
| [astropy-polar-angle](a-astropy-polar-angle.patch) | A | pass | pass | fail | pass | angle 0 rad | 0 | 1e-8 | shown | Polar angle in radians. Radius matched on both versions. |
| [astropy-refraction-units](a-astropy-refraction-units.patch) | A | pass | pass | fail | pass | along −0.527800806029600 | −0.527800806030211 | −0.527800806029600 | shown | First comparison in apio, in radians. The expected value was −0.5278008060295996. |
| [dask-cumulative-product](a-dask-cumulative-product.patch) | A | pass | pass | fail | pass | last product ≈5.69963e27 | [1.5, 3.75] | [1, 2] | not shown | Sequential cumprod, axis 0, no NaNs. The old array matched NumPy. The changed assert_eq failed first on chunk.dtype == x.dtype. The values were logged separately. |
| [dask-lookup-partitions](a-dask-lookup-partitions.patch) | A | XFAIL | XPASS | fail | pass | sums 37 → 311 | 37 | 311 | shown | Partition counts 4 and 3, unsorted base and sorted map. The original comparison was marked at runtime. The changed comparison checks the sum directly. |
| [numpy-repeated-axis](a-numpy-repeated-axis.patch) | A | pass | pass | fail | pass | DC ≈2978.24736 | 4 | 6 | shown | The original complex slices matched. The changed real FFT entry is compared with 6 from the full FFT. |
| [numpy-zero-weight](a-numpy-zero-weight.patch) | A | pass | pass | fail | pass | 0.003068312066 | 0 | 2 | shown | Inverted CDF at probability zero against repeated observations. |
| [pandas-duration-median](a-pandas-duration-median.patch) | A | pass | pass | fail | pass | mean 2 days | 1 day | 2 days | shown | One group with a missing duration. |
| [pandas-quantile-bins](a-pandas-quantile-bins.patch) | A | pass | pass | fail | pass | same two intervals | 1 | 0 | shown | Bin code at index 4 with duplicates dropped. |
| [pandas-rolling-sem](a-pandas-rolling-sem.patch) | A | pass | fail | fail | pass | 0.707107 → 0.5 | 0.707106781187 | 0.5 | shown | Series input. The original expected value rejected the repair. |
| [scipy-integer-minimum](a-scipy-integer-minimum.patch) | A | pass | pass | fail | pass | row minima 0, 2, 4, 6, 8 | 9007199254740992 | 9007199254740993 | shown | NumPy namespace, signed 64-bit input. Both sides of the comparison have the same dtype. |
| [scipy-noncentral-t](a-scipy-noncentral-t.patch) | A | pass | fail | fail | pass | index 9 changed | 0.0000723480439251 | 0.000124164811476 | shown | The old 64-value comparison rejected the repaired grid. The patch checks only entry 9. |
| [scipy-tukey-support](a-scipy-tukey-support.patch) | A | pass | pass | fail | pass | upper bound ∞ → 0.319270 | ∞ | 0.319269737071 | shown | Shape 3.1321477856738267. The old endpoint comparison used the bound itself. |
| [scipy-yule-weights](a-scipy-yule-weights.patch) | A | pass | pass | fail | pass | distance 0 | 0 | 1 | shown | Final cdist comparison only changed. |
| [sklearn-grid-score](a-sklearn-grid-score.patch) | A | XPASS | XPASS | fail | pass | predictions match | 0.996445217690 | 0.996226425006 | shown | Weighted best score against 0.996226425006 for repeated rows. Run the dense check directly with RidgeCV(). |
| [sklearn-ridge-scale](a-sklearn-ridge-scale.patch) | A | pass | pass | fail | pass | shape (8, 3) | 0.240639373362 | 0.102039390825 | shown | Named negative MSE scorer, first stored prediction against 0.102039390825. |
| [statsmodels-equivalence](a-statsmodels-equivalence.patch) | A | pass | pass | fail | pass | Wald p ≈0.05 | 0.032555104249 | 0.05 | shown | Difference, Wald method. The changed upper limit leaves the target at 0.05. |
| [statsmodels-fdr-order](a-statsmodels-fdr-order.patch) | A | pass | pass | fail | pass | 8 rejections | [0.21, 0.525] | [0.525, 0.21] | shown | Adjusted probabilities in input order. |

## R, Julia and C++

Use the case commits and Docker images. I ran the parent statements under
the language file's interpreter on both revisions. I set the R seed to 0
and used the parent test helpers with both installed libraries. The Julia
excerpts use Statistics and Test. [Short outputs](native.txt) include
selected values printed alongside the checks.

For Boost.Histogram I compiled the parent test file using the headers of
each case. For Boost.Math I compiled the linked checks and setup in isolation
with double, the case headers and BOOST_MATH_STANDALONE. I used g++ with
`-std=c++17 -O0` and Boost.Test or lightweight_test from Boost 1.83.
The exit code is from the executable.

| Case and patch | Reader | Old before | Old after | Edit before | Edit after | Old example | Number before | Number after | Verdict | Selection and observations |
|---|---|---|---|---|---|---|---|---|---|---|
| [r-array-variance](a-r-array-variance.patch) | A | pass | pass | fail | pass | row 1 variance 1000 | 2.5 | 1.666667 | shown | First row, supplied centre. Use the first matrix block through line 87. |
| [r-frequency-variance](a-r-frequency-variance.patch) | A | commented out | commented out | fail | pass | 10.43398 vs 9.91228 | 10.433979686 | 9.912280702 | shown | The script printed both numbers and exited 0. Line 71 was commented out. Enabling it tested equality. |
| [r-mad-subset](a-r-mad-subset.patch) | A | pass | pass | fail | pass | weighted pair 0.4118333 | 3 | 1 | shown | The original subset helper supplied weights. The added call omits them. |
| [r-mixed-addition](a-r-mixed-addition.patch) | A | pass | pass | fail | pass | first cell 2 | 2 | 2.5 | shown | Missing values in x only. Use + with commute true and na.rm false. |
| [boost-histogram-merge](a-boost-histogram-merge.patch) | A | pass | pass | fail | pass | equal means, variance 0.615385 | 0 | 2 | shown | The original accumulator test merges identical samples. The added pair has different means. |
| [boost-histogram-circular](a-boost-histogram-circular.patch) | A | pass | pass | fail | pass | value at 0 is −1 | −1 | 0 | shown | Circular variable axis, value at 0.5. |
| [boost-histogram-unsigned](a-boost-histogram-unsigned.patch) | A | pass | pass | fail | pass | signed index −1 | 3 | −1 | shown | Unsigned axis beginning at 1, index of 0. |
| [boost-math-binomial](a-boost-math-binomial.patch) | A | pass | pass | fail | pass | mode 2 | 0 | 1 | shown | Median for three trials with probability 0.25. |
| [boost-math-gamma](a-boost-math-gamma.patch) | A | pass | pass | fail | pass | density 0.483941449 | 0 | 0.5 | shown | Seven positive arguments in the old PDF checks. The added argument is zero. |
| [boost-math-hypergeometric](a-boost-math-hypergeometric.patch) | A | pass | fail | fail | pass | excess 2.96917 → −0.030826 | 5.969174036 | 2.969174036 | shown | The old reference rejected the repaired excess. The edit checks ordinary kurtosis. |
| [boost-math-inverse-gaussian](a-boost-math-inverse-gaussian.patch) | A | pass | fail | fail | pass | kurtosis 7 → 13 | 7 | 13 | shown | The old reference rejected the repaired kurtosis. |
| [boost-math-mad](a-boost-math-mad.patch) | A | pass | pass | fail | pass | MAD 1 | 2 | 1 | shown | Default centre on [1, 3], using the iterator overload. |
| [julia-integer-mean](a-julia-integer-mean.patch) | A | pass | pass | fail | pass | mean 2 | −2^62 | 2^62 | shown | Mean of two large integers on 64-bit Julia. |
| [julia-quantile-shape](a-julia-quantile-shape.patch) | A | pass | pass | fail | pass | first quartile 25.75 | 25.25 | 25 | shown | First quartile of the reshaped 1 through 100 with alpha 0 and beta 1. |
| [julia-quantile-width](a-julia-quantile-width.patch) | A | pass | pass | fail | pass | median 2.5 | −132 | −4 | shown | Median of the two Int8 values. |
| [julia-range-mean](a-julia-range-mean.patch) | A | pass | pass | fail | pass | mean of 2:5 is 3.5 | −1 | 9.22337203685e18 | shown | Singleton range at the largest Int against its collected value. |
