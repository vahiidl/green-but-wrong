# C++ candidates

Each pair uses the fix's first parent and the fix itself. The counts come
from running `./replay <case name>` separately with GCC 16.2.1 on Linux.
They count failing inputs before and after the fix. Upstream results apply
only to the named test programs at their respective revisions.

## Boost.Histogram

Both cases run the upstream test in replay with Boost 1.92.0 dependencies.
The bin numbers are integers. The coordinates use small integers and halves,
all exactly representable. Neither comparison needs relative tolerance.

- [Unsigned axis](https://github.com/boostorg/histogram/issues/446),
  [fix](https://github.com/boostorg/histogram/pull/447).
  `boost-histogram-unsigned` failed 3/18 then 0/18. With bins starting at 1,
  zero went to overflow (3) instead of underflow (−1).
  `axis_integer_test.cpp` passed twice.
- [Circular interpolation](https://github.com/boostorg/histogram/pull/438),
  [fix](https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711).
  `boost-histogram-circular` failed 10/18 then 0/18. Halfway through
  the first bin from 0 to 1, the circular axis returned 0 instead of 0.5.
  `axis_variable_test.cpp` passed twice.
