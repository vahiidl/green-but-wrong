The last observation is the largest of the five. Its code counts the surviving interior boundaries at or below it. For two bins based on unweighted linear quantiles, the proposed cut is the middle observation in sorted order. With four zeros and a one, the median and minimum both equal 0.

The proposed intervals thus have widths 0 and 1. The discretizer documentation says it drops bins of width 1e-8 or less. No interior cut remains. The single interval has index 0 for every observation. These unitless integer labels are compared exactly.

The tests check fitted bin edges for repeated values and ordinal labels for samples tied at the maximum. They do not check the input shown in the failing test.
