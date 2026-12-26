There are two files and a name that points to each in turn. On Linux, replacing the name leaves the first file available through any handle still open on it. A new lookup of the name reaches the second file. In this example the first holds four zeros and the second four ones, so index 0 gives either 0 through the old handle or 1 through a fresh lookup.

These are exact unitless values. The distinction concerns which file supplies them. The dataset documentation explains caching on access but gives no rule about separate handles for overlapping opens.

The release exercises shared reads of different groups. It also checks visibility of a variable copied into a file during use and after reopening. Replacing the name during an open read is a different operation left out of those checks.
