# Standalone test results

These are Linux results. See [macOS and Windows](versions.md#python-on-macos-and-windows)
for two different values on Apple silicon and one unavailable package on Intel Macs.

For the grid runs and upstream checks see the AI agents’ notes for
[NumPy, Astropy and SciPy](../docs/candidates/python.md),
[pandas, statsmodels, scikit-learn and Dask](../docs/candidates/python.md#pandas-statsmodels-scikit-learn-and-dask),
[Boost](../docs/candidates/cpp.md) and [Julia and R](../docs/candidates/julia-r.md).
The [replay logs](../logs/) cover the pinned runs. Some notes report
additional runs for which we kept no separate transcript.

This table covers the 38 cases we kept from the first 39. For the other
results see [eight more in v1.0](../docs/candidates/new-cases.md) and
[three since v1.0](../docs/candidates/after-v1.md#additions).

Each affected version failed the worked example. Each repaired version passed the example and the other inputs. The numbers below are for the worked example. Commit IDs are shortened here. The test headers give the full IDs and a command for a repaired version.

| Case | Affected | Wrong value | Repaired | Result | Date |
|---|---|---:|---|---|---|
| [1-xarray-weighted-mean](1-xarray-weighted-mean.py) | 6a18b1d02329 | 512 | f12ea29d55a6 | Pass (1.9922178988326849) | 2026-12-26 |
| [2-pandas-rolling-variance](2-pandas-rolling-variance.py) | 2.3.3 | 0.3294270831781129 | 3.0.0 | Pass (0.3333333333333333) | 2026-12-26 |
| [pandas-duration-median](pandas-duration-median.py) | 2.3.3 | 1 s | 3.0.0 | Pass (5 s) | 2026-12-26 |
| [pandas-quantile-bins](pandas-quantile-bins.py) | 2.3.3 | 1 | 3.0.0 | Pass (2) | 2026-12-26 |
| [pandas-rolling-sem](pandas-rolling-sem.py) | 2.3.3 | 0.7071067811865476 | 3.0.0 | Pass (0.5) | 2026-12-26 |
| [3-sklearn-bayesian-ridge](3-sklearn-bayesian-ridge.py) | 1.6.1 | 0.7179487179487176 | 1.7.2, 1.8.0 | Pass (0.7843137254901958) | 2026-12-26 |
| [4-sklearn-median-error](4-sklearn-median-error.py) | 1.6.1, 1.7.2 | 1 | 1.8.0 | Pass (1.5) | 2026-12-26 |
| [sklearn-grid-score](sklearn-grid-score.py) | 1.6.1 | 0.5 | 1.7.0 | Pass (0.75) | 2026-12-26 |
| [astropy-linear-clip](astropy-linear-clip.py) | 7.0.1 | 1.5 | 7.0.2 | Pass (1) | 2026-12-26 |
| [astropy-masked-limit](astropy-masked-limit.py) | 7.0.1 | 10 | 7.0.2 | Pass (2) | 2026-12-26 |
| [astropy-polar-angle](astropy-polar-angle.py) | 7.0.0 | 0 nrad | 7.0.1 | Pass (9.999999999999998 nrad) | 2026-12-26 |
| [astropy-refraction-units](astropy-refraction-units.py) | 7.0.1 | 9.69627362219072e-10 rad | 7.0.2 | Pass (0.0002 rad) | 2026-12-26 |
| [dask-cumulative-product](dask-cumulative-product.py) | 2025.9.2 | 3.75 | 2025.10.0 | Pass (2) | 2026-12-26 |
| [dask-lookup-partitions](dask-lookup-partitions.py) | 2026.3.0 | `[NaN, NaN]`, 0 cents | 2026.6.0 | Pass (`[11, 2]`, 13 cents) | 2026-12-26 |
| [numpy-repeated-axis](numpy-repeated-axis.py) | 2.1.1 | `4+0j` | 2.1.2 | Pass (`6-2j`) | 2026-12-26 |
| [numpy-zero-weight](numpy-zero-weight.py) | 2.1.2 | 0 | 2.1.3 | Pass (2) | 2026-12-26 |
| [scipy-integer-minimum](scipy-integer-minimum.py) | 1.15.3 | 0 after subtracting 2⁵³ | 1.16.0 | Pass (1) | 2026-12-26 |
| [scipy-noncentral-t](scipy-noncentral-t.py) | 1.14.1 | 5.469783222631199e-6 | 1.15.0 | Pass (5.470301138229096e-6) | 2026-12-26 |
| [scipy-tukey-support](scipy-tukey-support.py) | 1.14.1 | +∞ | 1.15.0 | Pass (2) | 2026-12-26 |
| [scipy-yule-weights](scipy-yule-weights.py) | 1.15.3 | 0 | 1.16.0 | Pass (1) | 2026-12-26 |
| [statsmodels-equivalence](statsmodels-equivalence.py) | 0.13.5 | 1.8432597073163945e-9 | 0.14.0 | Pass (0.5) | 2026-12-26 |
| [statsmodels-fdr-order](statsmodels-fdr-order.py) | 0.13.5 | 0.21000000000000002 | 0.14.0 | Pass (0.525) | 2026-12-26 |
| [5-boost-histogram-merge](5-boost-histogram-merge.cpp) | 18b544c6adc3 | 1.6666666666666667 | f9920135c515 | Pass (2) | 2026-12-26 |
| [boost-histogram-circular](boost-histogram-circular.cpp) | 5f7828d24c5e | 2 | 980e774cee40 | Pass (3) | 2026-12-26 |
| [boost-histogram-unsigned](boost-histogram-unsigned.cpp) | f9017f946845 | 3 | 865fe36e5f11 | Pass (-1) | 2026-12-26 |
| [boost-math-binomial](boost-math-binomial.cpp) | e52e4c485f32 | 0 | b8c1f01dde84 | Pass (1) | 2026-12-26 |
| [boost-math-gamma](boost-math-gamma.cpp) | e52e4c485f32 | 0 | b8c1f01dde84 | Pass (2) | 2026-12-26 |
| [boost-math-hypergeometric](boost-math-hypergeometric.cpp) | e52e4c485f32 | 1 | b8c1f01dde84 | Pass (-2) | 2026-12-26 |
| [boost-math-inverse-gaussian](boost-math-inverse-gaussian.cpp) | cd27c0bbb55d | 12 | faab8e6ce7d7 | Pass (18) | 2026-12-26 |
| [boost-math-mad](boost-math-mad.cpp) | 7ce0570e4475 | 2 | 0852c16a2a23 | Pass (1) | 2026-12-26 |
| [julia-integer-mean](julia-integer-mean.jl) | 542f57eabb86 | -4.611686018427388e18 | 97c743d14951 | Pass (4.611686018427388e18) | 2026-12-26 |
| [julia-quantile-shape](julia-quantile-shape.jl) | ad4a0cd12d0a | 4 | e14c8f8ec37f | Pass (3) | 2026-12-26 |
| [julia-quantile-width](julia-quantile-width.jl) | bb7063d77a47 | -32768 | 35ca0a0fc9de | Pass (0) | 2026-12-26 |
| [julia-range-mean](julia-range-mean.jl) | a88ae4f3bb1a | 2.305843009213694e18 | b8ea3d20eae9 | Pass (-6.917529027641082e18) | 2026-12-26 |
| [r-array-variance](r-array-variance.R) | 1855ccdbcda6 | 2.5 | fdab1bc6d295 | Pass (1.6666666666666665) | 2026-12-26 |
| [r-frequency-variance](r-frequency-variance.R) | d4bbd78689dd | 2 | b121ae781446 | Pass (1.3333333333333333) | 2026-12-26 |
| [r-mad-subset](r-mad-subset.R) | 9e3c8acdd055 | 3 | b72d43881db5 | Pass (1) | 2026-12-26 |
| [r-mixed-addition](r-mixed-addition.R) | e93156780b17 | 2 | 9f09f2977008 | Pass (2.5) | 2026-12-26 |
