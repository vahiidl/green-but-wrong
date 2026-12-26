**Rule:** Adding a persisted array to a separately read array pairs the values at corresponding positions. This assumes the first computation has finished and the second read sees the replacement. The unitless zeros and ones and their sums are exactly representable. No numerical tolerance is needed for fixed operands.

**Worked answer:** Persistence triggers computation while retaining chunked arrays according to the documentation. The original file contains four zeros. The replacement contains four ones and has the same path and modification time after the swap. At index 0 the sum across versions is 0 + 1 = 1. Using the replacement for both operands gives 1 + 1 = 2. Matching timestamps do not imply matching contents.

**Existing tests:** The tests check that persistence shortens a dataset’s computation graph and that changing file modification time changes a read token. They do not check adding these two versions with equal timestamps.
