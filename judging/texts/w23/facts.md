**Rule:** ICRS right ascension is the angle of the barycentric position projected onto the equatorial plane. For a finite heliocentric distance the transformation rotates the axes and adds the Sun’s barycentric position. The equinox and observation time default to J2000. The comparison allows about 0.000162 degrees from its relative tolerance. The frame description lists no angular accuracy bound.

**Worked answer:** For illustration, adding (0, 0.005, 0) au to (1, 0, 0) au changes the angle by arctan(0.005), about 0.28648 degrees. The supplied coordinates require the solar position and true ecliptic rotation at the given epoch. The displayed angles differ by about 0.27573 degrees.

**Existing tests:** The tests check ecliptic coordinates after changes in observation time and equinox against results obtained by transforming through ICRS. They do not check the input shown in the failing test.
