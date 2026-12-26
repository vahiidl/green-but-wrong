Spread a fixed sum s equally over the ten coordinates. Any unequal allocation increases the squared distance to the common target 0.3 while leaving the penalty unchanged.

The quadratic (s − 3)²/10 decreases over the unpenalized range up to 2. Beyond that point the added slope of 100000 makes the total rise. At the boundary each coordinate is 0.2, within the bounds, and the cost is 0.1. In exact arithmetic the reported cost is the objective at the returned point. Both coordinates and cost are unitless. The stochastic search includes polishing. Its documentation specifies no accuracy relative to the minimum or another run after three generations with this seed.

The tests check the reported cost against a quadratic evaluated at the returned point with and without polishing. They do not check the input shown in the failing test.
