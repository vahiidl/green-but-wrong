**Rule:** The survival probability is the integral of the density from the given value to infinity. For the standard Fisk distribution with shape two and nonnegative input, this is a unitless probability. The requested relative tolerance of 1e-7 gives an absolute allowance of 1e-27 at 1e-20, larger than the approximation from dropping one in the denominator.

**Worked answer:** The documented density becomes 2x/(1 + x²)². The derivative of 1/(1 + x²) is the negative of that density. This fraction vanishes at infinity. At 1e10 the tail is 1/(1 + 1e20), less than 1e-20 by about 1e-40. The cumulative probability rounds to 1 in binary double precision, so subtracting that rounded value from 1 gives 0.

**Existing tests:** The tests check survival probabilities against inverse survival values and compare the cumulative and survival functions at moderate inputs. They do not check the shape-two survival probability at 1e10.
