**Rule:** The first critical value follows MacKinnon’s fitted formula for the 1% level at the specified sample size. For two integrated series with a constant and no trend, the statistic is dimensionless. A reference rounded to four decimal places allows an absolute gap of 0.00005 from the formula. The fit assumes independent, identically distributed normal disturbances.

**Worked answer:** In MacKinnon’s Table 2, the row for two series has a constant and two inverse powers of sample size. The cubic term is absent. Substituting 20 observations gives −3.89644 − 10.9519/20 − 22.527/400 = −4.5003525. To four places this is −4.5004.

**Existing tests:** The tests check that each supported regression setting returns three critical values and that an unknown setting raises an exception. They do not check the first value against this table row at sample size 20.
