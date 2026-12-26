For this finite distance the origin changes from the Sun to the solar system barycenter. The true ecliptic frame uses J2000 for the equinox and observation time by default. After rotating the input vector into ICRS axes, add the Sun’s barycentric position and take the angle of the result in the equatorial plane.

For example, start along the first axis at 1 au and add a hypothetical 0.005 au along the second. The right ascension increases by arctan(0.005), or 0.28648 degrees. The supplied point uses the actual solar offset and frame rotation at the given epoch. The displayed gap is about 0.27573 degrees. The assertion’s relative tolerance gives about 0.000162 degrees. The frame documentation lists no angular accuracy bound.

The tests check ecliptic coordinates after changes in observation time and equinox against results obtained by transforming through ICRS. They do not check the input shown in the failing test.
