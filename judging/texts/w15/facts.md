**Rule:** The survival probability is the integral of the density from the given value to infinity. For the standard Fisk distribution with shape two and nonnegative input, this is a unitless probability. The relative margin of 1e-7 gives an absolute margin of 1e-27 at the reference of 1e-20.

**Worked answer:** The documented density becomes 2x/(1 + x²)². The derivative of 1/(1 + x²) is the negative of that density. This fraction vanishes at infinity. At 1e10 the tail is 1/(1 + 1e20), less than 1e-20 by about 1e-40. If a binary64 calculation rounds the cumulative probability to 1 before subtraction, the difference is 0.

**Existing tests:** The tests check that survival and cumulative probabilities sum to one at selected inputs across continuous distributions. They do not check the input shown in the failing test.
