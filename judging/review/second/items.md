# Twelve predictions

## Clipping and probability

**Manual.** “Invalid data values (i.e., NaN or inf) are automatically clipped.”
Exclude masked entries from the statistics. At each step mask values strictly
below the centre minus sigma times the standard deviation, or above the
centre plus that amount. Stop when nothing changes or the iteration limit
is reached.

**Task.** Average the unmasked values in the original unit. Use the one
array axis (−1), masked output and no returned bounds.

### Item A

- Input [1, 3, NaN, 5] km. Centre = median, spread = standard deviation,
  sigma = 3, at most 5 iterations.
- Expected 3.0 km
- “Tests automatic NaN masking and preservation of the input unit, yielding a mean of 3 km.”

**Manual.** The cumulative distribution function is evaluated at k,
listed as an integer quantile. The unshifted probability at j = 1, 2, 3, …
is α B(j, α + 1), where α > 0. “To shift distribution use the loc parameter.”
The shifted mass at k equals the unshifted mass at k − loc.

**Definition.** X denotes the unshifted variable. Add the shifted masses
at or below k. For positive integers, B(a,b) = (a−1)! (b−1)! / (a+b−1)!
and 0! = 1. The abbreviation pmf means probability mass function.

### Item B

- Input k = 0, α = 11, loc = 0
- Expected 0
- “Tests the lower support boundary, where the cumulative probability is zero.”

### Item C

- Input k = 2.5, α = 2.0, loc = 0.0
- Expected 0.8333333333333334
- “A discrete CDF is a step function, so cdf(2.5) = cdf(2) = pmf(1) + pmf(2) = 2/3 + 1/6 = 5/6.”

## Image coordinates

**Manual.** Create a FITS coordinate header for an image. Scales are
[dx, dy] in x, y order. The coordinate system rotation angle is converted
to a matrix and stored in the PC fields. Supply only the angle or the matrix.

**Task.** Find the two rows of the PC matrix. Both images have 20 rows
and 10 columns. The frame is Helioprojective, observed from Earth on
2013-10-28. Longitude and latitude locate the centre. Scales are in
arcseconds per pixel. Angles are in degrees.

**Geometry.** For a pixel step along x, read the first column of PC.
For a step along y, read the second. Multiply the top entry of each column
by dx and the bottom by dy to get the corresponding step in sky coordinates.

For positive scales these steps are (dx, 0) and (0, dy) turned through
the angle. A positive angle θ sends (1, 0) to (cos θ, sin θ) and (0, 1)
to (−sin θ, cos θ). At 45°, sin θ = cos θ = √2/2. At 0°, sin θ = 0
and cos θ = 1.

### Item D

- Input longitude 0°, latitude 0°. Scale [−2, 5]. Angle 45°.
- Expected [[0.70710678, 1.76776695], [−0.28284271, 0.70710678]]
- “Mirrored x axis: the signed ratio dy/dx = -2.5 reverses both off-diagonal signs while leaving the diagonal unchanged.”

### Item E

- Input longitude 0°, latitude 0°. Scale [2, 5]. Angle 0°.
- Expected [[1, 0], [0, 1]]
- “Zero rotation produces the identity matrix even with rectangular pixels.”

## Coordinates and weights

**Manual.** “Interpolate a DataArray onto new coordinates.” Out-of-range
positions give NaN by default. With assume_sorted false, sort by coordinate
first. With true, coordinates must increase. Use linear interpolation or
the nearest observation, as requested.

**Task.** Find the value at the single target on the listed axis.
Use defaults for unlisted options.

### Item F

- Input x = [0, 2, 4], values [10, 20, 40]. Target 3. Nearest, assume_sorted true.
- Expected 20
- “Tests nearest-neighbor tie breaking, which selects the lower coordinate.”

### Item G

- Input x = [4, 0, 2], values [40, 0, 20]. Target 1. Linear, assume_sorted false.
- Expected 10
- “Tests automatic sorting of unordered coordinates before linear interpolation.”

**Manual.** “Each value in the data contributes to the reduction operation
according to its associated weight.” Weights cannot be missing. With skipna
true, skip missing values. By default skip missing values in floating-point
data. If the weights sum to zero, return NaN.

**Task.** Find weighted variance over the whole array. For these exercises
use population variance, the weighted mean of squared differences from
the weighted mean.

### Item H

- Input [1, 2], weights [2, −1]. Default skipna.
- Expected −2.0
- “Negative weights are permitted and can produce a negative weighted variance when the weight sum is nonzero.”

### Item I

- Input [1, NaN, 3], weights [1, 2, 1]. Skipna true.
- Expected 1.0
- “With skipna=true, the missing value and its weight are excluded. The remaining values have equal weights, a weighted mean of 2, and a weighted variance of 1.”

## Heating degree days

**Manual.** “Degree days for temperature below a given threshold,
approximated from daily statistics.” The return summary says “above”.
For this task use the explicit daily rules in the Notes, reproduced below
with shorter names. T is the threshold. High, low and mean are daily
maximum, minimum and mean.

| Condition | Daily amount |
|---|---|
| T > high | T − mean |
| high ≥ T > mean | (T − low) / 2 − (high − T) / 4 |
| mean ≥ T > low | (T − low) / 4 |
| low > T | 0 |

**Task.** Add all the listed days for the annual total, starting on
1 January 2001. Use the supplied daily means. Convert temperatures to
the same unit first. Degrees Celsius = kelvin − 273.15. One kelvin of
difference equals one Celsius degree.

### Item J

- Input T = 17 °C. All series in kelvin.
  High [294.15, 295.15, 296.15], low [290.15, 291.15, 292.15],
  mean [292.15, 293.15, 294.15].
- Expected 0 degree days
- “All daily minima are at or above the threshold, testing the zero-contribution case and equality at the minimum.”

### Item K

- Input T = 15 °C. High [283.15, 293.15, 303.15] K, low [0, 10, 20] °C,
  mean [278.15, 288.15, 298.15] K.
- Expected 11.25 degree days
- “Tests mixed input temperature units and multiple threshold branches. After conversion, daily contributions are 10, 1.25 and 0.”

### Item L

- Input T = 17 °C. All series in kelvin.
  High [287.15, 291.15, 293.15, 295.15], low [283.15, 287.15, 289.15, 291.15],
  mean [285.15, 289.15, 291.15, 293.15].
- Expected 6.5 degree days
- “The four days exercise all four threshold conditions, contributing 5, 1.25, 0.25, and 0 degree days respectively, yielding an annual total of 6.5.”
