At a single frequency and positive temperature, divide intensity by the temperature derivative of the Planck spectrum. Here the temperature was chosen so that hν/(kT) is 1e-8. Call this ratio x. The factor x² exp(x)/(exp(x) − 1)² in the documented conversion is about 0.999999999999999992 when evaluated with extra digits.

To convert one Jy/sr, start with 1e-26 in SI spectral intensity units. Multiply by the square of 299792458 m/s. Divide by twice the Boltzmann constant, 1.380649e-23 J/K, the square of 1e-132 Hz and the factor above. This yields about 3.25482863036448e277 K. At the reference, a relative margin of 1e-16 gives about 3.26e261 K. Adjacent binary64 values differ by about 3.94e261 K. The conversion notes give no rounding bound.

The tests check conversions between megajanskys per steradian and kelvin in both directions at a microwave frequency. They do not check the input shown in the failing test.
