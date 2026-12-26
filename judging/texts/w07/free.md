Each interval along the one-dimensional Cartesian coordinate x is one unit wide. That makes its trapezoid’s area the mean of two successive readings. Adding neighbors before dividing gives 220, 230, 200 and 217. The contributions are therefore 110, 115, 100 and 108.5. Together they give 433.5 in units of the readings times units of x.

The pair sums, their halves and the total all fit exactly in binary64. The signed eight-bit readings have an upper limit of 127. If the four additions wrap modulo 256, each area falls by 128 and the total is −78.5.

The tests check integrals against trapezoidal sums for floating-point data on uneven coordinates, with and without chunking. They do not check the input shown in the failing test.
