# Checking the expected answers, 28 December 2026

Both readers obtained the [headline result](../../cases/README.md) for all
49 cases under the stated assumptions. They also worked through a second
input for each case. One reader copied a digit incorrectly. Both pointed
out that the sunrise question has no unique answer without a day convention.

[Try the questions](questions.md) before reading the calculations below.
Two fresh AI readers (OpenAI and Anthropic) worked separately from the same
packet, without our results, project names or fixes. We asked for exact
expressions or high precision without using the libraries under test.
Another AI reader screened the questions for clues. While the readers
worked, we restored a missing prior term in 03, requested the individual
prices in 18 and added input C in 20. Both answered the revised questions.

This checks the answers **given the definitions**. For example, 13 specifies
the right limit at zero and 37 treats weights as counts. It cannot resolve
[disputes about those choices](../contracts.md). Some answers follow almost
directly from the input, such as a stored coefficient (09) or dimensions
(26). We could not rule out prior familiarity with public examples. No human expert took part in this check.

## The two exceptions

**21, vapour pressure.** At 33 °F, T = 5/9 °C. Reader 2 wrote
0.04606602722615576 kPa/°C. Multiplying the pressure by
4098.171/(T+237.3)² gives **0.04606602722615776**. As a separate check,
evaluate (pressure(T+h) − pressure(T−h))/(2h) with h = 10⁻¹⁸ °C and
60 decimal digits. The result agrees with reader 1 and with the calculation
that reader 2 used before copying the number. The copying
error falls within the tolerance for rounding 4098.171 to 4098.
The original answer is preserved below.

