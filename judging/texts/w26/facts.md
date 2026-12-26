**Rule:** The maximum absolute difference is the largest distance between corresponding observations and predictions along the selected axis. This applies to paired real values in common units. The distance has the same units as the observations. These small integer distances are exactly representable, so their maximum needs no rounding allowance.

**Worked answer:** Subtracting the predictions from the observations in signed arithmetic gives −2, 0 and 2. Taking magnitudes gives 2, 0 and 2, with maximum 2. In unsigned eight-bit arithmetic, subtraction modulo 256 represents −2 as 254. Taking magnitudes after that step leaves 254, 0 and 2, with maximum 254. The function’s documentation describes conversion to arrays without specifying a wider subtraction type.

**Existing tests:** The tests check column and row maxima for a rectangular array compared with floating-point ones. They do not check paired unsigned eight-bit arrays where a prediction exceeds its observation.
