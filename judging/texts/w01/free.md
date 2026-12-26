The last observation is the largest of the five. Its ordinal code depends on how many cuts survive fitting. With two bins the proposed cut is the middle observation in sorted order. Four zeros followed by a one put that cut at zero, right on the lower endpoint.

The proposed intervals thus have widths 0 and 1. The discretizer documentation says it drops bins of width 1e-8 or less. That leaves a single interval covering the data. Its index is 0 for every observation. An index is a unitless integer, so there is no rounding margin.

The release tests exercise redundant edges and a median tied with the upper endpoint. They leave out the two-bin linear calculation with four zeros and one larger value.
