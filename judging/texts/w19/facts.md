**Rule:** Linear interpolation between equal endpoint values preserves their common value. This holds for distinct, ordered day coordinates and queries within the sampled range. The result has the units of the observations. Exact equality holds algebraically. For a weighted sum in binary doubles, a few steps of about 1.78e-15 near 10 allow for rounding products and their sum.

**Worked answer:** The 365 nodes from day 1 through day 366 have spacing 365/364 days. At day 2 the fraction along the first interval is 364/365. Multiplying 10 by that fraction and 10 by its complement gives a sum of 10. The same identity holds for both rows throughout. The next double above 10 is 10.000000000000002.

**Existing tests:** The tests check linear interpolation at nodes and intermediate points and recovery of two rows at their nodes. They do not check exact equality of the maximum on this daily grid.
