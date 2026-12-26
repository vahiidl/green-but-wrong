# Second pass, reader B: Claude Opus 5.6, eight new cases

Test files are read at the commit just before the fix. If two old tests answer differently, the main answer belongs to the one closest to the error. The other has its own row, marked "(second)". Second rows are not counted in the main totals.

`missing coverage` is used only when no test runs the faulty code, as in my first file.

| Case | Answer | Assertion | Labels | Evidence | Smallest change | Sure |
|---|---|---|---|---|---|---|
| mdanalysis-speed | accepted | [test_units.py#L139](https://github.com/MDAnalysis/mdanalysis/blob/19e675b35f207a7e3769700f1466ce0a6d1605c7/testsuite/MDAnalysisTests/utils/test_units.py#L139), compared at [test_units.py#L79-L81](https://github.com/MDAnalysis/mdanalysis/blob/19e675b35f207a7e3769700f1466ce0a6d1605c7/testsuite/MDAnalysisTests/utils/test_units.py#L79-L81) | incorrect oracle | One femtosecond is 0.001 ps, so 1 A/fs is 1000 A/ps. The test expects 0.001, which is what 2.9.0 returns. | Change `(1, "A/fs", "A/ps", 1e-3)` to `(1, "A/fs", "A/ps", 1e3)` and run only that set. The sets for `A/ms` and `A/us` have the same error and fail after the fix. | yes |
| pvlib-sunrise | accepted | [test_solarposition.py#L908](https://github.com/pvlib/pvlib-python/blob/3e903d3662525a2fb9b7cc0b8248508c99a13f5d/tests/test_solarposition.py#L908) | oracle anchoring | The test runs all 24 hours of a day in US/Eastern and compares two calls of the same function. On 0.15.2 the last five hours give the sunrise of the next day in both calls. | After `rst_us` is computed add `assert (rst_ns['sunrise'].dt.date == index_ns.date).all()`. Only the `US/Eastern` set fails. | no, the main answer depends on which test counts as closest |
| pvlib-sunrise (second) | never tried | [test_solarposition.py#L181](https://github.com/pvlib/pvlib-python/blob/3e903d3662525a2fb9b7cc0b8248508c99a13f5d/tests/test_solarposition.py#L181) | coincidental correctness | The times are midnight in MST, which is the same day in UTC, so the result is right. At 18:00 MST the function returns the next day. | In the second call of `test_sun_rise_set_transit_spa` pass `expected_rise_set_spa.index + pd.Timedelta(hours=18)`, then set `result.index = expected_rise_set_spa.index`. | yes |
| geocat-vapor-slope | accepted | [test_meteorology.py#L621-L623](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L621-L623) | incorrect oracle, common source | Incorrect oracle: The stored array is 0.05% below equation 13 of FAO 56, which has 4098. Common source: The array was made by [test_satvpr_slope_fao56.ncl](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/ncl_tests/test_satvpr_slope_fao56.ncl#L3) with the NCL function, which has the same wrong 4096: [crop.ncl#L456-L463](https://github.com/NCAR/ncl/blob/8f9e9476281cc6f6d9d12eaa78729c7003ca24b7/ni/src/examples/gsun/crop.ncl#L456-L463). | In `test_numpy_input` compare with `ncl_gt * 4098 / 4096` instead of `ncl_gt`. | yes |
| geocat-vapor-slope (second) | accepted | [test_meteorology.py#L628](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L628) | tolerance masking | The expected 0.142793 is right and has six decimals. The wrong value 0.142723 is off by 0.00007 and passes the limit of 0.005, but not a limit of 0.000001. The right value passes both. | In `test_float_input` change `atol=0.005` to `rtol=0, atol=1e-6`. | yes |
| distributions-truncated-quantile | accepted | [truncate.jl#L94](https://github.com/JuliaStats/Distributions.jl/blob/625104475541b6774c3a452facae7e7a989c0fdc/test/truncate.jl#L94) | oracle anchoring | The test compares `quantile(d, 1)` with `quantile(d, Float32(1.0))`, which is the same function. For `NormalCanon(-1.0, 2.5)` cut to 3 to 5 both are infinite on 0.25.95, and the test passes. | After this line add `@test quantile(d, 1) <= maximum(d)`. | yes |
| scanpy-group-scores | never tried | [test_rank_genes_groups_logreg.py#L19](https://github.com/scverse/scanpy/blob/48432f5107f7d92d247fad6a40a7154819405e19/scanpy/tests/test_rank_genes_groups_logreg.py#L19) | coincidental correctness | Without `groups` the groups are in the order of the categories, so the row number fits. With Two, Zero, One the names of the groups are mixed up on 1.9.3. The unused part is the option `groups` with `logreg`. | At the end of `test_rank_genes_groups_with_renamed_categories` add `sc.tl.rank_genes_groups(adata, 'blobs', method=method, groups=['Two', 'Zero', 'One'])` and `assert adata.uns['rank_genes_groups']['names'][0].tolist() == ('0', '1', '3')`. Only the `logreg` set fails. | answer yes, label no |
| performance-nagelkerke | never tried | [test-r2_nagelkerke.R#L16](https://github.com/easystats/performance/blob/9d7d96865cef1fbf5514fc55a829a4186b97bb0d/tests/testthat/test-r2_nagelkerke.R#L16) | coincidental correctness | The data have no missing values, so both models use the same rows and the result is right. With six missing predictors the function returns 0.324 instead of 0.125. | After this line add `h2 <- housing; h2$Cont[1:6] <- NA; h3 <- na.omit(h2); m2 <- MASS::polr(Sat ~ Infl + Type + Cont, weights = Freq, data = h2); m3 <- MASS::polr(Sat ~ Infl + Type + Cont, weights = Freq, data = h3); expect_equal(r2_nagelkerke(m2), r2_nagelkerke(m3), tolerance = 1e-3)`. | yes |
| stan-math-189 | accepted | [log_falling_factorial_test.cpp#L8](https://github.com/stan-dev/math/blob/c3ce8cea2ff99c98d97e4f7e1f795e35cca7ace4/test/unit/math/prim/scal/fun/log_falling_factorial_test.cpp#L8) | incorrect oracle | The falling factorial of 4 with 3 factors is 4 × 3 × 2 = 24. The test expects the logarithm of 4, which is what the faulty code gives. | Change `std::log(4.0)` to `std::log(24.0)` and delete line 9. Line 9 expects the logarithm of 0.25 for 3 and 4, where the repaired function throws an error. | yes |
| mlpack-batch-norm | never tried | [ann_layer_test.cpp#L3646](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3646), called from [ann_layer_test.cpp#L3652-L3656](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3652-L3656) | coincidental correctness | The test trains, saves, loads and compares predictions, but after its five steps all scales are still 1 and all shifts 0. [Loading resets them](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L66-L70) to the same 1 and 0, so the output is right. With saved shifts of 5 and 7 the loaded layer predicts 0 and 0 at the running mean. | In `ANNLayerSerializationTest`, after `model.Train(input, output, opt);`, add `model.Parameters() += 0.1;`. The expected values are computed after that line and need no change. | yes |

The function in stan-math-189 is `log_falling_factorial`. [It subtracts `lgamma(n + 1)`](https://github.com/stan-dev/math/blob/c3ce8cea2ff99c98d97e4f7e1f795e35cca7ace4/stan/math/prim/scal/fun/log_falling_factorial.hpp#L42) instead of `lgamma(x - n + 1)`. `falling_factorial` calls it and has the same error.

## Counts

| Answer | Cases |
|---|---|
| accepted | 5 |
| never tried | 3 |
| rejected, never looked at, unclear | 0 |

| Label | Main rows | Second rows |
|---|---|---|
| incorrect oracle | 3 | 0 |
| oracle anchoring | 2 | 0 |
| coincidental correctness | 3 | 1 |
| common source | 1 | 0 |
| tolerance masking | 0 | 1 |

The two second rows are pvlib-sunrise, never tried, and geocat-vapor-slope, accepted. No row has another label or `unknown`.

## What I ran

Every change fails on the affected version and passes on the repaired one. The old assertions pass on the affected version.

| Case | Affected | Repaired | How |
|---|---|---|---|
| mdanalysis-speed | 2.9.0 | 2.10.0 | Old test file, changed |
| pvlib-sunrise, both rows | 0.15.2 | 0.16.2 | Old test file, changed |
| geocat-vapor-slope, both rows | 2026.4.0 | The file from the merge commit | Same comparisons in a script. There is no release with the fix yet. |
| distributions-truncated-quantile | 0.25.95 | 0.25.96 | Same comparison in a script, for the distributions of the old test |
| scanpy-group-scores | 1.9.3 | 1.9.4 | Old test file, changed |
| performance-nagelkerke | Commit before the fix | Merge commit | Same comparisons in a script |
| stan-math-189 | Commit before the fix | Merge commit | Values printed by a small program, the old test itself was not built |
| mlpack-batch-norm | Commit before the fix | Merge commit | Old test and its helper copied into a small program, unchanged and changed |

- **distributions-truncated-quantile:** I left out `StudentizedRange`. Of the others, the added line fails for 60 distributions on 0.25.95 and for none on 0.25.96. Many of the 60 are too large only by rounding.
- **pvlib-sunrise:** A third test, [test_location.py#L351](https://github.com/pvlib/pvlib-python/blob/3e903d3662525a2fb9b7cc0b8248508c99a13f5d/tests/test_location.py#L351), runs 23:00 MST and checks only the column names. Its answer would be `never looked at`.
- **mlpack-batch-norm:** Each step uses one row, so the normalized values are 0 and the scales get no gradient. The shifts start at 0, where the ReLU layer after them has slope 0, so they get none either. The layer normalization test uses the same helper and passes on both revisions, also with the added line. I did not open the case file, logs or notes of this repository for this case.

## Where the definitions leave room

- **Closest test:** For pvlib-sunrise the test with independent values never uses an evening. The test that uses evenings has no independent values. I took the second as the main one, because the wrong result really meets its assertion.
- **Common source:** In mdanalysis-speed one commit added [the factor](https://github.com/MDAnalysis/mdanalysis/commit/1f082ec7641172bf40ff160e32e449aef7adb2ab) for `A/fs` and the expected number. In stan-math-189 the function and its test also came in one commit. That does not show how the numbers were found, so I did not give the label.
- **Missing coverage and coincidental correctness:** They overlap again in scanpy-group-scores, where the faulty line runs and only an option is unused.
