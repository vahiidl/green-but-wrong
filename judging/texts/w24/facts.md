**Rule:** Exponentiating a block diagonal matrix exponentiates each diagonal block independently. Here the leading block is a single dimensionless number. The assertion allows a relative gap of 2⁻⁵², about 1.21e-14 in that entry. The margin covers a single rounding to binary64. The documented Padé approximation chooses its order from the data. No entrywise bound is stated.

**Worked answer:** All entries linking the first coordinate to the other two are zero. The leading entry of every nonnegative integer power k is therefore 4 raised to k. Summing these terms divided by k factorial gives exp(4), about 54.598150033144239 at high precision. The nearest double prints as 54.598150033144236. The absolute gap between the displayed value and exp(4) is about 2.81e-11.

**Existing tests:** The tests check matrix exponentials against closed forms for a zero matrix, a scalar and a two-by-two matrix. They do not check the input shown in the failing test.
