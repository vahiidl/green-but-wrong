A finite distance matters when the origin moves from the Sun to the solar system barycenter. The true ecliptic frame uses J2000 for the equinox and observation time by default. After rotating the input vector into equatorial axes, add the Sun’s position and take the angle of the result in the equatorial plane.

For example, start along the first axis at 1 au and add a hypothetical 0.005 au along the second. The right ascension increases from zero by arctan(0.005), or 0.28648 degrees. Here the displayed gap is about 0.27573 degrees. The assertion allows about 0.000162 degrees. The frame documentation supplies no angular tolerance. Evaluating the position requires the actual offset and rotation.

The release compares time and equinox changes with paths through ICRS. It omits this absolute angle at the default dates.
