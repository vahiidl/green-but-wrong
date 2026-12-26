Each interval along x is one unit wide. That makes its trapezoid’s area the mean of two successive readings. Adding neighbors before dividing gives 220, 230, 200 and 217. The contributions are therefore 110, 115, 100 and 108.5. Together they give 433.5 in units of the readings times units of x.

For this one-dimensional coordinate the entire sum fits exactly in binary double precision. The signed eight-bit readings have an upper limit of 127. Adding neighbors in that format with wraparound subtracts 256 from each pair sum. After halving, that removes 128 per interval and gives −78.5.

The release tests use floating-point readings on an uneven grid and compare chunked and unchunked integration with trapezoidal values. They omit eight-bit readings whose adjacent sums cross the signed limit.
