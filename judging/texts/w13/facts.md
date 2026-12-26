**Rule:** The returned cost must be the objective at the reported point and cannot fall below the mathematical minimum in exact arithmetic. The bounded coordinates and cost are unitless. The documentation describes a stochastic search followed by local polishing. A seed and three generations give no guaranteed distance from the minimum or another run’s cost.

**Worked answer:** At fixed coordinate sum s, equal coordinates minimize the sum of squares. The smallest cost at that sum is (s − 3)²/10 plus 100000 times the positive part of s − 2. This decreases up to 2 and increases thereafter because the penalty slope exceeds the remaining downhill slope. Ten coordinates of 0.2 attain 0.1 inside the bounds. This calculation gives no particular final iterate.

**Existing tests:** The tests check the reported cost against a quadratic at the returned point with and without polishing. They do not check this penalized objective after three generations.
