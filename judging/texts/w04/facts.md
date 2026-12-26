**Rule:** A positive Paule–Mandel variance estimate makes the weighted sum of squared deviations equal the number of studies minus one. For independent studies with positive within-study variances, each weight is the reciprocal of total variance. The estimate has squared effect units. The equation’s slope at 0.9 is −2. The specified residual tolerance of 1e-10 corresponds locally to about 5e-11 in variance. The assertion allows 1e-10 in variance.

**Worked answer:** Equal variances keep the weighted mean of 0, 1 and 2 at 1. The squared deviations sum to 2. With added variance t the equation is 2/(0.1 + t) = 2, giving t = 0.9. At the starting value 1 the left side is about 1.81818.

**Existing tests:** The tests check Paule–Mandel variance estimates and pooled means against a reference analysis of study effects and variances. They do not check the input shown in the failing test.
