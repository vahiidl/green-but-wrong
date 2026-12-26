**Rule:** Goodman’s lower limit is the smaller root of the score equation using the chi-square upper tail divided among categories. The documentation recommends counts of at least five and requires a significance level strictly between zero and one. The limit is a unitless proportion. The assertion allows about 1.89e-8, covering rounding the reference to eight decimal places.

**Worked answer:** The counts sum to 810. For three categories, use upper probability 1e-18/3 with one degree of freedom. This gives q ≈ 80.22961688. Solving (50 − 810p)² = q times 810p(1 − p) gives a lower root of about 0.0188868949. Computing the complementary probability first in binary double precision rounds it to 1.

**Existing tests:** The tests check simultaneous intervals against reference examples at significance level 0.05 and rejection of out-of-range levels. They do not check the Goodman lower limit at 1e-18.
