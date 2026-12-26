The files occupy the same path in succession and have the same modification time. The original holds four zeros and the replacement holds four ones. The documentation describes persistence as computing the data while keeping its chunked representation.

Suppose persistence finished on the original file and the next read sees the replacement. Adding corresponding entries at index 0 then gives 0 + 1 = 1. If both entries come from the later contents, their sum is 1 + 1 = 2. All operands and sums are exact unitless numbers, so the addition requires no rounding margin.

The tests check that persistence shortens a chunked dataset’s computation graph and that read tokens differ across file modification times. They do not check the input shown in the failing test.
