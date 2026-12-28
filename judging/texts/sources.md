# Sources

Each row uses the tag in the second column. Documentation lines refer to the
API page’s docstring or to the named guide. For frame defaults, HTML lines
refer to the versioned API page. Test lines refer to files at the same tag.
The warning opens the test. For each explanation, omit the last paragraph
to see the text used in the [trial](../README.md#check-the-warning-scores).

| Warning | Project tag | Documentation | Tests |
| --- | --- | --- | --- |
| [w01](../warnings/w01/test.py) · [facts](w01/facts.md) · [free](w01/free.md) | scikit-learn 1.10.0 | `KBinsDiscretizer`, `sklearn/preprocessing/_discretization.py` 25–63, 104–110, 132–137 | `sklearn/preprocessing/tests/test_discretization.py` 463–507, 525–541 |
| [w02](../warnings/w02/test.py) · [facts](w02/facts.md) · [free](w02/free.md) | Astropy v8.0.3 | `get_body_barycentric_posvel`, `astropy/coordinates/solar_system.py` 337–365. Solar System Ephemerides, `docs/coordinates/solarsystem.rst` 6–14, 22–26, 142–190 | `astropy/coordinates/tests/test_solar_system.py` 270–325 |
| [w03](../warnings/w03/test.py) · [facts](w03/facts.md) · [free](w03/free.md) | statsmodels v0.15.0 | `mackinnoncrit`, `statsmodels/tsa/adfvalues.py` 415–453. MacKinnon, Critical Values for Cointegration Tests, Appendix equation A.1 and Table 2 | `statsmodels/tsa/tests/test_adfvalues.py` 19–27 |
| [w04](../warnings/w04/test.py) · [facts](w04/facts.md) · [free](w04/free.md) | statsmodels v0.15.0 | `combine_effects` and `_fit_tau_iterative`, `statsmodels/stats/meta_analysis.py` 579–609, 707–733. DerSimonian and Kacker, Appendix 8 | `statsmodels/stats/tests/test_meta.py` 262–270, 292–316 |
| [w06](../warnings/w06/test.py) · [facts](w06/facts.md) · [free](w06/free.md) | Astropy v8.0.3 | `thermodynamic_temperature`, `astropy/units/equivalencies.py` 695–732 | `astropy/units/tests/test_equivalencies.py` 745–752 |
| [w07](../warnings/w07/test.py) · [facts](w07/facts.md) · [free](w07/free.md) | xarray v2026.12.0 | `DataArray.integrate`, `xarray/core/dataarray.py` 5831–5875 | `xarray/tests/test_dataset.py` 8633–8682 |
| [w08](../warnings/w08/test.py) · [facts](w08/facts.md) · [free](w08/free.md) | xarray v2026.12.0 | `open_dataset`, `xarray/backends/api.py` 434–473 | `xarray/tests/backends/test_file_manager.py` 374–394, 415–444 |
| [w09](../warnings/w09/test.py) · [facts](w09/facts.md) · [free](w09/free.md) | Astropy v8.0.3 | `doppler_relativistic`, `astropy/units/equivalencies.py` 451–484 | `astropy/units/tests/test_equivalencies.py` 78–111, 131–142 |
| [w11](../warnings/w11/test.py) · [facts](w11/facts.md) · [free](w11/free.md) | scikit-learn 1.10.0 | `DBSCAN`, `sklearn/cluster/_dbscan.py` 200–240, 278–321 | `sklearn/cluster/tests/test_dbscan.py` 52–72, 382–408 |
| [w12](../warnings/w12/test.py) · [facts](w12/facts.md) · [free](w12/free.md) | SciPy v1.18.1 | `stats.invwishart`, `scipy/stats/_multivariate.py` 3301–3368 | `scipy/stats/tests/test_multivariate.py` 2760–2837 |
| [w13](../warnings/w13/test.py) · [facts](w13/facts.md) · [free](w13/free.md) | SciPy v1.18.1 | `optimize.differential_evolution`, `scipy/optimize/_differentialevolution.py` 33–40, 99–102, 130–138, 163–188, 300–314 | `scipy/optimize/tests/test__differential_evolution.py` 246–259, 431–440 |
| [w15](../warnings/w15/test.py) · [facts](w15/facts.md) · [free](w15/free.md) | SciPy v1.18.1 | `stats.fisk`, `scipy/stats/_continuous_distns.py` 1361–1402 | `scipy/stats/tests/test_continuous_basic.py` 110–150, 636–647, 853–860. `scipy/stats/tests/test_distributions.py` 8175–8194 |
| [w16](../warnings/w16/test.py) · [facts](w16/facts.md) · [free](w16/free.md) | scikit-learn 1.10.0 | `permutation_test_score`, `sklearn/model_selection/_validation.py` 1476–1492, 1526–1543, 1586–1597 | `sklearn/model_selection/tests/test_validation.py` 817–880 |
| [w17](../warnings/w17/test.py) · [facts](w17/facts.md) · [free](w17/free.md) | statsmodels v0.15.0 | `NegativeBinomial.inverse`, `statsmodels/genmod/families/links.py` 1218–1227, 1257–1273 | `statsmodels/genmod/families/tests/test_link.py` 26–42, 61–85 |
| [w19](../warnings/w19/test.py) · [facts](w19/facts.md) · [free](w19/free.md) | SciPy v1.18.1 | `interpolate.interp1d`, `scipy/interpolate/_interpolate.py` 190–228 | `scipy/interpolate/tests/test_interpolate.py` 200–222, 244–252 |
| [w20](../warnings/w20/test.py) · [facts](w20/facts.md) · [free](w20/free.md) | xarray v2026.12.0 | `open_dataset`, `xarray/backends/api.py` 434–473. `Dataset.persist`, `xarray/core/dataset.py` 909–938 | `xarray/tests/test_dask.py` 1044–1058. `xarray/tests/backends/test_file_manager.py` 659–685 |
| [w21](../warnings/w21/test.py) · [facts](w21/facts.md) · [free](w21/free.md) | SciPy v1.18.1 | `stats.barnard_exact`, `scipy/stats/_hypotests.py` 1017–1053, 1070–1139 | `scipy/stats/tests/test_hypotests.py` 1242–1301, 1328–1338 |
| [w23](../warnings/w23/test.py) · [facts](w23/facts.md) · [free](w23/free.md) | Astropy v8.0.3 | `HeliocentricTrueEcliptic`, `astropy/coordinates/builtin_frames/ecliptic.py` 213–225 and `api/astropy.coordinates.HeliocentricTrueEcliptic.html` 2883–2888. `api/astropy.coordinates.ICRS.html` 2828–2836. Solar System Ephemerides, `docs/coordinates/solarsystem.rst` 22–26 | `astropy/coordinates/tests/accuracy/test_ecliptic.py` 196–254 |
| [w24](../warnings/w24/test.py) · [facts](w24/facts.md) · [free](w24/free.md) | SciPy v1.18.1 | `linalg.expm`, `scipy/linalg/_matfuncs.py` 211–241 | `scipy/linalg/tests/test_matfuncs.py` 779–808 |
| [w25](../warnings/w25/test.py) · [facts](w25/facts.md) · [free](w25/free.md) | statsmodels v0.15.0 | `multinomial_proportions_confint`, `statsmodels/stats/proportion.py` 320–361, 386–387. Goodman, On Simultaneous Confidence Intervals for Multinomial Proportions | `statsmodels/stats/tests/test_proportion.py` 136–160. `statsmodels/stats/tests/results/results_multinomial_proportions.py` 53–70 |
| [w26](../warnings/w26/test.py) · [facts](w26/facts.md) · [free](w26/free.md) | statsmodels v0.15.0 | `maxabs`, `statsmodels/tools/eval_measures.py` 136–158 | `statsmodels/tools/tests/test_eval_measures.py` 33–37, 65–66 |
| [w27](../warnings/w27/test.py) · [facts](w27/facts.md) · [free](w27/free.md) | SciPy v1.18.1 | `special.comb`, `scipy/special/_basic.py` 2603–2649 | `scipy/special/tests/test_basic.py` 1542–1550, 1567–1572, 1581–1595 |
| [w28](../warnings/w28/test.py) · [facts](w28/facts.md) · [free](w28/free.md) | NumPy v2.5.5 | `corrcoef`, `numpy/lib/_function_base_impl.py` 2914–2961 | `numpy/lib/tests/test_function_base.py` 2535–2574 |
| [w29](../warnings/w29/test.py) · [facts](w29/facts.md) · [free](w29/free.md) | pandas v3.1.2 | `Series.std`, `pandas/core/series.py` 9940–9978 | `pandas/tests/reductions/test_stat_reductions.py` 176–204 |
