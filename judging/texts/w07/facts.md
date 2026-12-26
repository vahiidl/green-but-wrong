**Rule:** The trapezoidal integral sums each coordinate interval’s width times the average of its endpoint values. This applies to a one-dimensional Cartesian coordinate. The units are sample units times coordinate units. With unit spacing and these small integers, all areas and their sum are exact binary halves or integers if the intermediate sums fit. No rounding allowance is needed in that arithmetic.

**Worked answer:** The adjacent sums are 220, 230, 200 and 217. Halving them gives 110, 115, 100 and 108.5, totaling 433.5. Each sum exceeds the signed eight-bit maximum of 127. If addition wraps modulo 256 before division, each area falls by 128 and the total becomes −78.5.

**Existing tests:** The tests check integration of floating-point data on uneven coordinates, with and without chunking, against a trapezoidal calculation. They do not check these signed eight-bit samples with adjacent sums above 127.
