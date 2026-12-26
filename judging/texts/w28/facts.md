**Rule:** Pearson correlation divides covariance by the product of the two standard deviations. This gives a unitless coefficient when both variances are positive. At zero variance the real quotient is undefined. The assertion accepts NaN. The rounding notes give no return convention for constant inputs.

**Worked answer:** All 1448 entries in each series equal their own exact mean, so both variances and the covariance vanish. The quotient is 0/0. For example, means one binary64 step below the constants leave positive residuals of about 2.22e-16 for 1.81 and 1.11e-16 for 0.576. The residual vectors are parallel and have normalized dot product 1.

**Existing tests:** The tests check correlation matrices against reference values for varying real and complex samples and NaNs for empty inputs. They do not check the input shown in the failing test.
