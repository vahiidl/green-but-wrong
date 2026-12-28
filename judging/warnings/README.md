| Label | Library | Version | Function | Result | Expected |
|---|---|---|---|---:|---:|
| w01 | scikit-learn | 1.10.0 | `KBinsDiscretizer.fit_transform` | `0.0` | `1.0` |
| w02 | Astropy | 8.0.3 | `get_body_barycentric_posvel` | `0.003146136314492224` | `0.0031388186801313786` |
| w03 | statsmodels | 0.15.0 | `mackinnoncrit` | `-4.5278525` | `-4.5004` |
| w04 | statsmodels | 0.15.0 | `combine_effects` | `0` | `0.9` |
| w06 | Astropy | 8.0.3 | `thermodynamic_temperature` | `inf` | `3.2645524726985584e277` |
| w07 | xarray | 2026.12.0 | `DataArray.integrate` | `-78.5` | `433.5` |
| w08 | xarray | 2026.12.0 | `open_dataset` | `0.0` | `1.0` |
| w09 | Astropy | 8.0.3 | `doppler_relativistic` | `74.07770150728935` | `89.94` |
| w11 | scikit-learn | 1.10.0 | `DBSCAN.fit_predict` | `1` | `8` |
| w12 | SciPy | 1.18.1 | `invwishart.entropy` | `-3.0917913565926955` | `-4.131083711786845` |
| w13 | SciPy | 1.18.1 | `differential_evolution` | `22.973600733006375` | `1.101685819126364` |
| w15 | SciPy | 1.18.1 | `fisk.sf` | `0.0` | `1e-20` |
| w16 | scikit-learn | 1.10.0 | `permutation_test_score` | `0.015` | `1.0` |
| w17 | statsmodels | 0.15.0 | `NegativeBinomial.inverse` | `900719925474099.2` | `1e15` |
| w19 | SciPy | 1.18.1 | `interp1d` | `10.000000000000002` | `10.0` |
| w20 | xarray | 2026.12.0 | `open_dataset` | `2.0` | `1.0` |
| w21 | SciPy | 1.18.1 | `barnard_exact` | `0.04284667968749999` | `0.0428468017358812` |
| w23 | Astropy | 8.0.3 | `SkyCoord.icrs` | `162.54424302521895` | `162.268508642` |
| w24 | SciPy | 1.18.1 | `expm` | `54.59815003317238` | `54.598150033144236` |
| w25 | statsmodels | 0.15.0 | `multinomial_proportions_confint` | `nan` | `0.01888689` |
| w26 | statsmodels | 0.15.0 | `maxabs` | `254` | `2` |
| w27 | SciPy | 1.18.1 | `comb` | `nan` | `0.0` |
| w28 | NumPy | 2.5.5 | `corrcoef` | `1.0` | `nan` |
| w29 | pandas | 3.1.2 | `Series.std` | `2.2212131752187e-16` | `0.0` |

<details>
<summary>How the two AI readers chose the warnings</summary>

### [Reader 1](../reader-1.csv)

I screened all 832 titles from September 2026 onward, including one Dask title that needed no further reading.
I opened 259 issues and classified 104 as real, 19 as false alarms, 45 as unclear and 91 as left out.
Both sides reached 16 before the project cap, so I stopped at September.

I counted a silent wrong value even when another example crashed. I checked short calls and PyPI releases by reading only.
I marked xarray #11899 unclear because the fix covered only unreleased indices, leaving the grouped sum unresolved.
I followed the false alarm decision on statsmodels #10271 with reservations. The reply discusses p-values while the report concerns critical values.

#### August 2026

I screened 165 titles and opened 55 issues. The only Dask title concerned security.
I found 18 real errors, 5 false alarms, 5 unclear cases and 27 to leave out.
All 18 real errors and 4 false alarms have a short Linux example by inspection.
For statsmodels #10126 I could not establish that the large coefficient changes on Windows would occur on Linux.

NumPy #32446 relied on the rounding explanation in #32445. I followed that decision despite the finite correlation for constant inputs.
I followed the ruling on Astropy #20259 with reservations. The explanation covers initialization while the example assigns a value.
For pandas #66697 the original pull request was unavailable. I checked the [merged fix](https://github.com/pandas-dev/pandas/commit/0bb98850fecddc5cc318841904d715f5d2f2b5ae) and follow-up tests.

### [Reader 2](../reader-2.csv)

I screened 832 titles from September through December 2026. With 13 false alarms, I added all 165 August titles.
Of 997 titles, I opened 267 issues. I found 112 real errors, 18 false alarms and 51 unclear decisions. I left out 86.
Both Dask titles fell outside scope. Counts precede the four per project limit.

I counted returned indices and counts as numbers. I checked short examples and PyPI releases by reading only.
I used the issue link where no comment or pull request explained closure.
NumPy #32446 relies on a linked rounding explanation. I followed the decision on statsmodels #10271 despite doubts about repeated coefficients.

</details>
