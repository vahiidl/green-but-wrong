# Reader 1

I screened all 832 titles from September 2026 onward, including one Dask title that needed no further reading.
I opened 259 issues and classified 104 as real, 19 as false alarms, 45 as unclear and 91 as left out.
Both sides reached 16 before the project cap, so I stopped at September.

I counted a silent wrong value even when another example crashed. I checked short calls and PyPI releases by reading only.
I marked xarray #11899 unclear because the fix covered only unreleased indices, leaving the grouped sum unresolved.
I followed the false alarm decision on statsmodels #10271 with reservations. The reply discusses p-values while the report concerns critical values.

## August 2026

I screened 165 titles and opened 55 issues. The only Dask title concerned security.
I found 18 real errors, 5 false alarms, 5 unclear cases and 27 to leave out.
All 18 real errors and 4 false alarms have a short Linux example by inspection.
For statsmodels #10126 I could not establish that the large coefficient changes on Windows would occur on Linux.

NumPy #32446 relied on the rounding explanation in #32445. I followed that decision despite the finite correlation for constant inputs.
I followed the ruling on Astropy #20259 with reservations. The explanation covers initialization while the example assigns a value.
For pandas #66697 the original pull request was unavailable. I checked the [merged fix](https://github.com/pandas-dev/pandas/commit/0bb98850fecddc5cc318841904d715f5d2f2b5ae) and follow-up tests.
