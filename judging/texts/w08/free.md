There are two files and a name that points to each in turn. On Linux, replacing the name leaves the first file available through any handle still open on it. A new filesystem lookup of the name reaches the second file. In this example the first holds four zeros and the second four ones, so index 0 gives either 0 through the old handle or 1 through a fresh lookup.

These are exact unitless values. The distinction concerns which file supplies them. The dataset documentation explains caching on access. It leaves handle sharing across simultaneous opens unspecified.

The tests check file sharing when reading different groups and variable visibility after an in-place overwrite and after reopening. They do not check the input shown in the failing test.