**35, sunrise.** Both readers marked the day as unsettled. At UTC−05,
19:00 local is midnight UTC the next day. Group by UTC and the last five
timestamps move to 2 January 2000 or 1 January 2025. Group by the station's
local date and all 24 stay together. The old manual requires localized
timestamps but leaves that choice open. [Why we use the local day](../candidates/new-cases.md#pvlib-sunrise).

## What the tests expect

A is the standalone example. B usually comes from its loop. Fortran (20)
has no loop. Its B gives 9 but falls outside the replay grid, so we
checked C from that grid instead. In 43 the loop asks for the median of a central
t distribution, so the question uses its exact value zero as the input
to the CDF.

Where the test compares two computations, the table gives the mathematical
value each should return. For example, 03 compares two fitted slopes
without storing the number below. “Direct” means the test specifies B
itself. The last column names the reference for the second input. Both
readers matched both columns except as described above.

| ID | Standalone test | A | Second input | Reference |
|---|---|---|---|---|
| 01 | [1-xarray-weighted-mean](../../cases/1-xarray-weighted-mean.py) | 512/257 | 129/128 | wider weights |
| 02 | [2-pandas-rolling-variance](../../cases/2-pandas-rolling-variance.py) | 1/3 | 19/12 | direct |
| 03 | [3-sklearn-bayesian-ridge](../../cases/3-sklearn-bayesian-ridge.py) | 40/51 | ≈0.697536642225960 | rows repeated, two updates |
| 04 | [4-sklearn-median-error](../../cases/4-sklearn-median-error.py) | 3/2 | 5/2 | unweighted median |
| 05 | [5-boost-histogram-merge](../../cases/5-boost-histogram-merge.cpp) | 2 | 2 | direct |
| 06 | [astropy-linear-clip](../../cases/astropy-linear-clip.py) | 1 | [0, 3/4, 1] | clipped formula |
| 07 | [astropy-masked-limit](../../cases/astropy-masked-limit.py) | 2 | 2 | visible pixels |
| 08 | [astropy-polar-angle](../../cases/astropy-polar-angle.py) | ≈10 nrad | 10⁻¹³ m | original radius |
| 09 | [astropy-refraction-units](../../cases/astropy-refraction-units.py) | 0.0002 rad | 0.0001 rad | polar motion in radians |
| 10 | [boost-histogram-circular](../../cases/boost-histogram-circular.cpp) | 3 | 5 | ordinary axis |
| 11 | [boost-histogram-unsigned](../../cases/boost-histogram-unsigned.cpp) | −1 | 2 | signed axis |
| 12 | [boost-math-binomial](../../cases/boost-math-binomial.cpp) | 1 | 8 | both tails ≥ 1/2 |
| 13 | [boost-math-gamma](../../cases/boost-math-gamma.cpp) | 2 | 2/e | exponential density |
| 14 | [boost-math-hypergeometric](../../cases/boost-math-hypergeometric.cpp) | −2 | −11/6 | Bernoulli excess |
| 15 | [boost-math-inverse-gaussian](../../cases/boost-math-inverse-gaussian.cpp) | 18 | 39/8 | excess plus three |
| 16 | [boost-math-mad](../../cases/boost-math-mad.cpp) | 1 | 1/2 twice | original versus shifted |
| 17 | [dask-cumulative-product](../../cases/dask-cumulative-product.py) | [1, 2] | [1, 2, 4] | one array |
| 18 | [dask-lookup-partitions](../../cases/dask-lookup-partitions.py) | [11, 2] totals 13 cents | [2, 11, 2] totals 15 cents | ordered prices only |
| 19 | [distributions-truncated-quantile](../../cases/distributions-truncated-quantile.jl) | 1 | 1 | direct |
| 20 | [fortran-logspace](../../cases/fortran-logspace.f90) | 2 | C = 128 | [replay grid](../../cases/fortran-logspace.case) |
| 21 | [geocat-vapor-slope](../../cases/geocat-vapor-slope.py) | ≈0.144746227783514 | ≈0.0460660272261578 | derivative in kPa/°C |
| 22 | [julia-integer-mean](../../cases/julia-integer-mean.jl) | 2⁶² | 5 × 2⁶¹/3 | floating-point mean |
| 23 | [julia-quantile-shape](../../cases/julia-quantile-shape.jl) | 3 | 5/2 | vector |
| 24 | [julia-quantile-width](../../cases/julia-quantile-width.jl) | 0 | −26 | wider integers |
| 25 | [julia-range-mean](../../cases/julia-range-mean.jl) | −3 × 2⁶¹ | 2⁶² + 3/2 rounds to 2⁶² | listed values |
| 26 | [mdanalysis-frames](../../cases/mdanalysis-frames.py) | 4 × 3 | 6 × 4 | direct |
| 27 | [mdanalysis-speed](../../cases/mdanalysis-speed.py) | 1000 Å/ps | 125 Å/ps | conversion factor |
| 28 | [mlpack-batch-norm](../../cases/mlpack-batch-norm.cpp) | 3 | −1.25 | saved shift |
| 29 | [numpy-repeated-axis](../../cases/numpy-repeated-axis.py) | 2 × 2, 6−2i | 2 × 2, 5−i√3 | full complex transform |
| 30 | [numpy-zero-weight](../../cases/numpy-zero-weight.py) | 2 | 2 | expanded minimum |
| 31 | [pandas-duration-median](../../cases/pandas-duration-median.py) | 5 s | 3 s | nonmissing durations |
| 32 | [pandas-quantile-bins](../../cases/pandas-quantile-bins.py) | 2 | 2 | direct |
| 33 | [pandas-rolling-sem](../../cases/pandas-rolling-sem.py) | 1/2 | √7/3 | sample deviation over √n |
| 34 | [performance-nagelkerke](../../cases/performance-nagelkerke.R) | 0 | 0 | direct |
| 35 | [pvlib-sunrise](../../cases/pvlib-sunrise.py) | 1 Jan 2000 × 24 | 31 Dec 2024 × 24 | local dates only |
| 36 | [r-array-variance](../../cases/r-array-variance.R) | 5/3 | 2 | matrix |
| 37 | [r-frequency-variance](../../cases/r-frequency-variance.R) | 4/3 | 13/6 | repeated observations |
| 38 | [r-mad-subset](../../cases/r-mad-subset.R) | 1 | 3/2 | subset first |
| 39 | [r-mixed-addition](../../cases/r-mixed-addition.R) | 5/2 | −19/4 | original operand order |
| 40 | [rdkit-chain](../../cases/rdkit-chain.py) | ≈3.75926857801080 | ≈3.75323351002932 | entropy in bits |
| 41 | [scanpy-group-scores](../../cases/scanpy-group-scores.py) | ln 4 | ln(5/8) | log count ratio |
| 42 | [scipy-integer-minimum](../../cases/scipy-integer-minimum.py) | 1 | 1 | unshifted minimum |
| 43 | [scipy-noncentral-t](../../cases/scipy-noncentral-t.py) | (erfc(2)/2)² | 1/2 | central t median |
| 44 | [scipy-tukey-support](../../cases/scipy-tukey-support.py) | 2 | 8 | scale divided by shape |
| 45 | [scipy-yule-weights](../../cases/scipy-yule-weights.py) | 1 | 1 twice | unscaled weights |
| 46 | [sklearn-grid-score](../../cases/sklearn-grid-score.py) | 3/4 | 3 | weighted mean square |
| 47 | [stan-log-falling-factorial](../../cases/stan-log-falling-factorial.cpp) | ln 24 | ln 120 | product then log |
| 48 | [statsmodels-equivalence](../../cases/statsmodels-equivalence.py) | 1/2 | ≈0.0500891471131340 | larger tail |
| 49 | [statsmodels-fdr-order](../../cases/statsmodels-fdr-order.py) | 0.525 first | [0.35, 0.0021, 0.105] | reversal |

<details>
<summary>Reader 1 · original answers and calculations</summary>

| ID | A | B | Calculation and assumptions |
|---|---|---|---|
| 01 | 512/257 | 129/128 | Count the bytes as frequencies and sum in exact integers. The weighted sums are 2+2·255 and 127+2, with totals 257 and 128. |
| 02 | 1/3 | 19/12 | Only [1,2,1] and [1,4,2,2] remain. Subtract the squared sum divided by n from the sum of squares to get 2/3 and 19/4, then divide by n−1. |
| 03 | 40/51 | ≈0.69753664222596007250 | Centering gives (X,Y,C,N) of (2,3,2,4) and (64/5,46/5,48/5,5). Update λ and α together using N−g+2h in α. In A, λ/α becomes 11/20. In B it starts at 46/25+2⁻⁵² and becomes about 1.0417463626371781 then 0.9627178543119105. Recompute C/(X+λ/α) at the end. |
| 04 | 3/2 | 5/2 | Absolute errors equal the predictions. Average the central sorted errors, 1 and 2 in A and 2 and 3 in B. |
| 05 | 2 | 2 | Both splits give the same pooled sum 8 and sum of squares 22. The sample variance is (22−8²/4)/3. |
| 06 | 1 | [0, 3/4, 1] | The affine outputs are 3/2 and [−1/4,3/4,7/4]. Clamp each to the unit interval. |
| 07 | 2 | 2 | Remove hidden pixels and take the maximum of [1,2] and [2,1], respectively. |
| 08 | 10⁹ arctan(10⁻⁸) nrad | 10⁻¹³ m | Both have positive height z and radius r with r/z=10⁻⁸. Use θ=arctan(r/z). The inverse gives √(r²+z²) sin θ=r exactly. |
| 09 | 2×10⁻⁴ rad | 10⁻⁴ rad | Both polar motions equal π/648000 rad. The linear tangent coefficient is the separate input a, already in radians. |
| 10 | 3 | 5 | Both positions lie in the first cycle. Interpolate as 2+0.5(4−2) and 4+0.25(8−4). |
| 11 | −1 | 2 | Subtract the lower edge 2 using signed arithmetic. Observation 1 falls just below the first bin and 4 starts the third bin. |
| 12 | 1 | 8 | The CDF crosses 1/2 strictly. In A it rises from 27/64 at 0 to 54/64 at 1. In B it rises from 497452/1048576 at 7 to 792697/1048576 at 8 by summing binomial masses. |
| 13 | 2 | 2/e | With shape one the density is 2 exp(−2x), including its right limit at zero. |
| 14 | −2 | −11/6 | One draw is Bernoulli with p=1/2 or 2/5. Its fourth central moment is p(1−p)[1−3p(1−p)], giving excess 1/[p(1−p)]−6. |
| 15 | 18 | 39/8 | Differentiating the generating function for cumulants at zero gives κ₂=μ³/λ and κ₄=15μ⁷/λ³. Ordinary kurtosis is 3+κ₄/κ₂²=3+15μ/λ. |
| 16 | 1 | 1/2 before and 1/2 after shifting | The midpoint medians are 2, 1/2 and 9/2. Each pair has equal absolute deviations of half its separation. |
| 17 | [1, 2] | [1, 2, 4] | Truncate each factor first to get 1, 2 and, in B, another 2. Carry the running product across block boundaries. |
| 18 | [11, 2] cents, total 13 cents | [2, 11, 2] cents, total 15 cents | Look up each ID in the full price table in order across partitions. Count both occurrences of ID 0 in B. |
| 19 | 1 | 1 | Both conditional densities are positive throughout (0,1). The CDF stays below one for every x below 1 and reaches one at 1. |
| 20 | 2 | B = 9, C = 128 | The middle exponents are the endpoint averages 1/2, 1 and 7/2. Evaluate √4, 9¹ and 4³·√4. |
| 21 | ≈0.14474622778351352782 kPa/°C | ≈0.046066027226157760274 kPa/°C | Convert with T=5(F−32)/9 to get 20 and 5/9 °C. Multiply the stated pressure at T by 17.27·237.3/(T+237.3)² from differentiating the exponent. |
| 22 | 2⁶² | 5·2⁶¹/3 | Accumulate in exact integers. The totals 2⁶³ and 5·2⁶¹ are divided by 2 and 3 respectively. |
| 23 | 3 | 5/2 | The one-based rank np is 1.5 in both cases. Average 2 and 4 in A, and 1 and 4 in B. |
| 24 | 0 | −26 | The ranks are 1.5 and 1.25. Form differences exactly to get −20000+40000/2 and −68+168/4. |
| 25 | Exact and binary64 both −3·2⁶¹ | Exact 2⁶²+3/2, binary64 2⁶² | Average the inclusive endpoints exactly. A is representable and B lies only 3/2 above 2⁶², where the next higher binary64 number is 1024 away. |
| 26 | (4, 3) | (6, 4) | Stack the workers’ results by frame. Each frame contributes one row with one column per selected atom. |
| 27 | 1000 Å/ps | 125 Å/ps | One picosecond spans 1000 femtoseconds, so multiply both rates by 1000. |
| 28 | 3 | −5/4 | At input zero the centered term is zero even with epsilon in the denominator. The restored shift is the entire output. |
| 29 | Shape (2, 2), coefficient 6−2i | Shape (2, 2), coefficient 5−i√3 | The real transform gives [2,0] in each row. Padding column zero to length L=4 or 3 gives first two Fourier terms 4 and 2(1+exp(−2πi/L)). Keep these two and add them for the final zero frequency. |
| 30 | 2 | 2 | The expanded samples are [2] and [2,2,3]. Clamp rank zero to one and take the first entry. |
| 31 | 5 s | 3 s | Dropping missing entries leaves sorted samples [1,9] and [1,3,9]. Average the first pair and take the middle of the triple. |
| 32 | 2 | 2 | The first upper edge has rank (m−1)/n=1 in both samples, counting from zero. The first closed intervals [0,1] and [0,2] each contain two observations. |
| 33 | 1/2 | √7/3 | The sample variances are 1/2 and 7/3. Divide each by its sample size and take the square root. |
| 34 | 0 | 0 | Both complete samples have six rows. Each retained predictor value has uniform outcome frequencies, fitted exactly by slope zero and thresholds ±ln 2. Equal maximized likelihoods give zero Nagelkerke R². |
| 35 | 2000-01-01 × 24 | 2024-12-31 × 24 | Day convention not settled. Use each timestamp’s local calendar day at UTC−05 regardless of resolution. If grouped by UTC date instead, the last five hours in each vector give the following local sunrise date. |
| 36 | 5/3 | 2 | The four-entry row means are 5/2 and 2. Sum squared deviations to get 5 and 6, then divide by 3. |
| 37 | 4/3 | 13/6 | Frequency expansion gives [1,1,3,3] and [1,1,3,4,4,4]. Compute (20−8²/4)/3 and (59−17²/6)/5. |
| 38 | 1 | 3/2 | The selected samples [1,2,4] and [1,4] have medians 2 and 5/2. Their absolute deviations are [1,0,2] and [3/2,3/2]. Take each median. |
| 39 | 5/2 | −19/4 | Add in real arithmetic, giving 1+1.5 and −2+(−2.75). Reversing the operands preserves the sum. |
| 40 | ≈3.7592685780108047832 bits | ≈3.7532335100293196114 bits | Expanding the path determinant gives P₀=1, P₁=x and Pₙ=xPₙ₋₁−Pₙ₋₂. The nonzero magnitudes are cₖ=binom(n−k,k) for k=0,…,⌊n/2⌋. With S=Σcₖ, use log₂ S−(Σcₖ log₂ cₖ)/S. |
| 41 | ln 4 | ln(5/8) | The constant logits fit the class proportions. Their common additive shift cancels in the contrast ln(count C/count A), using labels in either storage order. |
| 42 | 1 | 1 | Each integer minimum is 2⁵³+1. Subtract the offset in exact integers. |
| 43 | erfc(2)²/4 ≈ 0.0000054703011382283161220 | 1/2 | In A write V=U² for an independent standard normal U. Both (Z+U)/√2 and (Z−U)/√2 must be at most −2√2. They are independent standard normals, so square the lower tail. In B the denominator is positive and Z is symmetric. |
| 44 | 2 | 8 | For positive λ and s the quantile increases to s/λ as p approaches one from below. |
| 45 | 1 | 1 before and 1 after scaling | The cell counts are (1/2,1/2,1/2,1/2) and (1,2,1,2). In each case ad=bc, and halving all weights quarters both products. |
| 46 | 3/4 | 3 | Divide weighted sums of squared targets by total weight, giving (0+3)/4 and (3+9)/4. |
| 47 | ln 24 | ln 120 | Multiply k descending factors from x, giving 4·3·2 and 5·4·3·2, then take natural logs. |
| 48 | 1/2 | ≈0.050089147113134025134 | First minus second gives −0.2 and −0.1 with unpooled variances 0.0046 and 0.0037. Take the larger one-sided p-value. In each case it comes from the lower bound and equals the standard normal upper tail at 0 and 10/√37 respectively. |
| 49 | [0.525, 0.21] | [0.35, 0.0021, 0.105], reversed [0.105, 0.0021, 0.35] | BH at 1/21 rejects 0 and 1 respectively. The monotone BH values in input order are [0.5,0.2] and [0.5,0.003,0.15]. Scale by 1.05 and 0.7 respectively, restoring the reversed order for the last input. |

</details>

<details>
<summary>Reader 2 · original answers and calculations</summary>

| ID | A | B | Calculation and assumptions |
|---|---|---|---|
| 01 | 512/257 = 1.99221789883268482 | 129/128 = 1.0078125 | Sum of weight times value over sum of weights, summed exactly without byte wraparound. A (1+1+510)/(1+1+255). B (127+0+2)/(127+0+1). |
| 02 | 1/3 | 19/12 = 1.58333333333333333 | Divisor n−1, and the large first value is outside the final window. A window [1,2,1], mean 4/3, squared deviations sum to 2/3, divided by 2. B window [1,4,2,2], mean 9/4, sum 25−81/4=19/4, divided by 3. |
| 03 | 40/51 = 0.784313725490196078 | 0.697536642225960072501 | Precision update uses the numerator N−g+2h. A X=2, Y=3, C=2, N=4, so b=g=2/3, then λ=3/2, α=30/11, λ/α=11/20 and b=2/(2+11/20). B X=64/5, Y=46/5, C=48/5, N=5, starting λ/α=46/25+2⁻⁵². Successive b are 0.655737704918032777 and 0.693554104264844678, λ/α after each update is 1.04174636263717810 and 0.962717854311910507, and the final b is C/(X+0.962717854311910507). All steps used exact fractions. |
| 04 | 3/2 | 5/2 | Absolute errors equal the predictions because targets are zero. A midpoint of 1 and 2. B sorted [1,2,3,3], midpoint of 2 and 3. |
| 05 | 2 | 2 | Divisor n−1 for the pooled sample. Mean 2, squared deviations 1+0+1+4=6, divided by 3. The batch split does not change the pooled result. |
| 06 | 1 | [0, 0.75, 1] | Output is slope times pixel plus intercept, then clipped. A 1.5 clips to 1. B [−0.25,0.75,1.75] clips to the stated vector. |
| 07 | 2 | 2 | Maximum of unmasked pixels. A visible [1,2]. B visible [2,1]. |
| 08 | 10⁹ arctan(10⁻⁸) = 9.99999999999999966667 nrad | 10⁻¹³ m | A polar angle is arctan(radius/height), and the series gives 10(1−10⁻¹⁶/3+…) nrad. B exact conversion gives r=√(ρ²+z²), θ=arctan(ρ/z), and r sin θ=ρ, so the round trip is the identity. |
| 09 | 2×10⁻⁴ rad | 10⁻⁴ rad | The tan(z) coefficient is the refraction input a, already in radians. Polar motion is a separate field, with xp=π/648000 rad in both cases, and does not alter a. The value of b is not given and is not needed. |
| 10 | 3 | 5 | The four edges bound three segments, so the position period is 3 and the coordinate period is 8, with 8 identified with 0. A 2+0.5(4−2). B 4+0.25(8−4). |
| 11 | −1 | 2 | Ordinary bins [2,3), [3,4), [4,5) have indices 0,1,2, with neighbours −1 below and 3 above. A 1 is below the range, giving −1 as a signed index. B 4 lies in the last ordinary bin. |
| 12 | 1 | 8 | A P(X≤1)=27/32 and P(X≥1)=37/64. B P(X≤7)=124363/262144<1/2, while P(X≤8)=0.755974769592285 and P(X≥8)=137781/262144>1/2. Each median is unique. |
| 13 | 2 | 2/e = 0.735758882342884643 | Density is 2 exp(−2x) for x>0. A right limit at zero. B 2 exp(−1). |
| 14 | −2 | −11/6 = −1.83333333333333333 | One draw is Bernoulli with p=2/4 or 2/5, excess kurtosis (1−6p(1−p))/(p(1−p)). A (1−3/2)/(1/4). B (1−36/25)/(6/25). |
| 15 | 18 | 39/8 = 4.875 | Expanding the generating function gives κ₂=μ³/λ and κ₄=15μ⁷/λ³, so ordinary kurtosis is 3+15μ/λ. A 3+15. B 3+15/8. |
| 16 | 1 | 1/2 and 1/2 | A median 2, deviations [1,1]. B median 1/2, deviations [1/2,1/2]. After the shift [4,5] has median 9/2 and the same deviations. |
| 17 | [1, 2] | [1, 2, 4] | Factors are truncated before multiplication, and the product carries across blocks. A factors [1,2]. B factors [1,2,2]. |
| 18 | prices [11, 2], total 13 cents | prices [2, 11, 2], total 15 cents | Look up each ID in order, keeping order and repeats. A 11+2. B 2+11+2. Partitioning does not affect the results. |
| 19 | 1 | 1 | The conditional CDF is (Φ((x−m)/s)−Φ(−m/s))/(Φ((1−m)/s)−Φ(−m/s)) with s=0.01. It is strictly below 1 for every x<1 and equals 1 at x=1, so the infimum is exactly 1 for both means. |
| 20 | 2 | B 9, C 128 | The middle exponent is the endpoint average. A 4^(1/2). B 9^1. C exponent 7/2, 4^(7/2)=2⁷=128. |
| 21 | 0.144746227783513527822 kPa/°C | 0.0460660272261557602739 kPa/°C | Exact derivative of the stated model is e(T)×17.27×237.3/(T+237.3)², product 4098.171 not rounded to 4098. A T=20 °C, e=2.33828127092744624 kPa. B T=5/9 °C, e=0.635941670573287415 kPa. The slope is per °C, not per °F. |
| 22 | 2⁶² = 4611686018427387904 | 5×2⁶¹/3 = 11529215046068469760/3 = 3843071682022823253.33333333333333 | Sums taken as exact integers, without 64-bit wraparound. A 2⁶³/2. B (2⁶²+2⁶²+2⁶¹)/3. |
| 23 | 3 | 2.5 | With α=0, β=1 the rank is np. A rank 1.5, midpoint of 2 and 4. B rank 1.5, midpoint of 1 and 4. |
| 24 | 0 | −26 | Differences taken in exact arithmetic, without wraparound. A rank 1.5, −20000+0.5×40000. B rank 1.25, −68+0.25×168. |
| 25 | exact −3×2⁶¹ = −6917529027641081856, binary64 the same | exact 2⁶²+3/2 = 4611686018427387905.5, binary64 2⁶² = 4611686018427387904 | The mean is the midpoint of the endpoints. A is exactly representable. B binary64 spacing just above 2⁶² is 1024, so rounding to nearest gives 2⁶². |
| 26 | (4, 3) | (6, 4) | One row per frame and one column per selected atom, with one amplitude per node. Results from both workers are joined in frame order, so the worker count does not change the shape. |
| 27 | 1000 Å/ps | 125 Å/ps | 1 ps = 1000 fs, so multiply by 1000. |
| 28 | 3 | −1.25 | Output is scale×(0−0)/√(1+10⁻⁸)+shift, which is the shift. Exact saving and restoring of all parameters changes nothing. |
| 29 | shape (2, 2), coefficient 6−2i | shape (2, 2), coefficient 5−i√3 = 5−1.73205080756887729i | The real transform of length 2 on axis 1 gives rows [2,0],[2,0]. In column 0 the next transform on axis 0 appends zeros. A length 4 starts 4, 2−2i, then truncation to 2 entries and a length 2 transform add them. B length 3 starts 4, 1−i√3, then the same truncation and sum. |
| 30 | 2 | 2 | Rank ceil(0)=0 clamps to 1, the smallest value with positive count. A expanded sample [2]. B expanded sample [2,2,3]. |
| 31 | 5 s | 3 s | Missing entries are dropped. A midpoint of 1 and 9. B middle of [1,3,9]. |
| 32 | 2 | 2 | A first upper edge at rank 3×1/3=1 is 1, so [0,1] holds 0 and 1. B m=7, rank 6×1/6=1 gives edge 2, so [0,2] holds 0 and 2. Exact ranks are used. |
| 33 | 1/2 | √7/3 = 0.881917103688196864 | Square root of sample variance over n. A √((1/2)/2). B sample variance 7/3, √((7/3)/3). |
| 34 | 0 | 0 | Complete rows are x=−1 and x=1, each with outcomes 1,2,3 once, so n=6 in both cases. With slope 0 and cumulative probabilities 1/3, 2/3 the score is zero by balance, and the log likelihood is concave, so this is the maximum. Both models have log likelihood −6 ln 3, the likelihood ratio is 1, and R²=(1−1)/(1−3⁻²)=0. |
| 35 | [2000-01-01] | [2024-12-31] | Not settled by the question, because the day is undefined. Convention chosen: for each timestamp, the sunrise on its own local calendar date at UTC−05. If the day is instead the timestamp's UTC date, local hours 19 to 23 fall on the next UTC date, whose sunrise is on the next local date, giving A [2000-01-01, 2000-01-02] and B [2024-12-31, 2025-01-01]. Timestamp resolution has no effect. |
| 36 | 5/3 = 1.66666666666666667 | 2 | Divisor n−1 with n=4. A mean 5/2, squared deviations sum to 5. B mean 2, squared deviations sum to 6. |
| 37 | 4/3 = 1.33333333333333333 | 13/6 = 2.16666666666666667 | Frequency weights, so the divisor is Σw−1. A mean 2, weighted squares 4, divisor 3. B mean 17/6, weighted squares 59−289/6=65/6, divisor 5. |
| 38 | 1 | 1.5 | A subset [1,2,4], median 2, deviations [1,0,2], median 1. B subset [1,4], median 2.5, deviations [1.5,1.5]. |
| 39 | 2.5 | −4.75 | Integer plus matrix entry, and addition commutes. A 1+1.5. B −2+(−2.75). |
| 40 | 3.75926857801080478324 bits | 3.75323351002931961138 bits | The nonzero absolute coefficients for n vertices are the matching counts c(k)=binomial(n−k,k), k=0 to floor(n/2), whose sum S is the Fibonacci number F(n+1) with F(1)=F(2)=1. Entropy is log₂S−Σc(k)log₂c(k)/S. A S=8670007398507948658051921. B S=5358359254990966640871840. Coefficients were checked against the recurrence p(n)=x p(n−1)−p(n−2), and logarithms used 70 digits. |
| 41 | ln 4 = 1.38629436111989062 | ln(5/8) = −0.470003629245735554 | Fitted class probabilities equal the class proportions, so the coefficient difference is ln(count C/count A). A ln(8/2). B ln(5/8). Counts are read in class order (A,B,C) as stated, and storage order has no effect. |
| 42 | 1 | 1 | Exact integer subtraction. The minimum is 2⁵³+1 in both cases, less 2⁵³. |
| 43 | Φ(−2√2)² = 5.47030113822831612200×10⁻⁶ | 1/2 | A for d=1, V=W² with W standard normal, and the event is Z+4≤−abs(W), that is Z+W≤−4 and Z−W≤−4. The sums divided by √2 are independent standard normals, so the probability is Φ(−2√2)², with Φ(−2√2)=0.00233886749052363292. B the sign of the ratio is the sign of Z, so symmetry gives 1/2. |
| 44 | 2 | 8 | For λ>0 the quantile tends to s/λ as p tends to 1. A 1/0.5. B 2/0.25. |
| 45 | 1 | 1 and 1 | The four pairs fall in cells 00, 01, 11, 10 in input order. A a=b=c=d=1/2, so 2(1/4)/(1/4+1/4). B a=1, b=2, c=1, d=2, so 4/(2+2). Scaling by 0.5 multiplies numerator and denominator by 1/4. |
| 46 | 3/4 | 3 | Sum of weight times squared target over sum of weights, with a positive sign. A (1×0+3×1)/4. B (3×1+1×9)/4. |
| 47 | ln 24 = 3.17805383034794562 | ln 120 = 4.78749174278204599 | Falling factorial is x(x−1)…(x−k+1). A 4×3×2=24. B 5×4×3×2=120. |
| 48 | 1/2 | 1−Φ(10/√37) = 0.0500891471131340251345 | Difference is first minus second, no continuity correction, and the overall p-value is the larger one-sided p-value. A difference −0.2 sits on the lower bound, so z=0 and p=1/2, the other p being about 1.84×10⁻⁹. B difference −0.1, standard error √(0.0016+0.0021)=√0.0037, so the lower test has z=0.1/√0.0037=10/√37=1.64398987305357289 and the larger p. |
| 49 | [0.525, 0.21] | [0.35, 0.0021, 0.105], reversed input [0.105, 0.0021, 0.35] | First stage level is 0.05/1.05=1/21. A BH adjusted [0.5,0.2], R=0, factor 1.05. B BH adjusted [0.5,0.003,0.15], R=1, m=3, factor 1.05×2/3=0.7. Reversing the input reverses the output. |

</details>
