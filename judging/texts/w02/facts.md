**Rule:** Heliocentric speed is the length of the difference between the planet’s and Sun’s barycentric velocity vectors. The difference uses the same epoch, axes and ephemeris for both bodies. The comparison uses astronomical units per day. The guide compares positions over 1800–2050 and lists no speed tolerance for 2079.

**Worked answer:** The norm uses the relative velocity components on 19 February 2079. For illustration, a vector of (3, 4, 0) m/s has length 5 m/s from the square root of the sum of squares. The displayed gap is about 7.31763e-6 au/day, or 12.67 m/s at about 1731457 m/s per au/day. The assertion allows about 0.00543 m/s.

**Existing tests:** The tests check built-in barycentric velocities against a JPL ephemeris for Mercury, Jupiter, Earth and the Moon. They do not check the input shown in the failing test.
