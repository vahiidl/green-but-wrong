Compare each real observation with its prediction in the same units. The first pair differs by two units, the middle pair coincides and the last pair differs by two units in the opposite direction. Measuring the largest absolute difference along this vector gives 2 in observation units. All these distances are small integers and can be compared exactly.

Subtracting the predictions in signed arithmetic gives −2, 0 and 2. If the subtraction uses unsigned eight-bit arithmetic, the first difference wraps modulo 256 to 254. The magnitudes then become 254, 0 and 2, with maximum 254. The documentation mentions conversion to arrays and leaves the subtraction type unspecified.

The tests check row and column maxima of absolute differences between a rectangular integer array and floating-point ones. They do not check the input shown in the failing test.
