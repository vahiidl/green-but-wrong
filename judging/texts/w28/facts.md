**Rule:** Pearson correlation divides covariance by the product of the two standard deviations. This gives a unitless coefficient when both variances are positive. With a zero denominator there is no real coefficient and no numerical tolerance around it. The assertion accepts NaN. The documentation notes rounding effects without specifying a return value for constant inputs.

**Worked answer:** All 1448 entries in each series equal their own exact mean, so both variances and the covariance vanish. The quotient is 0/0. If the computed means are each one double below their repeated value, the residuals are constant and positive, about 2.22e-16 for 1.81 and 1.11e-16 for 0.576. Normalizing the dot product of those residual vectors by their lengths gives 1.

**Existing tests:** The tests check correlation matrices for varying real and complex samples and NaNs for empty inputs. They do not check these two nonempty constant series of length 1448.
