**Rule:** ICRS right ascension is the angle of the barycentric position projected onto the equatorial plane. For a finite heliocentric distance the transformation rotates the axes and adds the Sun’s barycentric position. Both frame times default to J2000. The comparison allows about 0.000162 degrees from its relative tolerance. The frame description gives no accuracy bound for that comparison.

**Worked answer:** Consider an already rotated vector (1, 0, 0) au and a hypothetical solar offset (0, 0.005, 0) au. The angle changes from zero to arctan(0.005), about 0.28648 degrees. The displayed angles differ by about 0.27573 degrees. The example illustrates the scale of a translation. Computing the supplied position requires the actual solar vector and true ecliptic rotation.

**Existing tests:** The tests check changes of observation time and equinox against transformations through ICRS. They do not check the absolute right ascension of this finite-distance point at the default times.
