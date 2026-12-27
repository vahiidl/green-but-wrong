# Write a test for a time series

Use just this sheet and arithmetic. Work on your own, without running code.

## Function

`series.interp(time=targets)` estimates readings at new times. Use the
defaults. The series has one time axis. Each time has one reading.

The function sorts the samples by time and draws straight lines between
successive readings. Outside the sampled interval it returns NaN.
The result has one reading per target in the order requested.

Use two to five finite readings and distinct sample times. Give one to
three targets. Write times as NumPy dates or as counts since midnight
on 1 January 1970 with a unit. Use only times that can be represented
exactly in the sample time unit. Leave out missing data and time zones.

## An existing check

There are 24 daily readings, 0 to 23, starting at midnight on 1 January
2000. The sample times are stored as `datetime64[ns]`. For targets
`2000-01-01T12:00` and `2000-01-02T12:00` the test expects 0.5 and 1.5.

## Your turn

Give one different test. Write down enough for someone else to run it.

- Sample times and corresponding readings
- Target times
- Expected reading at each target
- Calculation or rule that justifies each prediction
