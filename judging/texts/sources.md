# Sources

Each row uses the tag in the second column. Documentation lines refer to the
API page’s docstring or to the named guide. For frame defaults, HTML lines
refer to the versioned API page. Test lines refer to files at the same tag.

| Warning | Project tag | Documentation | Tests |
| --- | --- | --- | --- |
| w01 | scikit-learn 1.10.0 | `KBinsDiscretizer`, `sklearn/preprocessing/_discretization.py` 25–63, 104–110, 132–137 | `sklearn/preprocessing/tests/test_discretization.py` 463–507, 525–541 |
| w02 | Astropy v8.0.3 | `get_body_barycentric_posvel`, `astropy/coordinates/solar_system.py` 337–365. Solar System Ephemerides, `docs/coordinates/solarsystem.rst` 6–14, 22–26, 142–190 | `astropy/coordinates/tests/test_solar_system.py` 270–325 |
| w03 | statsmodels v0.15.0 | `mackinnoncrit`, `statsmodels/tsa/adfvalues.py` 415–453. MacKinnon, Critical Values for Cointegration Tests, Appendix equation A.1 and Table 2 | `statsmodels/tsa/tests/test_adfvalues.py` 19–27 |
| w04 | statsmodels v0.15.0 | `combine_effects` and `_fit_tau_iterative`, `statsmodels/stats/meta_analysis.py` 579–609, 707–733. DerSimonian and Kacker, Appendix 8 | `statsmodels/stats/tests/test_meta.py` 262–270, 292–316 |
| w06 | Astropy v8.0.3 | `thermodynamic_temperature`, `astropy/units/equivalencies.py` 695–732 | `astropy/units/tests/test_equivalencies.py` 745–752 |
| w07 | xarray v2026.12.0 | `DataArray.integrate`, `xarray/core/dataarray.py` 5831–5875 | `xarray/tests/test_dataset.py` 8633–8682 |
| w08 | xarray v2026.12.0 | `open_dataset`, `xarray/backends/api.py` 434–473 | `xarray/tests/backends/test_file_manager.py` 374–394, 415–444 |
| w09 | Astropy v8.0.3 | `doppler_relativistic`, `astropy/units/equivalencies.py` 451–484 | `astropy/units/tests/test_equivalencies.py` 78–111, 131–142 |
| w11 | scikit-learn 1.10.0 | `DBSCAN`, `sklearn/cluster/_dbscan.py` 200–240, 278–321 | `sklearn/cluster/tests/test_dbscan.py` 52–72, 382–408 |
| w12 | SciPy v1.18.1 | `stats.invwishart`, `scipy/stats/_multivariate.py` 3301–3368 | `scipy/stats/tests/test_multivariate.py` 2760–2837 |
| w13 | SciPy v1.18.1 | `optimize.differential_evolution`, `scipy/optimize/_differentialevolution.py` 33–40, 99–102, 130–138, 163–188, 300–314 | `scipy/optimize/tests/test__differential_evolution.py` 246–259, 431–440 |
| w15 | SciPy v1.18.1 | `stats.fisk`, `scipy/stats/_continuous_distns.py` 1361–1402 | `scipy/stats/tests/test_continuous_basic.py` 110–150, 636–647, 853–860. `scipy/stats/tests/test_distributions.py` 8175–8194 |
| w16 | scikit-learn 1.10.0 | `permutation_test_score`, `sklearn/model_selection/_validation.py` 1476–1492, 1526–1543, 1586–1597 | `sklearn/model_selection/tests/test_validation.py` 817–880 |
| w17 | statsmodels v0.15.0 | `NegativeBinomial.inverse`, `statsmodels/genmod/families/links.py` 1218–1227, 1257–1273 | `statsmodels/genmod/families/tests/test_link.py` 26–42, 61–85 |
| w19 | SciPy v1.18.1 | `interpolate.interp1d`, `scipy/interpolate/_interpolate.py` 190–228 | `scipy/interpolate/tests/test_interpolate.py` 200–222, 244–252 |
| w20 | xarray v2026.12.0 | `open_dataset`, `xarray/backends/api.py` 434–473. `Dataset.persist`, `xarray/core/dataset.py` 909–938 | `xarray/tests/test_dask.py` 1044–1058. `xarray/tests/backends/test_file_manager.py` 659–685 |
| w21 | SciPy v1.18.1 | `stats.barnard_exact`, `scipy/stats/_hypotests.py` 1017–1053, 1070–1139 | `scipy/stats/tests/test_hypotests.py` 1242–1301, 1328–1338 |
| w23 | Astropy v8.0.3 | `HeliocentricTrueEcliptic`, `astropy/coordinates/builtin_frames/ecliptic.py` 213–225 and `api/astropy.coordinates.HeliocentricTrueEcliptic.html` 2883–2888. `api/astropy.coordinates.ICRS.html` 2828–2836. Solar System Ephemerides, `docs/coordinates/solarsystem.rst` 22–26 | `astropy/coordinates/tests/accuracy/test_ecliptic.py` 196–254 |
| w24 | SciPy v1.18.1 | `linalg.expm`, `scipy/linalg/_matfuncs.py` 211–241 | `scipy/linalg/tests/test_matfuncs.py` 779–808 |
| w25 | statsmodels v0.15.0 | `multinomial_proportions_confint`, `statsmodels/stats/proportion.py` 320–361, 386–387. Goodman, On Simultaneous Confidence Intervals for Multinomial Proportions | `statsmodels/stats/tests/test_proportion.py` 136–160. `statsmodels/stats/tests/results/results_multinomial_proportions.py` 53–70 |
| w26 | statsmodels v0.15.0 | `maxabs`, `statsmodels/tools/eval_measures.py` 136–158 | `statsmodels/tools/tests/test_eval_measures.py` 33–36, 65–66 |
| w27 | SciPy v1.18.1 | `special.comb`, `scipy/special/_basic.py` 2603–2649 | `scipy/special/tests/test_basic.py` 1542–1550, 1567–1572, 1581–1595 |
| w28 | NumPy v2.5.5 | `corrcoef`, `numpy/lib/_function_base_impl.py` 2914–2961 | `numpy/lib/tests/test_function_base.py` 2535–2574 |
| w29 | pandas v3.1.2 | `Series.std`, `pandas/core/series.py` 9940–9978 | `pandas/tests/reductions/test_stat_reductions.py` 176–204 |
