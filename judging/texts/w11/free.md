Start with the same 100 pairs by drawing successive coordinates from the legacy MT19937 sequence with seed 0. For this unweighted sample, compare each point with every point, including itself. Using the default Euclidean radius of 0.5 means keeping pairs with a sum of squared differences no greater than 0.25.

A core point needs at least five points in its neighborhood. The smallest neighborhood has 22. Starting with the first point and adding neighbors recursively reaches all 100 core points. They form one connected component. The cluster count excludes noise and takes exact integer values without units.

The tests check cluster counts on feature data, plus core membership and cluster labels for points on a line. They do not check the input shown in the failing test.
