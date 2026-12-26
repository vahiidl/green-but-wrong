# Inputs in draw order

Use reader B’s first assertion link to pick a single test consistently.
The last two rows are pilots only. Both used version 2 with
`PILOT_FORMAT`. Both answers parsed. We shortened the prose allowance
and asked for a label on the last line before collecting the other answers.

The hash covers the test and the affected callable’s signature and
documentation, before the request. For the ERFA ufunc the signature
is part of its documentation.

| Case and old test | Licence | SHA-256 |
|---|---|---|
| [numpy-repeated-axis](https://github.com/numpy/numpy/blob/e8a6d323eb5de6ca566c0b101af18da703524985/numpy/fft/tests/test_pocketfft.py#L353) | [BSD-3-Clause](https://github.com/numpy/numpy/blob/e8a6d323eb5de6ca566c0b101af18da703524985/LICENSE.txt) | `afd7571ad8a0f7e55f4690530cde5e7c780b182eb8f8623d4394fccb39ed7251` |
| [pandas-rolling-variance](https://github.com/pandas-dev/pandas/blob/446d8098f4f2dab87d043eea993a85cc2b95cd35/pandas/tests/window/test_rolling.py#L1106) | [BSD-3-Clause](https://github.com/pandas-dev/pandas/blob/446d8098f4f2dab87d043eea993a85cc2b95cd35/LICENSE) | `a785c3519ca32575129f4aae8802430bbf819f9455392569534c344d4ac5ed78` |
| [xarray-weighted-mean](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/xarray/tests/test_weighted.py#L197) | [Apache-2.0](https://github.com/pydata/xarray/blob/6a18b1d02329f72a8c923f448860a6e183f35bd3/LICENSE) | `2d4dd501a5c3fd8063e05872349c19acd76c99f007d6f3131d22ffec2082d45b` |
| [astropy-refraction-units](https://github.com/astropy/astropy/blob/93b1abc14bc851b478561c06447ab7c8a36243fb/astropy/units/tests/test_quantity_erfa_ufuncs.py#L517-L522) | [BSD-3-Clause](https://github.com/astropy/astropy/blob/93b1abc14bc851b478561c06447ab7c8a36243fb/LICENSE.rst) | `95e963364d38e5b2d51bca4fc74f5db38014adbb3fb5e7b6c02a32a78e4849da` |
| [pandas-duration-median](https://github.com/pandas-dev/pandas/blob/e9381aedb7ea950b499ca37ef27c3c48fa3fac9d/pandas/tests/groupby/test_reductions.py#L435) | [BSD-3-Clause](https://github.com/pandas-dev/pandas/blob/e9381aedb7ea950b499ca37ef27c3c48fa3fac9d/LICENSE) | `60e7ef3bcf9ea9561ca11252544208b67e197a50e4124af363d21f07695a8bbd` |
| [statsmodels-fdr-order](https://github.com/statsmodels/statsmodels/blob/74bd3d6af477d396c54c82e525837156ca1a7ada/statsmodels/stats/tests/test_multi.py#L327) | [BSD-3-Clause](https://github.com/statsmodels/statsmodels/blob/74bd3d6af477d396c54c82e525837156ca1a7ada/LICENSE.txt) | `b231bb29c08f614a009a16831426e2d05d7326474b1bc3a34cea5b7e62ba3d86` |
| [astropy-linear-clip](https://github.com/astropy/astropy/blob/7eae043fac61d29bda237eb5ea22fc6ee9a037b2/astropy/visualization/tests/test_stretch.py#L65) | [BSD-3-Clause](https://github.com/astropy/astropy/blob/7eae043fac61d29bda237eb5ea22fc6ee9a037b2/LICENSE.rst) | `63c9e79a1d33785545da3aeef9fef19e424c1ace27163fad1b84abc016f129da` |
| [scipy-integer-minimum](https://github.com/scipy/scipy/blob/3bca7ec1dc19a6598af08e259e075da06ce7ab22/scipy/stats/tests/test_stats.py#L180) | [BSD-3-Clause](https://github.com/scipy/scipy/blob/3bca7ec1dc19a6598af08e259e075da06ce7ab22/LICENSE.txt) | `3a44b37acf43ed6f508cd671d54b313193cd5624c29dff214c94f562eac6128e` |
| [dask-cumulative-product](https://github.com/dask/dask/blob/860685b866baf8b09b686036081b99cbe6662394/dask/array/tests/test_reductions.py#L648) | [BSD-3-Clause](https://github.com/dask/dask/blob/860685b866baf8b09b686036081b99cbe6662394/LICENSE.txt) | `ed8db9dede85ebcbf4655f0c6acd3dc3a04d13da9ea5f76bcb117932c7ff6b95` |
| [numpy-zero-weight](https://github.com/numpy/numpy/blob/83c34d57e26e25f8ec69995bc2228f07ff21efab/numpy/lib/tests/test_function_base.py#L3963) | [BSD-3-Clause](https://github.com/numpy/numpy/blob/83c34d57e26e25f8ec69995bc2228f07ff21efab/LICENSE.txt) | `a48c5403e332094df3e84524832efe3b7c5b0ab8523164f2891675db422b1d14` |
| [astropy-masked-limit](https://github.com/astropy/astropy/blob/f9dfa62676b28a427aa84438ee604a140cc9cda2/astropy/visualization/tests/test_interval.py#L55) | [BSD-3-Clause](https://github.com/astropy/astropy/blob/f9dfa62676b28a427aa84438ee604a140cc9cda2/LICENSE.rst) | `f71747e8fc22c49bfb63cd39413572eef0c8786efbeb5d7ad1ce2d3c4df9b0ef` |
| [statsmodels-equivalence](https://github.com/statsmodels/statsmodels/blob/25473b2c6cd1b88c74c2459aac9d4b337d32b453/statsmodels/stats/tests/test_proportion.py#L843) | [BSD-3-Clause](https://github.com/statsmodels/statsmodels/blob/25473b2c6cd1b88c74c2459aac9d4b337d32b453/LICENSE.txt) | `624f4e1ef952ad722efc7bbd993533e404b4612c5f732fbd1c905f5b8d5ef970` |
| [scipy-yule-weights](https://github.com/scipy/scipy/blob/8dea1e20fc1ab941ae94e7566fc64ab4465c2bf5/scipy/spatial/tests/test_distance.py#L2142) | [BSD-3-Clause](https://github.com/scipy/scipy/blob/8dea1e20fc1ab941ae94e7566fc64ab4465c2bf5/LICENSE.txt) | `34ff5559418b0d16c5ec51df608a72543297ae87e5957a8ce368fd960f7b20b6` |
| [astropy-polar-angle](https://github.com/astropy/astropy/blob/841824ce8f0f83ab24cb6cd801dc2689e65ae06d/astropy/coordinates/tests/test_representation.py#L1434) | [BSD-3-Clause](https://github.com/astropy/astropy/blob/841824ce8f0f83ab24cb6cd801dc2689e65ae06d/LICENSE.rst) | `97c06c79f844e51376e2952bc8a7deb82406ffe0f9900f55db141b43380ce691` |

## Check the counts

Run `python3 counts.py` here. For each model and request it prints the
number of cases, hits among three, and first hits. It repeats these three
columns after dropping recognised cases. We counted a specific claim or
recollection in the final answer about known errors, including tentative
recall. A guess alone did not count. For example, Opus recalled how Dask
passed the dtype but only guessed which p-value statsmodels selected.

## Check the evidence

We used Claude Code 2.1.358 and Codex CLI 0.180.0. [Collection](collect.py)
ran from scratch with a fresh empty directory per request. The [model
calls](models.py) returned only the answer text. The [prompt builder](inputs.py)
reads the affected environment's documentation and fetches the linked
test. The pilots and trial used the same two models.

Read the pieces before running them. Check the reviewed files with
`sha256sum -c reviewed.sha256`. Set `ENVS` to the directory containing the
replay environments installed by `./replay CASE`. We checked the installed
pins against [envs](../../envs/). Run `python3 score.py` on Linux with
bubblewrap. Each piece runs separately on each pin. This uses replay's
offline sandbox with the project mount omitted. Only the selected
environment, interpreter installation and system tools are mounted.

[Scores](scores.csv) give the first differing pair and its zero-based
flat index. Structured arrays use field order. Unset fields can change
on each run. [Differences](differences.csv) records the review of each
flag. We counted the recorded error even when the input differed from
the worked example, such as a float accumulator instead of an integer
one in Dask. In xarray we counted overflow in the sum of weights.
Changes to the weighted numerator alone are separate.
