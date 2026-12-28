# Which changes to old tests exposed the wrong number?

Two AI readers each proposed one edit per case. At least one edit exposed
the wrong number in **38 of the original 39**. After we
[withdrew RidgeCV](../../docs/candidates/after-v1.md#ridgecv-correction)
that became **37 of 38**. The table keeps the original counts.

In 35 of the first 39 cases, at least one selected check passed normally
before the fix. This includes RidgeCV and the seven passes in the mixed
Dask result. We counted neither expected failures nor unexpected passes
as ordinary passes. We cannot say whether the full suites passed.

The [method](../METHOD.md#second-pass) asks whether each edit exposes a
wrong number. A **shown** edit fails on that number before the fix and
passes after. **Not shown** means the test ran but did not meet both
conditions.
A third AI agent ran the edits and recorded the verdicts below.

| Reader | Shown | Not shown |
|---|---:|---:|
| [A](../second-pass/reader-a.md) | 38 | 1 |
| [B](../second-pass/reader-b.md) | 36 | 3 |

All 78 edits failed before the fix and passed after. Four failed too
early to expose the number. Both edits for `dask-cumulative-product`
stopped at a data type check. B's map edit stopped at the Series name,
and B's repeated-axis FFT edit at the array shape.

The short outputs give the exits and selected comparisons for A's
[Python](python.txt) and [other cases](native.txt), and [B's cases](reader-b.txt).
I reused the same old run where both readers selected the same check and
parameters. For B's Python edits I ran the changed statements on both
versions even where they agreed with A.

## Settled by running

### Boost.Histogram merge

The parent has two different tests. [The accumulator test](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/test/accumulators_weighted_mean_test.cpp#L38-L43)
merges identical copies. Both runs gave variance 0.615385. The fixer
[described the same blind spot](https://github.com/boostorg/histogram/pull/308)
in the separate unweighted test.
[The storage test](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/test/storage_adaptor_test.cpp#L229-L238)
calls the [weighted mean merge](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/include/boost/histogram/accumulators/weighted_mean.hpp#L63-L74)
on summaries with different means. Its target was 0.242 with absolute
allowance 0.001.

The [constructor](https://github.com/boostorg/histogram/blob/18b544c6adc3f099c0e36afbf01a7add413da548/include/boost/histogram/accumulators/weighted_mean.hpp#L42-L49) takes four summary fields.
The first summary has observations 1 and 2 with weights 1 and 2. The
second is constructed with weight sum 1, **squared-weight sum 0**, mean 0
and variance 0. No finite set of real weights can have sum 1 and sum
of squares 0. We used the fields as supplied. Treating the second
summary as one observation of weight 1 would change the denominator.

The merged mean is (1 + 4 + 0)/4 = 1.25. The sum of weighted squared
deviations is (1 − 1.25)² + 2(2 − 1.25)² + (0 − 1.25)² = 2.75.
The denominator is 4 − (1² + 2² + 0)/4 = 2.75. The variance is **1**.
Keeping just the within-group sum gives (2/3)/2.75 = 0.242424….
The original target accepted that value and rejected 1. Changing only
the target to 1 reversed the verdicts.

### Dask lookup partitions

The old test in the release is the [2026.3.0 version](https://github.com/dask/dask/blob/b1025f7192f746c77d07a13945223887a3780f16/dask/dataframe/tests/test_dataframe.py#L4805-L4830).
It called `pytest.xfail` immediately for all 12 combinations with unequal
partition counts. The data had yet to be constructed. Four others passed.

The readers linked the [fix parent](https://github.com/dask/dask/blob/55e016a7f19cd7b46f007b53a29c333f4209e9d9/dask/dataframe/tests/test_map.py#L12-L36).
Its [fixture](https://github.com/dask/dask/blob/55e016a7f19cd7b46f007b53a29c333f4209e9d9/dask/conftest.py#L74-L81)
adds a mark and continues. The mark requires unequal partition counts
and at least one unsorted index. That gives **nine** marked combinations.
On the 2026.3.0 library all nine first failed on
[`dsk.name == result.name`](https://github.com/dask/dask/blob/b1025f7192f746c77d07a13945223887a3780f16/dask/dataframe/utils.py#L449-L456)
with None and 0, before the [Series comparison](https://github.com/dask/dask/blob/b1025f7192f746c77d07a13945223887a3780f16/dask/dataframe/utils.py#L571-L574).
All seven unmarked combinations passed. Removing only the mark exposed
nine name failures. Neither original test compared the wrong total.

[All combinations and sums](dask-map.txt) show the first exception for
each run. The totals were measured separately. In the parent run six
marked rows had different totals. Three had the same totals despite the
name failure. The parent test uses unseeded draws, so compare totals
within each row. On 2026.6.0 the parent test had nine XPASS and seven
passes. With the mark removed all 16 passed.

“Never looked” describes the partition test both readers picked, run
on the affected release. It had a value assertion but stopped earlier.
Another [parent test](https://github.com/dask/dask/blob/55e016a7f19cd7b46f007b53a29c333f4209e9d9/dask/dataframe/tests/test_map.py#L152-L213)
is closer to our example in one respect. It maps every key with two
partitions on each side. Its Series cases were marked as expected failures.
With `--runxfail`, the first int16 example on 2026.3.0 raised a
`ValueError` while checking divisions, before comparing values.
The same example passed on 2026.6.0.

## Running the trials

Use the parent revision linked by the reader. Each case link opens a
patch for that tree. The patches omit surrounding lines. Check the parent
revision first and apply one patch at a time with
`git apply --unidiff-zero`. I checked that all 78 applied and reversed.

For Python, use the case's interpreter version and the two `envs/*.txt`
files named in the output. The filenames there omit the extension.
Where a case has three pins, use the last broken and first repaired release.

I ran the linked assertions in isolation with pytest. I extracted the
relevant setup and statements from the parent, supplied imports and
selected fixture values, and kept the old assertions on both releases.
I used NumPy seed 0 for otherwise unseeded draws except the full Dask
map grid. I recorded comparison arguments or local values separately.
The results cover only these selected tests. A patch can require the parameter selection in the last column.
Run just the indicated assertion even if a test continues beyond it.

The dense scikit-learn checks used the parent check body with its
expected-failure mark for the old run. XPASS means the marked check
passed. XFAIL means it failed as expected. The median error selection
probe checked the parent's exclusion set. No old comparison ran for
that metric. The Dask map test used the parent's dynamic mark fixture.

The old example column gives one check or observation from the original
test. The next two numbers are observations from the edited run, rounded
for display. An arrow in the old column separates the two releases.

For R and Julia use the case commits and Docker images. I ran the parent statements under
the language file's interpreter on both revisions. I set the R seed to 0
and used the parent test helpers with both installed libraries. The Julia
excerpts use Statistics and Test. [Short outputs](native.txt) include
selected values printed alongside the checks.

For Boost.Histogram I compiled the parent test file using each case’s
headers and test helpers. For Boost.Math I compiled the linked checks and setup in isolation
with double, the case headers and BOOST_MATH_STANDALONE. I used g++ with
`-std=c++17 -O0` and Boost.Test or lightweight_test.
The exit code is from the executable except for the compile-only
binomial check. I used the Boost.Histogram cases’ own versions of
lightweight_test and Boost 1.83 for the Boost.Math checks.

## Python

<details>
<summary>Patches, observed values and verdicts for both readers</summary>

| Case and patch | Reader | Old before | Old after | Edit before | Edit after | Old example | Number before | Number after | Verdict | Selection and observations |
|---|---|---|---|---|---|---|---|---|---|---|
| [xarray-weighted-mean](a-xarray-weighted-mean.patch) | A | pass | pass | fail | pass | 1.6, 1, NaN | 257 | 1 | shown | All three original pairs matched. The changed mean uses uint8 weights. |
| [xarray-weighted-mean](b-xarray-weighted-mean.patch) | B | pass | pass | fail | pass | 1.6, 1, NaN | 314 | 1.221789883 | shown | The extra pair uses uint8 weights 200 and 57. The target is 314/257. |
| [pandas-rolling-variance](a-pandas-rolling-variance.patch) | A | pass | pass | fail | pass | last variance 0 | 0.329427083178 | 0.333333333333 | shown | Width three, last variance only. |
| [pandas-rolling-variance](b-pandas-rolling-variance.patch) | B | pass | pass | fail | pass | variance at index 3 is 0.5 | 4 | 0.333333333333 | shown | Run var-1-values0 only. The first mismatch is at index 3. |
| [sklearn-bayesian-ridge](a-sklearn-bayesian-ridge.patch) | A | XFAIL | XPASS | fail | pass | predictions | 3.34920085e-7 | 1.23391618e-7 | shown | First weighted prediction against 1.23391620e-7 for repeated rows. Remove the dense mark and call the parent check directly with max_iter=5. |
| [sklearn-bayesian-ridge](b-sklearn-bayesian-ridge.patch) | B | XFAIL | XPASS | fail | pass | predictions | 3.34920085e-7 | 1.23391618e-7 | shown | First weighted prediction against 1.23391620e-7 for repeated rows. Use the default constructor. |
| [sklearn-median-error](a-sklearn-median-error.patch) | A | excluded | excluded | fail | pass | excluded | 0.359970695 | 0.363886139 | shown | Median absolute error was excluded from the parameter list. The selection probe recorded a skip. Only the unit-weight assertion ran in isolation. |
| [sklearn-median-error](b-sklearn-median-error.patch) | B | excluded | excluded | fail | pass | excluded | 0.359970695 | 0.363886139 | shown | Select the regression test for median_absolute_error after deleting the exclusion. |
| [astropy-linear-clip](a-astropy-linear-clip.patch) | A | pass | pass | fail | pass | slope 1 gives 1 at 1 | 2 | 1 | shown | Last element for slope 2. All 13 original parameters passed. |
| [astropy-linear-clip](b-astropy-linear-clip.patch) | B | pass | pass | fail | pass | slope 1 gives 1 at 1 | 2 | 1 | shown | Last element for slope 2 with explicit array. |
| [astropy-masked-limit](a-astropy-masked-limit.patch) | A | pass | pass | fail | pass | limits −20, 60 | 100 | 60 | shown | Upper limit after masking the largest entry. |
| [astropy-masked-limit](b-astropy-masked-limit.patch) | B | pass | pass | fail | pass | limits −20, 60 | 10 | 2 | shown | Upper limit of the masked integer array. |
| [astropy-polar-angle](a-astropy-polar-angle.patch) | A | pass | pass | fail | pass | angle 0 rad | 0 | 1e-8 | shown | Polar angle in radians. Radius matched on both versions. |
| [astropy-polar-angle](b-astropy-polar-angle.patch) | B | pass | pass | fail | pass | angle 0.321751 rad | 0 | 3.33333e-9 | shown | Theta in radians against the conversion via BaseRepresentation. |
| [astropy-refraction-units](a-astropy-refraction-units.patch) | A | pass | pass | fail | pass | along −0.527800806029600 | −0.527800806030211 | −0.527800806029600 | shown | First comparison in apio, in radians. The expected value was −0.5278008060295996. |
| [astropy-refraction-units](b-astropy-refraction-units.patch) | B | pass | pass | fail | pass | along −0.527800806029600 | −0.527800806030211 | −0.527800806029600 | shown | First comparison in apio, in radians. |
| [dask-cumulative-product](a-dask-cumulative-product.patch) | A | pass | pass | fail | pass | last product ≈5.69963e27 | [1.5, 3.75] | [1, 2] | not shown | Sequential cumprod, axis 0, no NaNs. The old array matched NumPy. The changed assert_eq failed first on chunk.dtype == x.dtype. The values were logged separately. |
| [dask-cumulative-product](b-dask-cumulative-product.patch) | B | pass | pass | fail | pass | last product ≈5.69963e27 | 7255 | 7250 | not shown | The added call uses cumsum. With axis 0 and no NaNs it stopped at the chunk dtype. The last sums were measured separately. |
| [dask-lookup-partitions](a-dask-lookup-partitions.patch) | A | XFAIL | XPASS | fail | pass | sums 37 → 311 | 37 | 311 | shown | Partition counts 4 and 3, unsorted base and sorted map. The original comparison was marked at runtime. The changed comparison checks the sum directly. |
| [dask-lookup-partitions](b-dask-lookup-partitions.patch) | B | 9 XFAIL, 7 pass | 9 XPASS, 7 pass | 9 fail, 7 pass | 16 pass | 9 XFAIL, 7 pass | 28 vs 156 | 193 vs 193 | not shown | One observed sum pair for (4, 1, false, false). The unseeded draws differ. All nine failures were Series names. |
| [numpy-repeated-axis](a-numpy-repeated-axis.patch) | A | pass | pass | fail | pass | DC ≈2978.24736 | 4 | 6 | shown | The original complex slices matched. The changed real FFT entry is compared with 6 from the full FFT. |
| [numpy-repeated-axis](b-numpy-repeated-axis.patch) | B | pass | pass | fail | pass | DC ≈2978.24736 | 4+0i | 6−2i | not shown | First entry. The comparison stopped at shapes (4, 2) and (2, 2), before checking entries. Run the rfftn parameter. |
| [numpy-zero-weight](a-numpy-zero-weight.patch) | A | pass | pass | fail | pass | 0.003068312066 | 0 | 2 | shown | Inverted CDF at probability zero against repeated observations. |
| [numpy-zero-weight](b-numpy-zero-weight.patch) | B | pass | pass | fail | pass | 0.003068312066 | 0.003068312066 | 0.008170611108 | shown | Probability zero, minimum observation given zero weight. |
| [pandas-duration-median](a-pandas-duration-median.patch) | A | pass | pass | fail | pass | mean 2 days | 1 day | 2 days | shown | One group with a missing duration. |
| [pandas-duration-median](b-pandas-duration-median.patch) | B | pass | pass | fail | pass | first group ≈0.126927351 | 1 day | 2 days | shown | The linked numeric median comparison passed. The separate mean test used for the edit also passed on both pins. |
| [pandas-quantile-bins](a-pandas-quantile-bins.patch) | A | pass | pass | fail | pass | same two intervals | 1 | 0 | shown | Bin code at index 4 with duplicates dropped. |
| [pandas-quantile-bins](b-pandas-quantile-bins.patch) | B | pass | pass | fail | pass | same two intervals | 1 | 0 | shown | Whole code array with duplicates dropped. Only index 4 differs. |
| [pandas-rolling-sem](a-pandas-rolling-sem.patch) | A | pass | fail | fail | pass | 0.707107 → 0.5 | 0.707106781187 | 0.5 | shown | Series input. The original expected value rejected the repair. |
| [pandas-rolling-sem](b-pandas-rolling-sem.patch) | B | pass | fail | fail | pass | 0.707107 → 0.5 | 0.707106781187 | 0.5 | shown | Series input. The original expected value rejected the repair. |
| [scipy-integer-minimum](a-scipy-integer-minimum.patch) | A | pass | pass | fail | pass | row minima 0, 2, 4, 6, 8 | 9007199254740992 | 9007199254740993 | shown | NumPy namespace, signed 64-bit input. Both sides of the comparison have the same dtype. |
| [scipy-integer-minimum](b-scipy-integer-minimum.patch) | B | pass | pass | fail | pass | minimum 0 | 9007199254740992 | 9007199254740993 | shown | NumPy namespace, ten consecutive integers. |
| [scipy-noncentral-t](a-scipy-noncentral-t.patch) | A | pass | fail | fail | pass | index 9 changed | 0.0000723480439251 | 0.000124164811476 | shown | The old 64-value comparison rejected the repaired grid. The patch checks only entry 9. |
| [scipy-noncentral-t](b-scipy-noncentral-t.patch) | B | pass | fail | fail | pass | old grid index 25 | 0.0000723480439251 | 0.000130248022209 | shown | Isolated new assertion at 9.8 degrees of freedom. The original grid fails on the repair. |
| [scipy-tukey-support](a-scipy-tukey-support.patch) | A | pass | pass | fail | pass | upper bound ∞ → 0.319270 | ∞ | 0.319269737071 | shown | Shape 3.1321477856738267. The old endpoint comparison used the bound itself. |
| [scipy-tukey-support](b-scipy-tukey-support.patch) | B | pass | pass | fail | pass | upper bound ∞ → 0.319270 | ∞ | 0.319269737071 | shown | Upper endpoint at shape 3.1321477856738267. |
| [scipy-yule-weights](a-scipy-yule-weights.patch) | A | pass | pass | fail | pass | distance 0 | 0 | 1 | shown | Final cdist comparison only changed. |
| [scipy-yule-weights](b-scipy-yule-weights.patch) | B | pass | pass | fail | pass | negative weights raise | 0 | 2 | shown | Use yule. The old test checked ValueError, with no numerical distance returned. |
| [sklearn-grid-score](a-sklearn-grid-score.patch) | A | XPASS | XPASS | fail | pass | predictions match | 0.996445217690 | 0.996226425006 | shown | Weighted best score against 0.996226425006 for repeated rows. Run the dense check directly with RidgeCV(). |
| [sklearn-grid-score](b-sklearn-grid-score.patch) | B | XPASS | XPASS | fail | pass | predictions match | 0.996445217690 | 0.996226425006 | shown | Direct dense check. Weighted score against 0.996226425006 for repeated rows. |
| [sklearn-ridge-scale](a-sklearn-ridge-scale.patch) | A | pass | pass | fail | pass | shape (8, 3) | 0.240639373362 | 0.102039390825 | shown | Named negative MSE scorer, first stored prediction against 0.102039390825. |
| [sklearn-ridge-scale](b-sklearn-ridge-scale.patch) | B | pass | pass | fail | pass | shape (8, 3) | −0.460968420208 | −0.599568402745 | shown | First entry in the second column, named negative MSE scorer. |
| [statsmodels-equivalence](a-statsmodels-equivalence.patch) | A | pass | pass | fail | pass | Wald p ≈0.05 | 0.032555104249 | 0.05 | shown | Difference, Wald method. The changed upper limit leaves the target at 0.05. |
| [statsmodels-equivalence](b-statsmodels-equivalence.patch) | B | pass | pass | fail | pass | first p ≈0.05 | 0.033443442275 | 0.05 | shown | First method, difference with Agresti–Caffo. The old run exercised all methods. |
| [statsmodels-fdr-order](a-statsmodels-fdr-order.patch) | A | pass | pass | fail | pass | 8 rejections | [0.21, 0.525] | [0.525, 0.21] | shown | Adjusted probabilities in input order. |
| [statsmodels-fdr-order](b-statsmodels-fdr-order.patch) | B | pass | pass | fail | pass | 8 rejections | [0.21, 0.525] | [0.525, 0.21] | shown | Adjusted probabilities in input order with iter false. |

</details>

## Boost, Julia and R

<details>
<summary>Patches, observed values and verdicts for both readers</summary>

| Case and patch | Reader | Old before | Old after | Edit before | Edit after | Old example | Number before | Number after | Verdict | Selection and observations |
|---|---|---|---|---|---|---|---|---|---|---|
| [boost-histogram-merge](a-boost-histogram-merge.patch) | A | pass | pass | fail | pass | equal means, variance 0.615385 | 0 | 2 | shown | The original accumulator test merges identical samples. The added pair has different means. |
| [boost-histogram-merge](b-boost-histogram-merge.patch) | B | pass | fail | fail | pass | 0.242424 → 1 | 0.2424242424 | 1 | shown | Storage adaptor, weighted variance. The old comparison rejected the repaired value. |
| [boost-histogram-circular](a-boost-histogram-circular.patch) | A | pass | pass | fail | pass | value at 0 is −1 | −1 | 0 | shown | Circular variable axis, value at 0.5. |
| [boost-histogram-circular](b-boost-histogram-circular.patch) | B | pass | pass | fail | pass | value at 1 is 1 | −1 | 0 | shown | Circular variable axis, value at 0.5. |
| [boost-histogram-unsigned](a-boost-histogram-unsigned.patch) | A | pass | pass | fail | pass | signed index −1 | 3 | −1 | shown | Unsigned axis beginning at 1, index of 0. |
| [boost-histogram-unsigned](b-boost-histogram-unsigned.patch) | B | pass | pass | fail | pass | signed index −1 | 3 | −1 | shown | Unsigned axis beginning at 1, index of 0. |
| [boost-math-binomial](a-boost-math-binomial.patch) | A | pass | pass | fail | pass | mode 2 | 0 | 1 | shown | Median for three trials with probability 0.25. |
| [boost-math-binomial](b-boost-math-binomial.patch) | B | compiled | compiled | fail | pass | type only | 7 | 8 | shown | Parent concept check compiled with double. It compares no numbers. The new assertion checks the median for ten trials. |
| [boost-math-gamma](a-boost-math-gamma.patch) | A | pass | pass | fail | pass | density 0.483941449 | 0 | 0.5 | shown | Seven positive arguments in the old PDF checks. The added argument is zero. |
| [boost-math-gamma](b-boost-math-gamma.patch) | B | pass | pass | fail | pass | density 0.483941449 | 0 | 0.5 | shown | Seven positive arguments in the old PDF checks. The added argument is zero. |
| [boost-math-hypergeometric](a-boost-math-hypergeometric.patch) | A | pass | fail | fail | pass | excess 2.96917 → −0.030826 | 5.969174036 | 2.969174036 | shown | The old reference rejected the repaired excess. The edit checks ordinary kurtosis. |
| [boost-math-hypergeometric](b-boost-math-hypergeometric.patch) | B | pass | fail | fail | pass | excess 2.96917 → −0.030826 | 5.969174036 | 2.969174036 | shown | The old reference rejected the repaired excess. The edit checks ordinary kurtosis. |
| [boost-math-inverse-gaussian](a-boost-math-inverse-gaussian.patch) | A | pass | fail | fail | pass | kurtosis 7 → 13 | 7 | 13 | shown | The old reference rejected the repaired kurtosis. |
| [boost-math-inverse-gaussian](b-boost-math-inverse-gaussian.patch) | B | pass | fail | fail | pass | kurtosis 7 → 13 | 7 | 13 | shown | The old reference rejected the repaired kurtosis. |
| [boost-math-mad](a-boost-math-mad.patch) | A | pass | pass | fail | pass | MAD 1 | 2 | 1 | shown | Default centre on [1, 3], using the iterator overload. |
| [boost-math-mad](b-boost-math-mad.patch) | B | pass | pass | fail | pass | MAD 4 | 5 | 4 | shown | Default centre on the original seven elements. Use the sequential execution policy. |
| [julia-integer-mean](a-julia-integer-mean.patch) | A | pass | pass | fail | pass | mean 2 | −2^62 | 2^62 | shown | Mean of two large integers on 64-bit Julia. |
| [julia-integer-mean](b-julia-integer-mean.patch) | B | pass | pass | fail | pass | mean 2 | −2^62 | 2^62 | shown | Mean of two large integers on 64-bit Julia. |
| [julia-quantile-shape](a-julia-quantile-shape.patch) | A | pass | pass | fail | pass | first quartile 25.75 | 25.25 | 25 | shown | First quartile of the reshaped 1 through 100 with alpha 0 and beta 1. |
| [julia-quantile-shape](b-julia-quantile-shape.patch) | B | pass | pass | fail | pass | first quartile 25.75 | 1.5 | 1.25 | shown | First quartile of five values in one column. |
| [julia-quantile-width](a-julia-quantile-width.patch) | A | pass | pass | fail | pass | median 2.5 | −132 | −4 | shown | Median of the two Int8 values. |
| [julia-quantile-width](b-julia-quantile-width.patch) | B | pass | pass | fail | pass | median 2 | −132 | −4 | shown | The old three quantiles used ordinary integers. The new median uses Int8. |
| [julia-range-mean](a-julia-range-mean.patch) | A | pass | pass | fail | pass | mean of 2:5 is 3.5 | −1 | 9.22337203685e18 | shown | Singleton range at the largest Int against its collected value. |
| [julia-range-mean](b-julia-range-mean.patch) | B | pass | pass | fail | pass | mean of 2:5 is 3.5 | −1 | 9.22337203685e18 | shown | Singleton range at the largest Int against its floating conversion. |
| [r-array-variance](a-r-array-variance.patch) | A | pass | pass | fail | pass | row 1 variance 1000 | 2.5 | 1.666667 | shown | First row, supplied centre. Use the first matrix block through line 87. |
| [r-array-variance](b-r-array-variance.patch) | B | pass | pass | fail | pass | row 1 variance 1000 | 22.5 | 15 | shown | All three row variances, supplied centres, matrix dimensions. |
| [r-frequency-variance](a-r-frequency-variance.patch) | A | commented out | commented out | fail | pass | 10.43398 vs 9.91228 | 10.433979686 | 9.912280702 | shown | The script printed both numbers and exited 0. Line 71 was commented out. Enabling it tested equality. |
| [r-frequency-variance](b-r-frequency-variance.patch) | B | commented out | commented out | fail | pass | 10.43398 vs 9.91228 | 10.433979686 | 9.912280702 | shown | First equality at line 71. It failed before reaching line 81. After the fix both passed. |
| [r-mad-subset](a-r-mad-subset.patch) | A | pass | pass | fail | pass | weighted pair 0.4118333 | 3 | 1 | shown | The original subset helper supplied weights. The added call omits them. |
| [r-mad-subset](b-r-mad-subset.patch) | B | not reached | not reached | fail | pass | unweighted MAD printed 1.48 | 4.4478 | 1.4826 | shown | Line 18 is not called by the weighted subset script. The separate unweighted call only prints. Both original scripts exited 0. |
| [r-mixed-addition](a-r-mixed-addition.patch) | A | pass | pass | fail | pass | first cell 2 | 2 | 2.5 | shown | Missing values in x only. Use + with commute true and na.rm false. |
| [r-mixed-addition](b-r-mixed-addition.patch) | B | pass | pass | fail | pass | first cell 2 | 2 | 2.5 | shown | Single-cell matrix and integer. The old block used commute true with missing values in x only. |

</details>
