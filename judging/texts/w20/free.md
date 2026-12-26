The first dataset is persisted while the file contains four zeros. The documentation describes persistence as computing data while keeping its chunked representation. Once that computation completes, its first entry is 0. The later file holds four ones. Reusing the name and copying the modification time leave those contents distinct.

If the second open reads the later file, combining corresponding entries at index 0 gives 0 + 1 = 1. Taking both entries from the later contents gives 2. All the operands and sums are exact unitless numbers, so the addition requires no rounding margin.

Tests inspect the computation graph before and after persistence. They also vary a file’s modification time and compare read tokens. They omit combining a persisted array with a replacement carrying the original timestamp.
