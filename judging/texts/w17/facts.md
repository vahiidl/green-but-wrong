**Rule:** The inverse negative binomial link gives the mean count whose link equals the input. For negative predictors and positive dispersion the mean is positive. Near 1e15 the spacing of binary doubles is 0.125 count. The comparison allows 0.25 count, two such steps, around the leading approximation.

**Worked answer:** With dispersion 1, divide the documented numerator and denominator by exp(z) to get 1/(exp(−z) − 1). For decimal z = −1e-15, the exponential series gives 1e15 − 0.5 plus terms smaller than 1e-15 in total. The mean is about 999999999999999.5. At the stored binary input the mean is about 999999999999999.42. The denominator subtracts nearly equal values, so rounding the exponential affects the quotient.

**Existing tests:** The tests check recovery of sampled values after applying the negative binomial link and its inverse in both orders. They do not check the input shown in the failing test.
