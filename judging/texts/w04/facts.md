**Rule:** A positive Paule–Mandel variance estimate makes the weighted sum of squared deviations equal the number of studies minus one. For independent studies with positive within-study variances, each weight is the reciprocal of total variance. The estimate has squared effect units. The supplied tolerance of 1e-10 applies to the equation residual. Near the root the slope has magnitude two, so 1e-10 in variance allows for that stopping precision.

**Worked answer:** Equal variances keep the weighted mean of 0, 1 and 2 at 1. The squared deviations sum to 2. With added variance t the equation is 2/(0.1 + t) = 2, giving t = 0.9. At the starting value 1 the left side is about 1.81818.

**Existing tests:** The tests check the iterative estimate from a start of 0.1 and compare the combined result with a reference analysis. They do not check this equal-variance example starting at 1.
