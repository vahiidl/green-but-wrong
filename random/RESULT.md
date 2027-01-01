# What the random inputs showed

The table records the original v1.0 study. We later [withdrew RidgeCV](../docs/candidates/after-v1.md#ridgecv-correction). See also the [rerun of the 49 rules in v1.1](#rerun-of-the-49-rules-in-v11) and [later additions](../docs/candidates/after-v1.md#additions).

39 rules, each tried on the repaired version as described in [METHOD.md](METHOD.md).

- **As written, 19 rules had no failure and 20 failed.** A reviewer broke one of the 19, the Dask lookup, with an input our draws did not contain.
- **A second agent then found eight scopes still too wide.** See [below](#a-second-check).
- **In all, 25 of the 39 scopes changed one by one.** One sentence about [number sizes](#numbers-near-the-limits-of-their-type) was later added for every case. They are the 20 that failed, the Dask lookup, quantile bins, grid score, the Dask cumulative product and the quantile width.
- **After these corrections all 39 had no failure**, with the first seed and with a new one. This says nothing about inputs outside the scope or inputs that were not drawn.
- **Every affected version still breaks its corrected rule.**
- No rule needed an absolute allowance. Even the withdrawn RidgeCV rule passed on the newer release. We found the mistake when we checked the old documentation.

Many scopes said "finite", or nothing about size, where the calculation needs numbers that are not extreme or do not almost cancel. The rule then promised more than the repaired version keeps.

## All rules

Seed 20261226 for "as written", "corrected" and "affected version", seed 20261227 for "new seed". Every column has the same number of pairs. The first run is kept in [first-run.txt](first-run.txt) and the three runs after the corrections in [corrected-run.txt](corrected-run.txt). A failure here is evidence about the scope of our comparison. It does not by itself show an error in the project.

| Rule | Pairs | Failures as written | Corrected | New seed | Affected version | What changed and why |
|---|---:|---:|---:|---:|---:|---|
| astropy-linear-clip | 10,000 | 595 | 0 | 0 | 8,398 | The original scope admitted coefficients outside the pixel type. Pixels and coefficients are now float64. |
| astropy-masked-limit | 10,000 | 0 | 0 | 0 | 3,506 | Nothing. |
| astropy-polar-angle | 10,000 | 90 | 0 | 0 | 4,592 | The original scope admitted coordinates near overflow. Now float64. |
| astropy-refraction-units | 10,000 | 0 | 0 | 0 | 8,275 | Nothing. |
| boost-histogram-circular | 100,000 | 10,979 | 0 | 0 | 80,006 | The original scope admitted the last edge, which starts the next circular period. |
| boost-histogram-merge | 10,000 | 1,110 | 0 | 0 | 8,729 | The original scope said "small" without a number and admitted offsets above 1,000 standard deviations. |
| boost-histogram-unsigned | 100,000 | 0 | 0 | 0 | 15,246 | Nothing. |
| boost-math-binomial | 10,000 | 0 | 0 | 0 | 2,574 | No failure. The tolerance reason no longer needs an allowance. |
| boost-math-gamma | 100,000 | 5,126 | 0 | 0 | 18,197 | The original scope admitted extreme reciprocals and densities. x is now at most 700 times the scale. |
| boost-math-hypergeometric | 100,000 | 11,773 | 0 | 0 | 100,000 | The original scope admitted large populations. Now up to 1,000, with a tolerance of 1e-9 instead of 1e-12. |
| boost-math-inverse-gaussian | 100,000 | 0 | 0 | 0 | 80,514 | Not the scope. The corrected draws leave out ratios near the limit of the type, see [below](#numbers-near-the-limits-of-their-type). |
| boost-math-mad | 10,000 | 125 | 0 | 0 | 9,055 | The original scope admitted shifts of even samples whose midpoint is inexact. An even count now needs whole numbers up to 2^50. |
| dask-cumulative-product | 10,000 | 0 | 0 | 0 | 3,822 | No failure. The scope names the int64 accumulator and the default method. |
| dask-lookup-partitions | 10,000 | 0 | 0 | 0 | 9,448 | The draws omitted identical order and price data. The rule requires independent inputs with different contents, see the [expected failure](https://github.com/dask/dask/pull/12432) in the tests of the fix. The unit is cents. |
| julia-integer-mean | 100,000 | 0 | 0 | 0 | 10,598 | Nothing. |
| julia-quantile-shape | 100,000 | 0 | 0 | 0 | 41,275 | Nothing. |
| julia-quantile-width | 100,000 | 0 | 0 | 0 | 5,472 | No failure. The scope was limited to values of one byte and now covers every signed integer up to 32 bits. |
| julia-range-mean | 100,000 | 0 | 0 | 0 | 37,636 | Nothing. |
| numpy-repeated-axis | 10,000 | 15 | 0 | 0 | 7,600 | The original scope admitted pixels that almost cancel or overflow. The coefficient is now at least a tenth of the pixel sum. |
| numpy-zero-weight | 10,000 | 0 | 0 | 0 | 4,495 | Nothing. |
| pandas-duration-median | 10,000 | 2,114 | 0 | 0 | 6,767 | The original scope admitted medians of half a second at whole-second resolution. The median is now a whole second. |
| pandas-quantile-bins | 10,000 | 0 | 0 | 0 | 1,577 | No failure at first. The values must now stay distinct in float64. |
| pandas-rolling-sem | 10,000 | 3,681 | 0 | 0 | 9,201 | The original scope admitted earlier windows and large offsets. Now one window and at most 100 standard deviations. |
| pandas-rolling-variance | 10,000 | 2,455 | 0 | 0 | 1,377 | The original scope admitted repeated removals, see [pandas 72910](https://github.com/pandas-dev/pandas/issues/72910). Now one earlier value, windows up to 15 and an empirical margin of 1% instead of 0.1%. |
| r-array-variance | 10,000 | 132 | 0 | 0 | 10,000 | The original scope admitted large offsets. Now at most 1,000 standard deviations. |
| r-frequency-variance | 10,000 | 1,384 | 0 | 0 | 9,928 | The original scope admitted large offsets and a single distinct value, for which NA is [intended](https://github.com/HenrikBengtsson/matrixStats/issues/73). Both rules limit offsets. This one also requires at least two distinct values. |
| r-mad-subset | 10,000 | 0 | 0 | 0 | 7,145 | Nothing. |
| r-mixed-addition | 10,000 | 0 | 0 | 0 | 8,668 | Nothing. |
| scipy-integer-minimum | 10,000 | 0 | 0 | 0 | 3,745 | Nothing. |
| scipy-noncentral-t | 10,000 | 279 | 0 | 0 | 2,306 | The original scope admitted extreme tails and noncentralities. Now probabilities from 1e-9 to 1 - 1e-9 and noncentralities up to 10,000. No absolute allowance is needed there. |
| scipy-tukey-support | 10,000 | 2,068 | 0 | 0 | 10,000 | The original scope admitted shapes for which the endpoint rounds, and overflow. Now float64, with a tolerance of 4e-16 instead of 0. |
| scipy-yule-weights | 10,000 | 1,823 | 0 | 0 | 7,214 | The original scope admitted weights whose products vanish or overflow. Now scaled in float64. |
| sklearn-bayesian-ridge | 10,000 | 1,190 | 0 | 0 | 7,658 | The original scope admitted slopes near zero. The correlation is now at least 0.01, offsets are at most 1,000 standard deviations, the priors and starting values are the defaults, and both fits make the same number of updates, at most 300. One listed input was outside this scope and is replaced. |
| sklearn-grid-score | 10,000 | 0 | 0 | 0 | 8,288 | No failure at first. Integer targets can have squares that do not fit their type, see [below](#numbers-near-the-limits-of-their-type). |
| sklearn-median-error | 10,000 | 1,588 | 0 | 0 | 3,320 | The original scope admitted weights whose running sum rounds, such as 0.3. Now whole numbers, up to a total of 2^53, or 2^24 for float32. |
| sklearn-ridge-scale | 10,000 | 2,932 | 0 | 0 | 9,616 | The original scope admitted badly conditioned fits, see [32459](https://github.com/scikit-learn/scikit-learn/issues/32459) and [33020](https://github.com/scikit-learn/scikit-learn/pull/33020). Now float64, more rows than predictors, every nonzero size and the penalty between 1e-6 and 1e6, and a prediction that is not close to zero. |
| statsmodels-equivalence | 10,000 | 0 | 0 | 0 | 9,703 | No failure. The rule says "concluding" instead of "proving". |
| statsmodels-fdr-order | 10,000 | 0 | 0 | 0 | 3,531 | Nothing. |
| xarray-weighted-mean | 10,000 | 2,558 | 0 | 0 | 5,473 | The original scope admitted two counts of 2^62, which total 2^63, outside the signed sum range. The comparison now covers float64 readings, and integers with bounded products. |

The share of failures depends on how we mixed the draws. It is not a probability for real data.

## Checking the comparisons again · 28 December 2026

The table above keeps the [earlier programs and results](https://github.com/vahiidl/green-but-wrong/tree/f56133bde6e57e464258f1a69beb3259032183be/random)
together. With the current programs, run each script with `20261226 corrected`
on both versions and `20261227 corrected` on the repaired version. Each run
below used 10,000 pairs.

| What changed | Failures on the affected version, earlier → now |
|---|---:|
| Bayesian ridge · match update counts even when the second fit stops first, allow 1e-9 relative error | 7,658 → 9,435 |
| Median error · require equal medians with equal whole weights | 3,320 → 3,533 |
| Dask cumulative product · compare every prefix without rounding integers to floats | 3,822 → 3,970 |
| Statsmodels FDR · check length and all positions, including after undefined pairs | 3,531 → 3,531 |
| Astropy linear clip · require the same pixel shape | 8,398 → 8,398 |
| R array variance · check both scalars and apply the spread limit to whole-valued doubles too | 10,000 → 10,000 |

Neither seed gave a failure on the repaired versions. The largest relative
gap for the repaired ridge slopes was below 5e-13. Both the stopping rule and
the tolerance changed, so the count alone cannot separate their effects.
The [chain length check](../docs/candidates/after-v1.md#rdkit--information-in-a-carbon-chain)
covers a later case.

## Rerun of the 49 rules in v1.1

On 28 December 2026 we ran the [samplers at `4556a8a`](https://github.com/vahiidl/green-but-wrong/tree/4556a8a20c80ca5b24088f6d0cbd2aefaea2532d/random)
in the [replay environments](METHOD.md), using the corrected scopes where
the sampler offers a choice. We checked the counts as well as the exit codes.

| Versions in the case files | Seed | Runs with a failed comparison |
|---|---|---:|
| Repaired | 20261226 | 0 of 50 |
| Repaired | 20261227 | 0 of 50 |
| Affected | 20261226 | 50 of 50 |

Bayesian ridge has two repaired versions and median error has two affected
versions. Each repaired row covers 1,292,417 comparisons, including the
small grids that three samplers also check. We excluded matching nonfinite
results in Boost inverse Gaussian and xarray weighted mean (1,488 pairs on
the first seed and 1,390 on the second). On the affected versions, RDKit
and MDAnalysis frame selection stopped at their failing grids before random
draws. The three changed failure counts above agree with this rerun.

Separately, we repeated the [second check](second) on the original 39 with
seed 8149 and fixed counts instead of a time limit. We used 10,000 pairs
per C++ rule, 81,701 for rolling variance and 2,000 for each other rule.
No comparison failed. There were numerical warnings in SciPy, statsmodels
and the xarray input generator. For the withdrawn [RidgeCV example](https://github.com/vahiidl/green-but-wrong/blob/v1.0/cases/sklearn-ridge-scale.case)
we used the v1.0 environments. It also passed both main seeds on 1.6.0
and failed on 1.5.2 with the first seed. It remains outside the 49.

## Tolerances that changed

- **pandas-rolling-variance, 0.1% to 1%.** This is an empirical margin. pandas recomputes a window when fewer than about three digits remain after one step, and rounding in the steps before can use up more than that. The largest error was 0.24% in our corrected runs and 0.40% in those of the second agent.
  To reproduce the latter gap, run `python random/second/draw.py cases/2-pandas-rolling-variance.case 0 81701` from the repository root with [the repaired environment](../envs/pandas-fixed.txt). At draw 81,701 we got a relative error of 0.0040216.
- **boost-math-hypergeometric, 1e-12 to 1e-9.** The first draws up to a population of 1,000 all passed. Trying every pair up to 1,000 found an error of 7e-11 for 209 successes in 989. The generator now also draws close to that point.
- **scipy-tukey-support, 0 to 4e-16.** Three roundings in float64.
- **boost-math-binomial and scipy-noncentral-t** no longer need an absolute allowance.

## What the draws missed

- **Dask lookup.** A reviewer tried identical order and price data. The draws had omitted them.
- **Dask cumulative product and Astropy polar angle.** The same reviewer tried a float32 accumulator and a negative height. Both were outside the old scopes, so they were not drawn.
- **Number types.** Several generators turned their numbers into Python floats, so float32 was not drawn for those rules.
- **Ridge sizes.** After the second check a reviewer broke the corrected rule inside its scope, which then allowed sizes up to 1e150 and had no lower limit for targets. The input is `x = [[0], [1]]`, `y = [u, 0]`, shift `2u`, penalty 1e150 and row 0, with `u = 4.940656458412465e-174`. The result is 4.94e-174 against 1.48e-173, because the centered target divided by the penalty underflows. The generator almost never drew tiny targets together with a shift of the same size and a huge penalty. It now draws penalties and targets at opposite ends of a narrower range.
- **Bayesian ridge updates.** Both fits stop when a coefficient changes by less than a fixed amount, so rounding can make one stop an update earlier. We recorded a slope difference of 1.03% with 2 against 3 updates, outside the tolerance of 0.1%, but did not save the input or slopes here. With 3 updates each they agreed. The scope and generator now require equal update counts.
- **Hypergeometric kurtosis.** See above. The first draws passed and a search of every pair found one narrow place where the old allowance was too small.

## A second check

A second agent wrote its own generators, before it read ours, and ran each rule for two minutes. 31 of the 39 rules held. Eight scopes admitted inputs for which the repaired version and the reference differ, and were corrected after that. Its generators and small examples are in [second](second). Each example is now outside the scope:

| Rule | Example | Excluded because |
|---|---|---|
| astropy-linear-clip | A float16 pixel with slope 65504 and intercept -49120 | the pixel is not float64 |
| astropy-polar-angle | Radius and height of 1 m in float32 | they are not float64 |
| pandas-quantile-bins | 2^53 - 1, 2^53 and 2^53 + 1 | the last two are equal in float64 |
| scipy-tukey-support | Shape 3 and scale 5 in float32 | they are not float64 |
| scipy-yule-weights | float32 weights 1, 1, 1, 3 scaled by 0.1 | they are scaled in float32 |
| sklearn-grid-score | int64 targets 3037000500 and 0 | the first square does not fit in int64 |
| sklearn-median-error | Six float32 errors with weight 3355445 each | the weights add up to more than 2^24 |
| sklearn-ridge-scale | A float32 predictor and target shifted by 1 | they are not float64 |

Its generators, limited to the corrected scopes, then ran again for 60 seconds per rule and found no failure in any of the 39.

## Numbers near the limits of their type

[cases/README.md](../cases/README.md) now says for every scope that all numbers in the calculation stay well inside the range of their number type. That sentence came after the first run, the corrections and the second check. A reviewer had found that six rules needed it:

| Rule | Example on the repaired version | What happens |
|---|---|---|
| sklearn-ridge-scale | The input under "Ridge sizes" above | the target divided by the penalty underflows |
| scipy-yule-weights | Weights that give a distance of a few times 5e-324 | the distance keeps only a few digits |
| sklearn-grid-score | Target 1e160 with weight 1e-160 | the square overflows, although the weighted square would be 1e160 |
| sklearn-median-error | Target 1e308 and prediction -1e308 | the difference overflows |
| boost-math-inverse-gaussian | Mean 1e307 and scale 0.1 | the kurtosis, 3 + 15 × mean / scale, overflows |
| dask-lookup-partitions | Two prices of 2^62 | the int64 total wraps to -2^63 |

The sentence replaces the longer size limits that several scopes had. The ridge scope keeps its own limits, because its solver also loses digits when sizes differ much. The generators use fixed numbers for "well inside", such as 1e-290 to 1e290, and some still use the narrower limits of the earlier scopes. We changed the generators of the first five rules and of Bayesian ridge. Every run in [corrected-run.txt](corrected-run.txt) uses the final generator and scope.

## Limits

- `julia-integer-mean` allows only 775 different samples. With 100,000 draws the run very probably tried all of them.
- Four generators were aimed better after a first look (rolling variance, merged variance, hypergeometric, noncentral t) and the first run was repeated for them, still against the scopes as written.
- One author wrote the first generators and all corrected scopes.
- An affected version can also fail for a reason other than the recorded bug. The count in that column does not measure the bug.
