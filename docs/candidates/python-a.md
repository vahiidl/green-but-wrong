# Numerical cases from Python wheels

I used the nearest releases on either side of each fix with CPython 3.12 on Linux x86-64. The tables count inputs that broke the rule and upstream tests that passed on each release. Skips are separate. Run each case separately with `./replay NAME` to keep its test output. Copy the summary and test logs before running the next case because replay reuses test log names for shared environments.

## NumPy

The [2.1.2](https://github.com/numpy/numpy/blob/v2.1.2/doc/changelog/2.1.2-changelog.rst) and [2.1.3](https://github.com/numpy/numpy/blob/v2.1.3/doc/changelog/2.1.3-changelog.rst) changelogs list the backports.

| Case | Releases | Broken before → after | Tests passed | Skipped |
|---|---|---|---|---|
| [numpy-repeated-axis](https://github.com/numpy/numpy/issues/27159) | 2.1.1 → 2.1.2 | 4/9 → 0/9 | 148 → 148 | 0 → 0 |
| [numpy-zero-weight](https://github.com/numpy/numpy/pull/27549) | 2.1.2 → 2.1.3 | 13/39 → 0/39 | 156 → 157 | 72 → 72 |

- The FFT report concerns shape. The zero-frequency coefficient also changes. For lengths (2, 3, 2) along axes (0, 0, 1), the real transform gave 4 and the complex transform gave 5. The full pocketfft module passed.
- With values [0, 1] and weights [0, 1], the zeroth quantile was 0 instead of 1. TestQuantile skipped methods that do not support weights. Neither suite had failures.
