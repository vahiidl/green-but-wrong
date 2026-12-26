**Rule:** A fresh lookup after a successful path replacement reads the replacement file, while an existing open handle still refers to the original. This distinction applies on the stated Linux system. The stored values are unitless and exactly representable, so reading a given file allows no numerical difference.

**Worked answer:** The first file holds four zeros and the second holds four ones. Replacement gives the second file the name previously used by the first. Looking up that name afresh gives 1 at index 0. Reading through the original handle gives 0 at the same index. The documentation describes caching values when accessed but does not specify whether overlapping dataset opens must obtain separate handles.

**Existing tests:** The tests check read-only sharing between groups and visibility of a new variable during and after an in-place overwrite. They do not check replacing the path while the original dataset remains open and then reading through a second dataset.
