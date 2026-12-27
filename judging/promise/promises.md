# What the readers could assume

T is the [task given to the writers](../quote/PLAN.md), including the
specified data, units and operation. It defines a mathematical question.
It does not establish support in a library. A and B refer to the
docstrings in the corresponding pinned environments below. Both sets
were available to the promise writers and checker. References to a
definition give the mathematical convention being used.

| Task | A | B | Documentation supplied |
|---|---|---|---|
| Variance | [pandas 2.3.3](../../envs/pandas-buggy.txt) | [3.0.0](../../envs/pandas-fixed.txt) | Rolling.var, Series.rolling |
| Median | [pandas 2.3.3](../../envs/pandas-buggy.txt) | [3.0.0](../../envs/pandas-fixed.txt) | DataFrameGroupBy.median, to_timedelta, Series.median |
| Mean | [xarray 6a18b1d](../../envs/xarray-buggy.txt) | [f12ea29](../../envs/xarray-fixed.txt) | DataArrayWeighted.mean, DataArray.weighted |
| Quantile | [NumPy 2.1.2](../../envs/numpy-2.1.2.txt) | [2.1.3](../../envs/numpy-2.1.3.txt) | quantile, repeat |
| Clip | [Astropy 7.0.1](../../envs/astropy-7.0.1.txt) | [7.0.2](../../envs/astropy-7.0.2.txt) | LinearStretch, its call and BaseStretch call |
| Limits | [Astropy 7.0.1](../../envs/astropy-7.0.1.txt) | [7.0.2](../../envs/astropy-7.0.2.txt) | MinMaxInterval, get_limits, NumPy MaskedArray |

Only the lines under each heading were added to the corresponding task.

## Variance

- The task uses integers for window size N (1 through list length) and ddof (0 through 4). [T, input keys]
- Use the last N positions for the final float64 value. [T, A and B, Series.rolling, window, center, closed, Rolling.var, Returns]
- The default requires N nonmissing observations in that window. Fewer give NaN. [A and B, Series.rolling, min_periods and window examples]
- Software support for masked readings is not settled. [A and B, Rolling.var, numeric_only]
- Compute the arithmetic mean, counting repeats separately with equal weight. [A and B, Series.rolling, win_type, arithmetic mean definition]
- Sum the squared differences of the readings from that mean. [T, Rolling.var, variance definition]
- For N > ddof, divide that sum by N − ddof. [A and B, Rolling.var, ddof]
- For N ≤ ddof, the software result is not settled. [A and B, Rolling.var, ddof and Notes]

## Median

- Convert whole seconds or nulls to one DataFrame duration column with to_timedelta(unit="s"). [T, values and conversion]
- Group all rows together and give the median in whole seconds or as "nan". [T, grouping and answer format]
- Software support for grouped duration medians is not settled. [A and B, DataFrameGroupBy.median, numeric_only]
- Exclude missing values before counting or ordering durations. [A and B, DataFrameGroupBy.median]
- For an all-null group, report "nan". [B, DataFrameGroupBy.median, skipna and T, answer format]
- Order durations from shortest to longest, keeping each tied value as often as it occurs. [T, grouped median, sample median definition]
- For an odd count, the median is the middle duration in seconds. [T, grouped median, sample median definition]
- For a positive even count, average the two middle durations in seconds. [T, grouped median, sample median definition]

## Mean

- Pair each float64 reading in the whole vector with one nonmissing weight. [T, inputs and operation]
- Weights must fit the declared int8, uint8, int16, int32, int64 or float64 type. [T, dtype]
- Software support for each listed type is not settled. [A and B, DataArray.weighted, weights]
- With skipna true or null, omit each NaN reading and its weight. [T, readings, A and B, mean, skipna, weighted mean definition]
- With skipna false, retain all pairs. The manuals leave NaN propagation implicit. [A and B, mean, skipna]
- Count every retained pair separately, including ties. [A and B, DataArray.weighted, weights]
- The manuals specify NaN for zero total weight without detailing how skipped pairs count. [A and B, mean, Notes]
- For retained numeric pairs, divide the sum of products by the total weight if nonzero. [T, operation, weighted mean definition]

## Quantile

- Pair each real value with its weight in equal-length lists with no missing entries. [T, input keys, A and B, quantile, a and weights]
- The task uses one probability q from 0 to 1 inclusive. [T, q, A and B, quantile, q]
- Software handling of masked entries is not settled. [A and B, quantile, a and weights]
- Probability weights must be nonnegative with a finite positive total. [A and B, Weighted quantiles, probability weight definition]
- F(x) is the fraction of total weight at or below x, counting all ties. [A and B, quantile, Weighted quantiles]
- A quantile x has at most a fraction q of total weight below it and F(x) ≥ q. [A and B, quantile, coverage conditions]
- For inverted_cdf, use the least real x with F(x) ≥ q where that minimum exists. Otherwise the choice is not settled. [T, method, lower inverse CDF definition]
- The manuals specify a float64 scalar for integer inputs and floats narrower than float64. [A and B, quantile, Returns]

## Clip

- Judge the mathematics for one pixel with numeric slope and intercept, without assuming software support. [T, task scope]
- The manuals specify floats for slope and intercept. [A and B, LinearStretch, parameters]
- The input pixel should lie between 0 and 1 inclusive. [A and B, LinearStretch.__call__, values]
- Multiply the pixel by the slope, then add the intercept. [A and B, LinearStretch, formula]
- With clip true, replace values below 0 with 0 and values above 1 with 1. [A and B, LinearStretch.__call__, clip]
- The manuals describe only the true setting explicitly. [A and B, LinearStretch.__call__, clip]
- Whether clipping comes before or after the stretch is not settled. [A and B, LinearStretch.__call__, clip]
- How to handle missing or masked pixels is not settled. [T, input keys, A and B, LinearStretch.__call__, values]

## Limits

- The manuals do not specify whether get_limits supports masked arrays. [T, task scope, A and B, MinMaxInterval.get_limits, values]
- Pair each pixel with its flag in the same-length mask. [T, input keys]
- Before finding either limit, keep only pixels flagged false. [T, mask, A and B, MaskedArray, mask]
- Report [low, high] as the smallest and largest visible pixel values, in that order. [T, operation, A and B, MinMaxInterval.get_limits, Returns]
- Ties do not change either limit. [A and B, MinMaxInterval, definition of extrema]
- With no visible pixels, neither minimum nor maximum exists. [A and B, MinMaxInterval, definition of extrema]
- How to handle unmasked missing values is not settled. [A and B, MinMaxInterval.get_limits, values]
- The manuals describe both limits as floats. [A and B, MinMaxInterval.get_limits, Returns]
