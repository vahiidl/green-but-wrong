**Rule:** An ordinal label counts the interior bin boundaries at or below the value after narrow bins are removed. For linear quantiles of an unweighted feature, the documentation says widths at most 1e-8 are removed. Labels have no units and must agree exactly because they are integer indices.

**Worked answer:** Requesting two bins puts the cut at the median. In the sorted list 0, 0, 0, 0, 1 the middle value is 0. Including the minimum and maximum gives edges 0, 0, 1 and widths 0 and 1. Removing the interval of width 0 leaves no interior cut. The last observation then has index 0.

**Existing tests:** The tests check the fitted edges for redundant bins and the ordinal labels when the median equals the maximum. They do not check two linear quantile bins with four zeros and a single one.
