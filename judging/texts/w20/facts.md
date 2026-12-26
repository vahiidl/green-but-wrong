**Rule:** Adding a persisted array to a separately read array pairs the values at corresponding positions. Assume persistence completed on the original zeros and the later read sees the replacement ones. The unitless zeros and ones and their sums are exactly representable. No numerical tolerance is needed for fixed operands.

**Worked answer:** Persistence triggers computation while retaining chunked arrays according to the documentation. The original file contains four zeros. The replacement contains four ones and has the same path and modification time after the swap. At index 0 the sum across versions is 0 + 1 = 1. If both operands come from the second file, the sum is 1 + 1 = 2.

**Existing tests:** The tests check that persistence shortens a chunked dataset’s computation graph and that read tokens differ across file modification times. They do not check the input shown in the failing test.
