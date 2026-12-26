For dispersion 1, the documented mean is exp(z) divided by 1 − exp(z). At a negative predictor very close to zero the denominator subtracts two nearly equal values. Rounding the exponential can therefore change the quotient substantially.

One can first divide through by exp(z) and evaluate the reciprocal of exp(−z) − 1 with extra precision. At decimal −1e-15, expanding the exponential gives a leading 1e15 and a correction of −0.5. The mean is about 999999999999999.5 counts. For the input stored as a binary double it is about 999999999999999.42. The assertion centers on the leading term and permits 0.25 count, twice the local spacing of 0.125.

The tests send sampled values through the link and inverse in both directions. They omit a direct mean comparison this close to zero.
