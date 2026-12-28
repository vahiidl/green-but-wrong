# Python replay notes

## NumPy, Astropy and SciPy

I used the nearest releases on either side of each fix with CPython 3.12 on Linux x86-64. The tables count inputs that broke the rule and upstream tests that passed on each release. Skips are separate.

## NumPy

The [2.1.2](https://github.com/numpy/numpy/blob/v2.1.2/doc/changelog/2.1.2-changelog.rst) and [2.1.3](https://github.com/numpy/numpy/blob/v2.1.3/doc/changelog/2.1.3-changelog.rst) changelogs list the backports.

| Case | Releases | Broken before → after | Tests passed | Skipped |
|---|---|---|---|---|
| [numpy-repeated-axis](https://github.com/numpy/numpy/issues/27159) | 2.1.1 → 2.1.2 | 4/9 → 0/9 | 148 → 148 | 0 → 0 |
| [numpy-zero-weight](https://github.com/numpy/numpy/pull/27549) | 2.1.2 → 2.1.3 | 13/39 → 0/39 | 156 → 157 | 72 → 72 |

- The FFT report concerns shape. The coefficient at index (0, 0) also changes. For lengths (2, 3, 2) along axes (0, 0, 1), the real transform gave 4 and the complex transform gave [5 − i√3](../calculations/README.md#what-the-tests-expect). The check compares their real parts, 4 and 5. The full pocketfft module passed.
- With values [0, 1] and weights [0, 1], the zeroth quantile was 0 instead of 1. TestQuantile skipped methods that do not support weights. Neither suite had failures.

## Astropy

The [7.0.1 and 7.0.2 changelog](https://github.com/astropy/astropy/blob/v7.0.2/CHANGES.rst) describes these fixes. The linked pull requests include the reports. No selected test was skipped or failed unexpectedly. One refraction test was marked as an expected failure in both versions.

| Case | Releases | Broken before → after | Tests passed |
|---|---|---|---|
| [astropy-polar-angle](https://github.com/astropy/astropy/pull/17693) | 7.0.0 → 7.0.1 | 5/8 → 0/8 | 14 → 15 |
| [astropy-refraction-units](https://github.com/astropy/astropy/pull/17742) | 7.0.1 → 7.0.2 | 4/9 → 0/9 | 41 → 41 |
| [astropy-masked-limit](https://github.com/astropy/astropy/pull/17927) | 7.0.1 → 7.0.2 | 17/42 → 0/42 | 28 → 44 |
| [astropy-linear-clip](https://github.com/astropy/astropy/pull/17943) | 7.0.1 → 7.0.2 | 8/27 → 0/27 | 118 → 120 |

- At height 10,000 m, a 1 m radius became 1.0000000118134948 m after conversion to spherical coordinates and back. The tests cover the cylindrical representation class.
- Expressing one arcsecond of polar motion in degrees changed the returned refraction coefficient from 0.0001 to 0.0000017453292519943296 radians. The tests cover ERFA functions with quantities. In 7.0.1, `test_apio` supplied both polar motion and refraction in radians.
- Adding a masked 2 to a single pixel of 1 raised the upper display limit to 2. The tests cover the interval module.
- A zero intensity with slope 0.5 and intercept −0.25 gave −0.25 with clipping enabled. The tests cover the stretch module.

## SciPy

I searched the closed issues and fixes listed in the [1.15.0](https://github.com/scipy/scipy/blob/v1.15.0/doc/source/release/1.15.0-notes.rst) and [1.16.0](https://github.com/scipy/scipy/blob/v1.16.0/doc/source/release/1.16.0-notes.rst) release notes.

| Case | Releases | Broken before → after | Tests passed | Skipped |
|---|---|---|---|---|
| [scipy-noncentral-t](https://github.com/scipy/scipy/issues/8344) | 1.14.1 → 1.15.0 | 9/24 → 0/24 | 7 → 76 | 0 → 1 expected failure |
| [scipy-tukey-support](https://github.com/scipy/scipy/issues/21369) | 1.14.1 → 1.15.0 | 8/8 → 0/8 | 3 → 9 | 1 → 1 |
| [scipy-integer-minimum](https://github.com/scipy/scipy/issues/22626) | 1.15.3 → 1.16.0 | 67/117 → 0/117 | 8 → 10 | 0 → 0 |
| [scipy-yule-weights](https://github.com/scipy/scipy/issues/23109) | 1.15.3 → 1.16.0 | 25/48 → 0/48 | 483 → 484 | 6 → 6 |

- For 10 degrees of freedom and noncentrality 3, probabilities 0.001 and 0.002 both came back as 0.0013498980316300946. Replay runs the Cephes test (one pass each). I also ran `pytest --pyargs scipy.special.tests.test_cdflib -k nctdtr` in both environments. These added 6 and 75 passes. The fixed release marks a separate extreme tail case as an expected failure for a Boost bug (980 degrees of freedom, noncentrality 38, argument 1.5).
- For shape 0.25 and scale 1, the reported upper endpoint was infinity instead of 4. Selecting TestTukeyLambda collected nothing on 1.14.1 because the tests changed names. I ran `pytest --pyargs scipy.stats.tests.test_distributions -k 'tukeylambda or tukey_lambda'` separately on both releases. Both skipped [a test for invalid arguments](https://github.com/scipy/scipy/blob/bd239392a3dfe2463db903fb69f4de67ef16ae89/scipy/stats/tests/test_distributions.py#L9577-L9601). The separate [endpoint check](https://github.com/scipy/scipy/blob/bd239392a3dfe2463db903fb69f4de67ef16ae89/scipy/stats/tests/common_tests.py#L136-L151) compared two answers that used the same bounds.
- Adding 2⁵³ to [1] and subtracting it from the minimum left 0. The subtraction happens before replay converts the numbers to doubles so the comparison itself retains the unit difference. The tests cover TestTrimmedStats.
- Halving four unit weights changed the Yule distance from 1 to 0 for the two binary rows in the issue. The [scalar tests](https://github.com/scipy/scipy/blob/8dea1e20fc1ab941ae94e7566fc64ab4465c2bf5/scipy/spatial/tests/test_distance.py#L279-L403) varied weights. The selected `cdist` check used no weights. Both versions marked six combinations as inapplicable. No selected SciPy test had an unexpected failure.

## Worked examples on the pinned versions

I evaluated the setup lines and each example expression directly in its pinned environment. All 15 affected runs missed the independent values. All 15 fixed runs agreed within the case tolerances. The extra runs come from testing three scikit-learn versions for each of two cases.

| Case | Expected | Failed on | Returned | Passed on | Returned |
|---|---:|---|---:|---|---:|
| [xarray-weighted-mean](../../cases/1-xarray-weighted-mean.case) | 1.9922178988326849 | 6a18b1d | 512.0 | f12ea29 | 1.9922178988326849 |
| [pandas-rolling-variance](../../cases/2-pandas-rolling-variance.case) | 0.3333333333333333 | 2.3.3 | 0.3294270831781129 | 3.0.0 | 0.3333333333333333 |
| [sklearn-bayesian-ridge](../../cases/3-sklearn-bayesian-ridge.case) | 0.7843137254901961 | 1.6.1 | 0.7179487179487176 | 1.7.2, 1.8.0 | 0.7843137254901958 |
| [sklearn-median-error](../../cases/4-sklearn-median-error.case) | 1.5 | 1.6.1, 1.7.2 | 1.0 | 1.8.0 | 1.5 |
| [numpy-repeated-axis](../../cases/numpy-repeated-axis.case) | 6 | 2.1.1 | 4.0 | 2.1.2 | 6.0 |
| [numpy-zero-weight](../../cases/numpy-zero-weight.case) | 2 | 2.1.2 | 0.0 | 2.1.3 | 2.0 |
| [astropy-linear-clip](../../cases/astropy-linear-clip.case) | 1 | 7.0.1 | 1.5 | 7.0.2 | 1.0 |
| [astropy-masked-limit](../../cases/astropy-masked-limit.case) | 2 | 7.0.1 | 10.0 | 7.0.2 | 2.0 |
| [astropy-polar-angle](../../cases/astropy-polar-angle.case) | 10 | 7.0.0 | 0.0 | 7.0.1 | 9.999999999999998 |
| [astropy-refraction-units](../../cases/astropy-refraction-units.case) | 0.0002 | 7.0.1 | 9.69627362219072e-10 | 7.0.2 | 0.0002 |
| [scipy-integer-minimum](../../cases/scipy-integer-minimum.case) | 1 | 1.15.3 | 0.0 | 1.16.0 | 1.0 |
| [scipy-noncentral-t](../../cases/scipy-noncentral-t.case) | 0.000005470301138228318 | 1.14.1 | 5.469783222631199e-06 | 1.15.0 | 5.470301138229096e-06 |
| [scipy-tukey-support](../../cases/scipy-tukey-support.case) | 2 | 1.14.1 | inf | 1.15.0 | 2.0 |
| [scipy-yule-weights](../../cases/scipy-yule-weights.case) | 1 | 1.15.3 | 0.0 | 1.16.0 | 1.0 |

The ridge example fixes the starting precisions and takes one update so the slope can be derived by hand. The grid still uses the default stopping criteria. The noncentral t example checks the CDF directly using a normal probability. The polar angle example checks the forward conversion alone so that an inverse conversion cannot cancel its error.

## pandas, statsmodels, scikit-learn and Dask

**Correction.** These historical counts include [RidgeCV](after-v1.md#ridgecv-correction).
Its stored prediction followed the old documentation. We withdrew that example.

Counts are failing inputs before and after the fix. Each case links to the report and patch. The grids include controls. Test counts cover the named upstream tests only.

A clean install and replay of all nine cases gave 320 failures in 565 inputs before the fixes and zero in 565 after. I limited a scratch copy of the runner to two simultaneous processes. The case files and install lists were unchanged. I ran the upstream tests separately so pytest could load project configuration, select focused tests and use fixtures missing from the wheels.

## Independent examples

Each case gives the calculation for one expected value. I ran each example expression directly after its setup in a single-input scratch case, using the hand calculation as the reference and the original tolerance. All nine failed on the affected release and matched on the fixed release. These checks are separate from the 565 inputs above.

| Case | Affected release | Observed | Fixed release | Observed and expected |
|---|---|---:|---|---:|
| Dask cumulative product | 2025.9.2 | 3.75 | 2025.10.0 | 2 |
| Dask lookup | 2026.3.0 | 0 | 2026.6.0 | 13 |
| pandas duration median | 2.3.3 | 1 | 3.0.0 | 5 |
| pandas quantile bins | 2.3.3 | 1 | 3.0.0 | 2 |
| pandas rolling standard error | 2.3.3 | 0.7071067811865476 | 3.0.0 | 0.5 |
| scikit-learn grid score | 1.6.1 | 0.5 | 1.7.0 | 0.75 |
| [RidgeCV prediction (withdrawn)](after-v1.md#ridgecv-correction) | 1.5.2 | -0.5833333333333329 | 1.6.0 | 4.666666666666667 |
| statsmodels equivalence | 0.13.5 | 1.8432597073163945e-9 | 0.14.0 | 0.5 |
| statsmodels adjusted p-value | 0.13.5 | 0.21000000000000002 | 0.14.0 | 0.525 |

## pandas 2.3.3 to 3.0.0

Found in the [3.0 release notes](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html).

| Case | Before | After | First discrepancy |
|---|---:|---:|---|
| [Duration median](../../cases/pandas-duration-median.case) | 51/117 | 0/117 | One second and NaT gave −4611686017.927389 seconds instead of 1. |
| [Quantile bins](../../cases/pandas-quantile-bins.case) | 6/27 | 0/27 | Splitting 0, 1, 2, 3 into thirds put only 0 in the first bin. It should include 1. |
| [Rolling standard error](../../cases/pandas-rolling-sem.case) | 108/117 | 0/117 | For −1 and 0 the result was 0.7071067811865476 instead of 0.5. |

I ran pytest separately with Hypothesis 6.179.0 added to the replay environments. Both wheels lacked `pandas/tests/reshape/data/cut_data.csv`, so one test failed on each first run. I restored that file from each matching Git tag and reran the selection.

    pytest --pyargs pandas.tests.window.test_rolling pandas.tests.groupby.test_reductions pandas.tests.reshape.test_qcut -k 'rolling_sem or median or qcut'

The affected version passed 126 and skipped 8. The fixed version passed 178 and skipped 16. Grouped reductions passed 22 then 42, with all skips here. The qcut module passed 80 then 113. Both versions passed the two rolling SEM tests. The [old test](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L1168-L1175) explicitly expected 0.7071067811865476 for a pair one unit apart. The selection also includes rolling median tests.

## statsmodels 0.13.5 to 0.14.0

| Case | Before | After | First discrepancy |
|---|---:|---:|---|
| [Equivalence of proportions](../../cases/statsmodels-equivalence.case) | 24/32 | 0/32 | With 20 and 30 successes per 100 and a margin of 0.1, the reported p-value was 0.0005045454940480234 instead of 0.49999999999999983. This changes the decision at 5%. |
| [Two-stage false discovery rate](../../cases/statsmodels-fdr-order.case) | 22/108 | 0/108 | For [0.1, 0.5], reversing the list changed the adjusted value for 0.1 from 0.21000000000000002 to 0.525. |

The default pytest `--pyargs` invocation failed at setup on both releases because the statsmodels option `only_slow` was missing. Passing file paths loaded the upstream pytest configuration. From each environment's site-packages directory I ran the equivalent of

    pytest statsmodels/stats/tests/test_multi.py statsmodels/stats/tests/test_proportion.py -k 'test_fdr_bky or test_fdr_twostage or test_equivalence_2indep'

Both affected tests passed. The fixed release passed all three, including the new `test_fdr_twostage`. The [old equivalence test](https://github.com/statsmodels/statsmodels/blob/v0.13.5/statsmodels/stats/tests/test_proportion.py#L832-L841) chose the confidence interval itself as the equivalence bounds. Both one-sided p-values then agree, so selecting the smaller one went unnoticed.

## scikit-learn

Found in the [1.6](https://scikit-learn.org/1.6/whats_new/v1.6.html) and [1.7](https://scikit-learn.org/1.7/whats_new/v1.7.html) release notes.

| Case | Releases | Before | After | First discrepancy |
|---|---|---:|---:|---|
| [RidgeCV prediction scale (withdrawn)](after-v1.md#ridgecv-correction) | 1.5.2 to 1.6.0 | 16/32 | 0/32 | Shifting four zeros up by 5 left the first stored prediction at 0 instead of 5. |
| [GridSearchCV validation weights](../../cases/sklearn-grid-score.case) | 1.6.1 to 1.7.0 | 12/36 | 0/36 | Targets [0, 1] with weights [1, 3] scored 0.5 instead of 0.75 against zero. |

I ran pytest on the installed files under `sklearn/` in each wheel.

- `linear_model/tests/test_ridge.py -k 'ridgecv or ridge_cv'` passed 51 before and 61 after.
- `model_selection/tests/test_search.py -k 'grid_search or sample_weight'` passed 25 before and 28 after.

Both fixed-version test selections initially segfaulted inside SciPy. Setting `OPENBLAS_CORETYPE=Haswell` alone did not help. On our machine they passed on one CPU, with `LOKY_MAX_CPU_COUNT=1 taskset -c 7` before the pytest command. The case programs ran without that workaround.

## Dask

Found in the [Dask changelog](https://docs.dask.org/en/stable/changelog.html).

| Case | Releases | Before | After | First discrepancy |
|---|---|---:|---:|---|
| [Cumulative product](../../cases/dask-cumulative-product.case) | 2025.9.2 to 2025.10.0 | 68/72 | 0/72 | With integer accumulation and chunks of one, [1, 1.5] gave 1.5 instead of 1. |
| [Partitioned lookup](../../cases/dask-lookup-partitions.case) | 2026.3.0 to 2026.6.0 | 13/24 | 0/24 | Two units of product 0 at price 2 gave a total of 2 instead of 4. |

I ran pytest on the installed files under `dask/`.

- `array/tests/test_reductions.py -k cumprod` passed 35 before and 47 after, including nan-aware variants.
- `dataframe/tests/test_dataframe.py -k test_series_map` passed 4 before. The [12 mismatched partition counts](https://github.com/dask/dask/blob/2026.3.0/dask/dataframe/tests/test_dataframe.py#L4805-L4811) were marked as expected failures before executing the lookup. The tests moved to `dataframe/tests/test_map.py` and expanded. With the same filter the fixed version passed 104 with 26 expected failures, including a separate co-aligned lookup problem.

In the first lookup trial, reducing the mapped series in Dask before computing it raised InvalidIndexError on 2026.6.0. The case now materializes the lookup synchronously and sums in pandas to isolate the lookup. The affected version still loses mapped prices, which the sum silently skips.

## Excluded after replay

[xarray 11262](https://github.com/pydata/xarray/issues/11262) reproduced on the reported shape. I used Python 3.11, xarray 2026.2.0, Dask 2026.3.0, NumPy 2.4.3, pandas 3.0.1, h5netcdf 1.8.1 and h5py 3.16.0. I drew 200 × 1500 uniforms with NumPy default_rng seed 42, cast to float32, multiplied by 1000 and wrote HDF5 chunks of 200 × 500. I reopened the file without Dask and with time chunks of 500, then summed cumulatively along time.

The first chunk agreed exactly. In total 179743 of 300000 entries differed. Maximum absolute difference was 1.1875 and maximum relative difference was 1.772002065081324e-6. Against float64 cumulative sums of the stored inputs, maximum absolute errors were 1.162384033203125 eager and 0.43251825869083405 chunked. [Dask 12359](https://github.com/dask/dask/issues/12359) explains the change in addition order. This is floating-point rounding with no demonstrated fix.

## How long pandas gave the wrong rolling standard error

Checked on 26 December 2026. 1.1.5 has no rolling `sem`. Version
[1.2.0](https://pypi.org/project/pandas/1.2.0/) of 26 December 2020 gives
0.7071067811865476 for 0 and 1, and its [own test](https://github.com/pandas-dev/pandas/blob/v1.2.0/pandas/tests/window/test_rolling.py#L884-L891)
expects 0.707107. [3.0.0](https://pypi.org/project/pandas/3.0.0/) of 21 January
2026 gives 0.5. We ran 1.1.5, 1.2.0, 2.3.3 and 3.0.0. For all 38
stable releases from 1.2.0 to 2.3.3 we read the source: each divides by the root
of the count minus `ddof` instead of the count.

```sh
uv run --python 3.9 --with pandas==1.2.0 --with 'numpy<1.24' python -c \
  "import pandas as pd; print(pd.Series([0, 1]).rolling(2).sem().iloc[-1])"
```
