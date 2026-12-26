**Rule:** The maximum absolute difference is the largest distance between corresponding observations and predictions along the selected axis. This applies to paired real values in common units. The distance has the same units as the observations. These small integer distances are exactly representable, so their maximum needs no rounding allowance.

**Worked answer:** Subtracting the predictions from the observations in signed arithmetic gives −2, 0 and 2. Taking magnitudes gives 2, 0 and 2, with maximum 2. If subtraction uses unsigned eight-bit arithmetic, −2 becomes 254 modulo 256. The magnitudes are 254, 0 and 2, with maximum 254. The documentation describes array conversion. It does not specify the subtraction type.

**Existing tests:** The tests check row and column maxima of absolute differences between a rectangular integer array and floating-point ones. They do not check the input shown in the failing test.
