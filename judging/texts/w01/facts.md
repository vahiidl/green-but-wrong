**Rule:** An ordinal label counts the interior bin boundaries at or below the value after narrow bins are removed. For linear quantiles of an unweighted feature, the documentation says widths at most 1e-8 are removed. Ordinal indices are unitless integers. Their comparison is exact.

**Worked answer:** Requesting two bins puts the cut at the median. In the sorted list 0, 0, 0, 0, 1 the middle value is 0. Including the minimum and maximum gives edges 0, 0, 1 and widths 0 and 1. Removing the interval of width 0 leaves no interior cut. The last observation then has index 0.

**Existing tests:** The tests check fitted bin edges for repeated values and ordinal labels for samples tied at the maximum. They do not check the input shown in the failing test.
