# Calculate A and B

Treat decimals as exact unless a representation is specified. Give a scalar for each input unless a shape or list is requested. Quantities are dimensionless unless units are given. State the calculation and any assumption. Use exact fractions, exact expressions or at least 15 significant digits. If the definition leaves a choice open, say so and give a conditional answer where possible. Work independently without a library that implements the operation.

| ID | Definition and inputs |
|---|---|
| 01 | Arithmetic mean of [1,1,2] with frequency weights A [1,1,255] stored as unsigned bytes, B [127,0,1] as signed bytes. |
| 02 | Sample variance in the final window. A [10⁷,1,2,1], width 3. B [10⁸,1,4,2,2], width 4. |
| 03 | Bayesian ridge slope with intercept. For frequency counts w, subtract the frequency-weighted means from x and y and form sums X=Σwx², Y=Σwy², C=Σwxy and N=Σw. Set b=C/(X+λ/α), g=X/(X+λ/α). Each update replaces (λ,α) simultaneously by ((g+2h)/(b²+2h),(N−g+2h)/(Y−2bC+b²X+2h)). Return b evaluated after all updates. A x=[−1,0,1], y=[−1,1,1], w=[1,2,1], λ=α=1, h=0, one update. B x=[0,1,2,4], y=[0,1,0,3], w=[1,1,1,2], λ=1, α=1/(Y/N+2⁻⁵²), h=10⁻⁶, two updates. |
| 04 | Median absolute prediction error, all targets zero and all weights one. Use the midpoint convention. Predictions A [1,2], B [3,1,3,2]. |
| 05 | Sample variance of the pooled unit-weight observations [1,2,1,4], processed as two batches split after observation A 2, B 1. |
| 06 | Linear display stretch with output clipped to [0,1]. A pixel 0.75 with slope 2 and intercept 0. B pixels [0,0.5,1] with slope 2 and intercept −0.25, return a vector. |
| 07 | Upper display limit by the min–max rule for visible pixels. A intensities [1,2,10], mask [false,false,true]. B [0,2,1], mask [true,false,false]. True marks a hidden pixel. |
| 08 | Cylindrical coordinates (radius in m, azimuth in rad, height in m). A (1,0,10⁸), find the polar angle from the positive vertical in nanoradians. B (10⁻¹³,0,10⁻⁵), convert to spherical coordinates and back, reporting the cylindrical radius in m. |
| 09 | Assemble an observing record from polar motion xp and refraction input a, all other angles zero. The record stores angles in radians. Report the coefficient of tan(z) in the model a tan(z) + b tan³(z). A xp=1 arcsecond, a=2×10⁻⁴ rad. B xp=(1/3600) degree, a=10⁻⁴ rad. |
| 10 | On a circular piecewise linear axis, integer positions starting at zero have successive edge values [0,2,4,8] for one cycle. Find the coordinate at A 1.5, B 2.25. |
| 11 | Integer histogram axis [2,5) with unit bins and consecutive zero-based indices for ordinary bins, plus one neighbouring index on each side. Find the index for unsigned observations A 1, B 4. |
| 12 | An integer median of a binomial law has at least half the mass on either side, counting equality each way. A three trials, probability 1/4. B ten trials, probability 3/4. |
| 13 | Gamma density, shape one and scale 0.5. Use the continuous extension from positive x. Evaluate at A x=0, B x=0.5. |
| 14 | Excess kurtosis of the number of successes in one uniform draw without replacement. Two successes in a population of A 4, B 5. |
| 15 | Ordinary kurtosis of the inverse Gaussian with mean μ and scale λ, cumulant generating function (λ/μ)(1−√(1−2μ²t/λ)). A (μ,λ)=(1,1), B (1,8). |
| 16 | Unscaled median absolute deviation about the sample median, averaging the middle pair where applicable. A [1,3]. B [0,1] and the same observations shifted by +4, give both results. |
| 17 | Inclusive cumulative product using a signed 64-bit integer accumulator. Factors convert by truncation towards zero. Give the vector. A [1.5,2.5] in blocks of one. B [1.5,2.5,2.5] in blocks of two with a shorter last block. |
| 18 | Product IDs [0,1,2] have prices [2,5,11] cents. Return each order’s price vector and total in cents. A [2,0], B [0,2,0]. Both data sources have two partitions. |
| 19 | Quantile at probability 1 of a normal law conditioned on [0,1], using the infimum where the CDF reaches the requested probability. Standard deviation 0.01 and mean A 0.1, B 0.5. |
| 20 | Three evenly spaced exponents including both endpoints. Find the middle value after exponentiation. A endpoints 0 and 1, base 4. B endpoints 0 and 2, base 9. Also give C for endpoints −1 and 8, base 4. |
| 21 | Compute the slope of saturation vapour pressure in kPa per °C at A 68 °F, B 33 °F. The model at T °C is 0.6108 exp(17.27 T/(T+237.3)) kPa. |
| 22 | Arithmetic mean of signed 64-bit integers. A [2⁶²,2⁶²], B [2⁶²,2⁶²,2⁶¹]. |
| 23 | A single column. Interpolate linearly between adjacent sorted values at one-based rank (n+1−α−β)p+α with α=0, β=1. A [2,4,8], p=0.5. B [1,4], p=0.75. |
| 24 | Interpolate linearly between adjacent sorted values at one-based rank 1+(n−1)p. A signed 16-bit [−20000,20000], p=0.5. B signed bytes [−68,100], p=0.25. |
| 25 | Mean of an inclusive signed integer range with unit step. A from −3·2⁶¹−1 through −3·2⁶¹+1. B from 2⁶² through 2⁶²+3. Give the exact mean and its nearest binary64 value. |
| 26 | A network analysis saves one mode per trajectory frame. Each node is one selected atom. Store node amplitudes across columns, modes down rows. Report the matrix shape after two workers process all frames. A four frames of three atoms, B six frames of four atoms. |
| 27 | Convert A 1 and B 0.125 ångström per femtosecond to ångström per picosecond. |
| 28 | A single-channel batch normalizer in prediction mode uses running mean 0, variance 1, scale 1, epsilon 10⁻⁸ and learned shift A 3, B −1.25. Save and restore all parameters. Find the activation at input 0. |
| 29 | Real 2 by 2 image of ones. Unscaled forward DFT with negative phase, axis indices (0,0,1), lengths A (2,4,2), B (2,3,2). Apply the pairs from last to first. Use a real transform on the last listed axis, retaining nonnegative frequencies, complex transforms thereafter. Truncate at the end or append zeros before each transform as needed. Give the final shape and complex coefficient at [0,0]. |
| 30 | Inverted empirical CDF quantile at probability zero for integer frequencies. Use the order statistic convention on the expanded sample, with rank ceil(np) clamped to 1 through n. A observations [0,1,2], counts [0,0,1]. B observations [0,1,2,3], counts [0,0,2,1]. |
| 31 | Median duration for one group, ignoring missing entries. Use the midpoint for even samples. A [1,9,missing], B [missing,9,1,3,missing], in seconds. |
| 32 | Count the observations in the first of n equal-probability bins. Include the minimum and use right-closed intervals. Quantiles interpolate at zero-based rank (m−1)p for m observations. A [0,1,2,3], n=3. B the integers from 0 to 12 in steps of 2, n=6. |
| 33 | Estimated standard error of the arithmetic mean for independent identically distributed readings using sample variance with one degree of freedom lost. A [0,1], B [0,1,3]. |
| 34 | Ordinal proportional odds logistic regression with free thresholds. Each predictor value in the following list occurs with outcomes 1,2,3 once each. A [−1,1,missing,missing], B [−1,1,missing]. Omit incomplete rows for both fits. Give Nagelkerke R² comparing the slope model against a thresholds-only model on this sample. |
| 35 | A sunrise routine requires localized timestamps but does not define the day. At 40° N, 80° W with fixed UTC−05, the inputs are hourly from 00 through 23 local time on A 2000-01-01 (microsecond resolution), B 2024-12-31 (nanosecond resolution). Sunrise occurs every day here. Give the local calendar dates of sunrise for each vector, compressing repeats. State your day convention. |
| 36 | A 1 by 2 by 2 array is treated as one row of four entries. Compute row sample variance about its arithmetic mean for A [1,2,3,4], B [1,1,2,4]. |
| 37 | Weighted sample variance with weights interpreted as observation frequencies. A [1,3] with [2,2], B [1,3,4] with [2,1,3]. |
| 38 | Data [1,2,4,100,1000]. Take the unscaled median absolute deviation about the sample median in the selected subset, using midpoint medians. One-based indices A [1,2,3], B [1,3]. |
| 39 | Add an integer to a one-cell real matrix with operands reversed. Report the entry. A matrix value 1.5, integer 1. B matrix value −2.75, integer −2. |
| 40 | A simple path graph on A 120 or B 119 vertices has adjacency matrix M. Normalize the absolute coefficients of det(xI−M) by their sum. Report the Shannon entropy of this distribution in bits. |
| 41 | Unpenalized multinomial logistic fit with a single constant feature equal to one, no intercept. Return only the fitted coefficient for C minus that for A. Counts in class order (A,B,C) and storage order are A (2,4,8), CBA and B (8,3,5), BCA. Use natural logarithms. |
| 42 | Return the untrimmed minimum of the signed 64-bit observations minus the stated offset. A [2⁵³+1,2⁵³+3], offset 2⁵³. B [2⁵³+3,2⁵³+2,2⁵³+1], offset 2⁵³. |
| 43 | Find the CDF of (Z+s)/√(V/d) at x for independent standard normal Z and chi-square V with d degrees of freedom. A d=1, s=4, x=−1. B d=10, s=0, x=0. |
| 44 | The Tukey lambda quantile with location zero is s(p^λ−(1−p)^λ)/λ for 0<p<1. Give the upper support endpoint. A λ=0.5, s=1. B λ=0.25, s=2. |
| 45 | Weighted Yule distance of [0,0,1,1] and [0,1,1,0]. Use 2bc/(ad+bc) with weighted counts in cell order 00,01,10,11. A weights [0.5,0.5,0.5,0.5]. B [1,2,2,1] and the same weights scaled by 0.5, give both results. |
| 46 | Single validation fold, constant zero predictor. Find the positive weighted mean squared error for validation targets and weights A [0,1], [1,3] and B [1,3], [3,1]. |
| 47 | Natural logarithm of the falling factorial for A x=4, k=3 and B x=5, k=4. |
| 48 | Equivalence of two independent binomial proportions by two one-sided unpooled Wald tests on their difference. Give the overall p-value. Each sample has size 100. A successes (30,50), bounds ±0.2. B successes (20,30), bounds ±0.2. |
| 49 | Two-stage BKY adjustment at α=0.05. Perform BH at α/(1+α), with R rejections among m hypotheses. For these inputs scale ordinary monotone BH adjusted values by (1+α)(m−R)/m, capping at one. Give the adjusted vector in input order for A [0.5,0.1] and B [0.5,0.001,0.1] and its reversal. |
