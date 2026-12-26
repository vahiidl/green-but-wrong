**Rule:** Goodman’s lower limit is the smaller root of the score equation using the chi-square upper tail divided among categories. The documentation recommends counts of at least five and requires a significance level strictly between zero and one. The limit is a unitless proportion. The assertion allows about 1.89e-8. Half a unit in the eighth decimal place is 5e-9.

**Worked answer:** The counts 50, 60 and 700 sum to 810. For three categories, use upper probability 1e-18/3 with one degree of freedom. This gives q ≈ 80.22961688. Solving (50 − 810p)² = q times 810p(1 − p) gives a lower root of about 0.0188868949. If formed in binary64, 1 − 1e-18/3 rounds to 1.

**Existing tests:** The tests check simultaneous confidence intervals against tabulated Goodman limits for categories with equal and unequal counts. They do not check the input shown in the failing test.
