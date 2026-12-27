# Numerical bugs in Python projects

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
