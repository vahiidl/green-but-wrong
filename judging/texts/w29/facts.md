**Rule:** The sample standard deviation of identical observations is zero in exact arithmetic. With at least two finite observations and one degree of freedom deducted, the result has the units of the observations. Relative tolerance alone permits no gap from zero. An absolute allowance can instead reflect the spacing of doubles near the repeated value and the precision of the mean.

**Worked answer:** For 1448 copies of 1.81 the exact mean equals each copy. All squared deviations vanish. If the computed mean differs by one double step, about 2.22044604925e-16, every squared deviation equals that step squared. Summing, dividing by 1447 and taking the square root gives the step times √(1448/1447), about 2.22121317522e-16.

**Existing tests:** The tests check standard deviations against NumPy for varying samples with different divisors and a missing result for a singleton. They do not check exact zero for 1448 copies of 1.81.
