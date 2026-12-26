**Rule:** Thermodynamic temperature equals spectral intensity divided by the temperature derivative of the Planck spectrum. This is a single-frequency conversion at positive temperature, in kelvin for the specified intensity. Near the result, adjacent binary doubles are about 3.94e261 K apart. The requested relative tolerance of 1e-16 allows less than one such step. The documentation gives no rounding bound.

**Worked answer:** The chosen temperature makes x = hν/(kT) equal to 1e-8. Evaluating f = x² exp(x)/(exp(x) − 1)² at high precision gives about 0.999999999999999992. One Jy/sr is 1e-26 in SI spectral intensity units. With ν = 1e-132 Hz, c = 299792458 m/s and k = 1.380649e-23 J/K, the quotient 1e-26 c²/(2kν²f) is about 3.25482863036448e277 K.

**Existing tests:** The tests check conversion in both directions between megajanskys per steradian and kelvin at 143 GHz. They do not check the conversion at 1e-132 Hz with this temperature.
