# Do I have one of these Python versions?

Find your package below. **Compare the entire version on each row.**
For example, NumPy 2.1.2 gave the wrong weighted quantile but passed the
repeated-axis FFT test.

- **Wrong** means we saw the error on that input. Check whether you make the
  same call. Having the package alone says nothing about your result.
- **Repaired** means that example passed. Other inputs can still fail.
- **Any other version** means **not tested by us in this comparison**, even
  between two listed versions. A Git commit tells us nothing about a release
  number. Follow the test link for the full commit and the commands.
- **No package listed** means no case here. This covers only the Python examples
  in [our small collection](README.md). A missing match gives no assurance.

## Compare a list locally

Activate your Python environment and run this from the repository root in Bash on Linux.
Replace `python -m pip freeze` with `cat requirements.txt` for a file.
Only plain `name==version` lines count. The command skips ranges, comments,
URLs and environment markers. It reads the list locally.

```bash
printf 'Only listed cases. Any other version = not tested by us in this comparison.\n'
printf 'Package|Yours|Wrong|Repaired|Function and example (test)\n'
python -m pip freeze | grep -E '^[a-zA-Z0-9._-]+==[a-zA-Z0-9.!+_-]+$' |
  tr '[:upper:]_' '[:lower:]-' | tr -s '=' '|' | LC_ALL=C sort |
  LC_ALL=C join -t '|' - <(grep -E '^[a-z0-9][a-z0-9-]*[|]' cases/versions.md)
```

This selects by package name. Read **Yours** against **Wrong** and
**Repaired** for each input. If you see only the headings, check for errors
and make sure your list has plain pins for packages below.

## Versions from the test headers

<!-- Maintainers: add the example in scicheck/versions.blood. In scicheck/,
run blood run scicheck.versions.main and replace the rows below the divider. -->

Package|Wrong|Repaired|Function and example (opens the test)
---|---|---|---
astropy|7.0.0|7.0.1|[represent_as from cylindrical to spherical at radius 1 m and height 10⁸ m](astropy-polar-angle.py)
astropy|7.0.1|7.0.2|[LinearStretch with slope 2 and clipping on pixel 0.75](astropy-linear-clip.py)
astropy|7.0.1|7.0.2|[MinMaxInterval.get_limits on 1, 2, 10 with 10 masked](astropy-masked-limit.py)
astropy|7.0.1|7.0.2|[erfa.ufunc.apio with Astropy quantities, polar motion 1 arcsec and refraction 0.0002 rad](astropy-refraction-units.py)
dask|2025.9.2|2025.10.0|[cumprod on 1.5, 2.5 in separate chunks with an int64 accumulator](dask-cumulative-product.py)
dask|2026.3.0|2026.6.0|[Series.map on product IDs 2, 0 with prices 2, 5, 11 split across two partitions](dask-lookup-partitions.py)
geocat-comp|commit 59122e9|commit f862408|[saturation_vapor_pressure_slope at 68 °F](geocat-vapor-slope.py)
mdanalysis|2.9.0|2.10.0|[units.convert from 1 Å/fs to Å/ps](mdanalysis-speed.py)
numpy|2.1.1|2.1.2|[fft.rfftn on a 2 × 2 array of ones with axes (0, 0, 1) and lengths (2, 4, 2)](numpy-repeated-axis.py)
numpy|2.1.2|2.1.3|[quantile at zero on 0, 1, 2 with weights 0, 0, 1 and inverted CDF](numpy-zero-weight.py)
pandas|2.3.3|3.0.0|[groupby().median() on 1 s, 9 s and a missing duration](pandas-duration-median.py)
pandas|2.3.3|3.0.0|[qcut on 0, 1, 2, 3 with three bins](pandas-quantile-bins.py)
pandas|2.3.3|3.0.0|[rolling(2).sem() on 0, 1](pandas-rolling-sem.py)
pandas|2.3.3|3.0.0|[rolling(3).var() on 10⁷, 1, 2, 1](2-pandas-rolling-variance.py)
pvlib|0.15.2|0.16.0|[sun_rise_set_transit_spa at 40° N, 80° W on 1 January 2000 at 19:00 UTC−05](pvlib-sunrise.py)
scanpy|1.9.3|1.9.4|[rank_genes_groups with logistic regression on groups of size 2, 4, 8 in reverse order](scanpy-group-scores.py)
scikit-learn|1.5.2|1.6.0|[RidgeCV stored predictions for targets 5, 5, 5, 6 with an intercept](sklearn-ridge-scale.py)
scikit-learn|1.6.1, 1.7.2|1.8.0|[median_absolute_error on errors 1, 2 with weights 1, 1](4-sklearn-median-error.py)
scikit-learn|1.6.1|1.7.0|[GridSearchCV with a zero predictor, targets 0, 1 and validation weights 1, 3](sklearn-grid-score.py)
scikit-learn|1.6.1|1.7.2, 1.8.0|[BayesianRidge.fit with weights 1, 2, 1 and one update](3-sklearn-bayesian-ridge.py)
scipy|1.14.1|1.15.0|[special.nctdtr with one degree of freedom, noncentrality 4 and x = −1](scipy-noncentral-t.py)
scipy|1.14.1|1.15.0|[stats.tukeylambda.support at shape 0.5](scipy-tukey-support.py)
scipy|1.15.3|1.16.0|[cdist with Yule distance and four weights of 0.5](scipy-yule-weights.py)
scipy|1.15.3|1.16.0|[stats.tmin on int64 values 2⁵³ + 1 and 2⁵³ + 3](scipy-integer-minimum.py)
statsmodels|0.13.5|0.14.0|[fdrcorrection_twostage with BKY on p-values 0.5, 0.1](statsmodels-fdr-order.py)
statsmodels|0.13.5|0.14.0|[tost_proportions_2indep with 30/100 and 50/100 at margins ±0.2](statsmodels-equivalence.py)
xarray|commit 6a18b1d02329|commit f12ea29d55a6|[weighted().mean() on 1, 1, 2 with uint8 weights 1, 1, 255](1-xarray-weighted-mean.py)
