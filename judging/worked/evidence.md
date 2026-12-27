# Evidence for the judge’s instructions

Open after judging. The old manual explains the calculation. The repair
notes clarify which dates the authors meant to support.

- For one series, `DataArray.interp(time=...)` takes an array of target coordinates. With the defaults it sorts the source first and interpolates linearly. Outside the source range it gives NaN. [xarray 2026.9.0 manual](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/core/dataarray.py#L2394-L2447)
- Between consecutive distinct times, take the same fraction of the change in reading as the fraction of time elapsed. This is the straight line through the two samples. [Definition of linear interpolation](https://github.com/numpy/numpy/blob/v2.5.5/numpy/lib/_function_base_impl.py#L1553-L1569)
- Integer `datetime64` coordinates measure time from midnight UTC on 1 January 1970. From that origin, *n* seconds and 1,000 × *n* milliseconds denote the same instant. [NumPy origin and SI units](https://github.com/numpy/numpy/blob/v2.5.5/doc/source/reference/arrays.datetime.rst#L47-L54)
- The [old datetime test](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/tests/test_interp.py#L690-L721) expects readings at noon between daily observations. The manual excerpt above leaves mixed resolutions unspecified.
- The [repair notes](https://github.com/pydata/xarray/blob/v2026.12.0/doc/whats-new.rst#L237-L242) specify a common unit, that of the source. The [release test](https://github.com/pydata/xarray/blob/v2026.12.0/xarray/tests/test_interp.py#L897-L911) expects the same midpoint values across unit pairs.

The worked calculation uses finite readings, distinct increasing times
and interior targets. The sheet also allows unsorted samples and targets
outside the range. The manual covers both. We leave rounding a target
to the source precision open because the examples above do not settle it.

## Two calculations by hand

| Seconds since the origin | Reading |
| ---: | ---: |
| 0 | 10 |
| 2,000 | 4,010 |

Find the reading at 1,000 milliseconds and at 1 second. Both are exactly
expressible in source seconds. Changing time units multiplies elapsed time and
interval length by the same factor, leaving their ratio unchanged.

**Rate in seconds.** Both times are 1 second from the origin. The rate is
(4,010 − 10) / 2,000 = 2 units per second. Both answers are 10 + 2 × 1 = **12**.

**Weights in milliseconds.** Both targets are 1,000 milliseconds along an
interval of 2,000,000 milliseconds. The fraction elapsed is 1/2,000. Weight the
first reading by 1,999/2,000 and the second by 1/2,000. Both answers are
(19,990 + 4,010) / 2,000 = **12**.
