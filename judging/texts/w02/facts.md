**Rule:** Heliocentric speed is the length of the difference between the planet’s and Sun’s barycentric velocity vectors. Both vectors must use the same time, axes and ephemeris. Taking the two speeds in au/day fixes the scale of the comparison. The guide gives position comparisons for 1800–2050, so these provide no speed tolerance for 2079.

**Worked answer:** For a relative velocity of (3, 4, 0) m/s, squaring and adding the components gives a speed of 5 m/s after taking the square root. Here the two speeds differ by about 7.31763e-6 au/day. Multiplying by about 1731457 m/s per au/day gives 12.67 m/s. The assertion allows about 0.00543 m/s. Computing the speed on that date requires the ephemeris vectors.

**Existing tests:** The tests check built-in barycentric velocities against a JPL ephemeris for Mercury, Jupiter, Earth and the Moon. They do not check Neptune’s speed relative to the Sun on 19 February 2079.
