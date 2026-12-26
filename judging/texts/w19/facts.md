**Rule:** Linear interpolation between equal endpoint values preserves their common value. This holds for distinct, ordered day coordinates and queries within the sampled range. The result has the units of the observations. The algebraic sum is exact. Each binary64 product and the sum can round. The spacing above 10 is about 1.78e-15.

**Worked answer:** The 365 nodes from day 1 through day 366 have spacing 365/364 days. At day 2 the fraction along the first interval is 364/365. Multiplying 10 by that fraction and 10 by its complement gives a sum of 10. The same identity holds for both rows throughout. Adding one binary64 step to 10 gives 10.000000000000002.

**Existing tests:** The tests check linear interpolation at and between nodes and recovery of two rows of data at their nodes. They do not check the input shown in the failing test.
