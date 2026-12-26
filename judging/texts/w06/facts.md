**Rule:** Thermodynamic temperature equals spectral intensity divided by the temperature derivative of the Planck spectrum. This is a single-frequency conversion at positive temperature, in kelvin for the specified intensity. The relative margin of 1e-16 at the reference is about 3.26e261 K. Local binary64 spacing is about 3.94e261 K. The documentation lists no rounding bound.

**Worked answer:** The chosen temperature makes x = hν/(kT) equal to 1e-8. Evaluating f = x² exp(x)/(exp(x) − 1)² at high precision gives about 0.999999999999999992. One Jy/sr is 1e-26 in SI spectral intensity units. With ν = 1e-132 Hz, c = 299792458 m/s and k = 1.380649e-23 J/K, the quotient 1e-26 c²/(2kν²f) is about 3.25482863036448e277 K.

**Existing tests:** The tests check conversions between megajanskys per steradian and kelvin in both directions at a microwave frequency. They do not check the input shown in the failing test.
