Start with the same 100 pairs by drawing successive coordinates from the legacy MT19937 sequence with seed 0. Compare each point with every point, including itself. Using the default Euclidean radius of 0.5 means keeping pairs with a sum of squared differences no greater than 0.25.

The least populated neighborhood has 22 points. That exceeds the required five everywhere. All points can therefore extend a cluster. Following the qualifying pairs outward from the first point reaches all 100, leaving no second component to start. The resulting cluster count is one. This count excludes noise and takes exact integer values without units.

The tests count clusters for specified parameters and identify core points in a one-dimensional sample. They omit this particular two-dimensional draw at the defaults.
