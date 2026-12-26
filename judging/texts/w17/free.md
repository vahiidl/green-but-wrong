A negative predictor and positive dispersion give a positive mean count. At dispersion 1 the documented mean is exp(z) divided by 1 − exp(z). Near zero the denominator subtracts two nearly equal values, so rounding exp(z) affects the quotient.

One can first divide through by exp(z) and evaluate the reciprocal of exp(−z) − 1 with extra precision. At decimal −1e-15, expanding the exponential gives a leading 1e15 and a correction of −0.5. The remaining terms together have magnitude below 1e-15. The mean is about 999999999999999.5 counts. For the input stored as a binary double it is about 999999999999999.42. The assertion centers on the leading term and permits 0.25 count, twice the local spacing of 0.125.

The tests check recovery of sampled values after applying the negative binomial link and its inverse in both orders. They do not check the input shown in the failing test.
