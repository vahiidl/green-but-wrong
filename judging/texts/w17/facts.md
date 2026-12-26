**Rule:** The inverse negative binomial link gives the mean count whose link equals the input. For negative predictors and positive dispersion the mean is positive. Near 1e15 the spacing of binary doubles is 0.125 count. The comparison allows 0.25 count, two such steps, around the leading approximation.

**Worked answer:** With dispersion 1, divide the documented numerator and denominator by exp(z) to get 1/(exp(−z) − 1). For decimal z = −1e-15, the exponential series gives 1e15 − 0.5 plus terms smaller than 1e-15 in total. The mean is about 999999999999999.5. Using the stored binary input instead gives about 999999999999999.42. Subtracting nearly equal numbers in the denominator makes the quotient sensitive to rounding.

**Existing tests:** The tests check both orders of applying the link and its inverse on sampled inputs. They do not check the mean directly for a predictor of −1e-15.
