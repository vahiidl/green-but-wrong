# C++ candidates

Each pair uses the fix's first parent and the fix itself. The counts come
from running one case at a time with GCC 16.2.1 on Linux.
They count failing inputs before and after the fix. Upstream results apply
only to the named test programs at their respective revisions.

## Independent examples

I ran each example expression as a C++ probe after the case setup on both
pinned revisions. Every affected revision missed the hand calculation in
its case file. Every fixed revision matched it exactly.

| Case | Affected commit | Returned | Fixed commit | Returned | Hand calculation |
|---|---|---:|---|---:|---:|
| `boost-histogram-merge` | `18b544c` | 1.6666666666666667 | `f992013` | 2 | 2 |
| `boost-histogram-circular` | `5f7828d` | 1 | `980e774` | 2 | 2 |
| `boost-histogram-unsigned` | `f9017f9` | 3 | `865fe36` | −1 | −1 |
| `boost-math-binomial` | `e52e4c4` | 0 | `b8c1f01` | 1 | 1 |
| `boost-math-gamma` | `e52e4c4` | 0 | `b8c1f01` | 2 | 2 |
| `boost-math-hypergeometric` | `e52e4c4` | 1 | `b8c1f01` | −2 | −2 |
| `boost-math-inverse-gaussian` | `cd27c0b` | 12 | `faab8e6` | 18 | 18 |
| `boost-math-mad` | `7ce0570` | 2 | `0852c16` | 1 | 1 |

## Boost.Histogram

The two axis cases run the upstream test in replay with Boost 1.92.0 dependencies.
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

## Boost.Math distributions

Three independent errors from [issue 1606](https://github.com/boostorg/math/issues/1606)
share [one fix](https://github.com/boostorg/math/pull/1607). I installed
the pair with `./replay boost-math-binomial` and reused it with
`./replay again boost-math-gamma boost-math-hypergeometric`.

| Case | Issue item | Before | After | First failure |
|---|---|---|---|---|
| `boost-math-binomial` | 21 | 5/18 | 0/18 | One trial with p = 0.75. Only 0.25 of the probability was at or below the median. |
| `boost-math-gamma` | 18 | 4/16 | 0/16 | At zero with shape 1 and scale 0.5, density was 0 instead of 2. |
| `boost-math-hypergeometric` | 19 | 12/12 | 0/12 | One draw with one success in four gave excess kurtosis 7/3 instead of −2/3. |

The binomial rule caps the cumulative probability at half to test just the
lower bound. The other two allow for rounding when equivalent formulas are
evaluated in double precision: 1e-12 for gamma and 1e-9 for the hypergeometric
rule ([why](../../random/RESULT.md#tolerances-that-changed)). The observed errors are at least 0.25
for the densities and 3 to rounding for excess kurtosis.

Another [report](https://github.com/boostorg/math/issues/1707#issuecomment-7626572013) and [pull request](https://github.com/boostorg/math/pull/1710) led to a
[fix](https://github.com/boostorg/math/commit/faab8e6ce7d7fd47e9321fb773cd554db3c4f09f)
for inverse Gaussian kurtosis. `boost-math-inverse-gaussian` failed
12/12 then 0/12. At mean and scale 1, kurtosis was 12 instead of 18.
The inputs are powers of two so the small multiples of their ratios
are exact. The [old test](https://github.com/boostorg/math/blob/cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5/test/test_inverse_gaussian.cpp#L178)
expected 10 − 3 where the corrected test expects 10 + 3.

Replay uses standalone headers. I ran the upstream distribution tests
separately because they link Boost.Test. With each revision checked out,
I used the following command from its root. `$BOOST` points to Boost 1.92.0
headers and `$TEST` names a file from the table. The static library was
also 1.92.0.

    g++ -std=c++17 -O0 -Iinclude -Iinclude_private -Isrc/tr1 -I"$BOOST" test/"$TEST" /usr/lib/libboost_unit_test_framework.a -o check
    ./check --report_level=short

| Test | Assertions passed before | Assertions passed after |
|---|---|---|
| `test_binomial.cpp` | 194390/194390 | 194398/194398 |
| `test_gamma_dist.cpp` | 344/344 | 364/364 |
| `test_hypergeometric_dist.cpp` | 19387/19387 | 19387/19387 |
| `test_inverse_gaussian.cpp` | 429/429 | 429/429 |

The old binomial test did not call `median`. The old hypergeometric test
[expected full kurtosis from the excess accessor](https://github.com/boostorg/math/blob/e52e4c485f32e0845e48c078f0efbfb49d5cee29/test/test_hypergeometric_dist.cpp#L489).
The fix changed which function it checked against that number.

## Boost.Math statistics

[Median absolute deviation](https://github.com/boostorg/math/pull/997),
[fix](https://github.com/boostorg/math/commit/0852c16a2a23f25e284b796a9f69cf98ff86bea9).
`boost-math-mad` failed 72/108 then 0/108. Shifting two zeros by one
changed the deviation from 0 to 1. Small integers and halves are exact.

The upstream test includes calls with center zero, where subtracting
the center makes no difference. Both revisions printed `No errors detected.`
and exited 0. I ran each on one CPU with Boost 1.83.0 supporting headers.
The initial build failed to link until I added oneTBB (2023.2.0).

    g++ -std=c++17 -O0 -Iinclude -I"$BOOST" test/univariate_statistics_test.cpp -ltbb -o check
    taskset -c 0 ./check

### Leads screened without running

- [Parallel correlation 1473](https://github.com/boostorg/math/issues/1473)
  has a [fix](https://github.com/boostorg/math/pull/1474), but the dispatch
  threshold depends on hardware concurrency. A one-core host can take
  the sequential path and miss the bug.
- [Correlation scaling 1475](https://github.com/boostorg/math/issues/1475)
  was closed. I found no merged fix. The
  [source inspected](https://github.com/boostorg/math/blob/0aab705bdca591fd5e6a8fc2e4b2ead4a9a64293/include/boost/math/statistics/bivariate_statistics.hpp)
  still multiplies the variances before taking the square root.
