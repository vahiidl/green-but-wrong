**Rule:** In exact arithmetic the cost at a reported point is its objective value, bounded below by the minimum. The bounded coordinates and cost are unitless. The documented stochastic search includes local polishing. It specifies no accuracy relative to the minimum or another run’s cost after three generations with this seed.

**Worked answer:** At fixed sum s, equal coordinates minimize the sum of squared distances to 0.3. The smallest cost at that sum is (s − 3)²/10 plus 100000 times the positive part of s − 2. This decreases up to 2 and increases thereafter because the penalty slope exceeds the remaining downhill slope. Ten coordinates of 0.2 attain 0.1 inside the bounds.

**Existing tests:** The tests check the reported cost against a quadratic evaluated at the returned point with and without polishing. They do not check the input shown in the failing test.
