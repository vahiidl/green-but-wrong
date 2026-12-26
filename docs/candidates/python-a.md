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

## Astropy

The [7.0.1 and 7.0.2 changelog](https://github.com/astropy/astropy/blob/v7.0.2/CHANGES.rst) describes these fixes. The linked pull requests include the reports. All selected tests passed with no skips.

| Case | Releases | Broken before → after | Tests passed |
|---|---|---|---|
| [astropy-polar-angle](https://github.com/astropy/astropy/pull/17693) | 7.0.0 → 7.0.1 | 5/8 → 0/8 | 14 → 15 |
| [astropy-refraction-units](https://github.com/astropy/astropy/pull/17742) | 7.0.1 → 7.0.2 | 4/9 → 0/9 | 41 → 41 |
| [astropy-masked-limit](https://github.com/astropy/astropy/pull/17927) | 7.0.1 → 7.0.2 | 17/42 → 0/42 | 28 → 44 |
| [astropy-linear-clip](https://github.com/astropy/astropy/pull/17943) | 7.0.1 → 7.0.2 | 8/27 → 0/27 | 118 → 120 |

- At height 10,000 m, a 1 m radius became 1.0000000118134948 m after conversion to spherical coordinates and back. The tests cover the cylindrical representation class.
- Expressing one arcsecond of polar motion in degrees changed the returned refraction coefficient from 0.0001 to 0.0000017453292519943296 radians. The tests cover ERFA functions with quantities. In 7.0.1, `test_apio` supplied both polar motion and refraction in radians.
- Adding a masked 2 to a single pixel of 1 raised the upper display limit to 2. The tests cover the interval module.
- A zero intensity with slope 0.5 and intercept −0.25 gave −0.25 with clipping enabled. The tests cover the stretch module.
