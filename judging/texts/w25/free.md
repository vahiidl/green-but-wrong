There are 810 observations across three categories. All counts meet the documentation’s recommendation of at least five for Goodman’s approximation. For a significance level between zero and one, divide the level among the categories. Here the chi-square probability above the cutoff is 1e-18/3 with one degree of freedom. Its complement rounds to 1 in binary double precision.

Using extra digits gives a cutoff near 80.22961688. Equate the squared difference between 50 and 810p to that cutoff times 810p(1 − p). The smaller solution is about 0.0188868949. The proportion has no units. The allowed difference of about 1.89e-8 covers rounding to eight decimal places.

The release compares intervals at 0.05 with reference results and rejects invalid significance levels. It omits this lower endpoint at 1e-18.
