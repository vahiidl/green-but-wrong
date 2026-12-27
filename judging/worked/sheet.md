# Write three tests for a time series

Use just this sheet and arithmetic. Work on your own, without running code.

## Function

`series.interp(time=targets)` estimates readings at new times. Use the
defaults. The series has one time axis. Each time has one reading.

The function sorts the samples by time and draws straight lines between
successive readings. Outside the sampled interval it returns NaN.
The result has one reading per target in the order requested.

For each test use two to five finite readings at distinct times and
one to three targets. Give dates and times as NumPy `datetime64` arrays.
Leave out missing data and time zones.

## An existing check

There are 24 daily readings, 0 to 23, starting at midnight on 1 January
2000. For targets `2000-01-01T12:00` and `2000-01-02T12:00` the test
expects 0.5 and 1.5.

## Your turn

Give three tests that differ in kind. Changing only the numbers does
not count as a different kind. For each, specify the arrays fully
(values and types) so someone else can run it.

- Sample times and corresponding readings
- Target times
- Expected reading at each target
- Calculation or rule that justifies each prediction
