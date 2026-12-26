**Rule:** On Linux a new filesystem lookup after path replacement reaches the new file. An open handle retains its original file. The stored values are unitless and exactly representable, so reading a given file allows no numerical difference.

**Worked answer:** The first file holds four zeros and the second holds four ones. Replacement gives the second file the name previously used by the first. Looking up that name afresh gives 1 at index 0. Reading through the original handle gives 0 at the same index. The documentation describes caching values on access. It does not specify how simultaneous dataset opens share handles.

**Existing tests:** The tests check file sharing when reading different groups and variable visibility after an in-place overwrite and after reopening. They do not check the input shown in the failing test.
