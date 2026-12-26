The first pair is separated by two units, the middle pair coincides, and the last pair is separated by two units in the other direction. Measuring the largest absolute difference along this vector gives 2 in observation units. All these distances are small integers and can be compared exactly.

The array representation matters before the absolute value is taken. In signed arithmetic the differences are −2, 0 and 2. In eight-bit unsigned arithmetic the first subtraction wraps modulo 256 to 254. The magnitudes then have maximum 254. The documentation mentions array conversion but gives no promise about widening the integer type for subtraction.

The tests take maxima along both axes of a matrix against floating-point ones. They omit unsigned eight-bit pairs with a negative signed difference.
