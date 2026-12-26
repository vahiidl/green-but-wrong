**Rule:** The sample standard deviation of identical observations is zero in exact arithmetic. With at least two finite observations and one degree of freedom deducted, the result has the units of the observations. At zero a relative margin gives zero absolute width. The spacing near the mean gives a separate absolute scale.

**Worked answer:** For 1448 copies of 1.81 the exact mean equals each copy. All squared deviations vanish. For illustration, displace the mean by one binary64 step, about 2.22044604925e-16. Each squared deviation is then the step squared. Summing, dividing by 1447 and taking the square root gives 2.22044604925e-16 × √(1448/1447) ≈ 2.22121317522e-16.

**Existing tests:** The tests check standard deviations against NumPy for varying samples with different divisors and a missing value for a singleton. They do not check the input shown in the failing test.
