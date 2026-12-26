# Replayed candidates

## MDAnalysis speed

[Report](https://github.com/MDAnalysis/mdanalysis/issues/5051) · [Fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [LGPL 2.1 or later](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/package/MDAnalysis/units.py#L8)

The factor was already inverted in 0.16.0 (10 April 2017), under the name
`Angstrom/fs`. That is the first published release found with it. 0.15.0 did
not know the unit. [One change](https://github.com/MDAnalysis/mdanalysis/commit/1f082ec7641172bf40ff160e32e449aef7adb2ab),
first released in 2.1.0 (8 March 2022), added the short name `A/fs` and the
speed test that expects 0.001. It did not introduce the factor. 2.10.0
(17 October 2025) repaired it. The unit module of 0.15.0 and 0.16.0 was run
alone, and 2.0.0, 2.1.0, 2.9.0 and 2.10.0 were installed and run. The study
suggested building the repaired revision. The replay uses 2.9.0 and 2.10.0,
the releases next to the fix.

At 1 Å/fs a particle travels 1000 Å in a picosecond. Version 2.9.0 gave
0.001 Å/ps. Version 2.10.0 gave 1000 Å/ps. Converting each result back
gave 1 Å/fs. The round trip hides the error because the reverse conversion
uses the reciprocal of the same factor. The speeds per millisecond and per
microsecond were inverted too and also came back, the first to within one
floating-point step.

**Accepted.** The [old input and expected value](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/testsuite/MDAnalysisTests/utils/test_units.py#L139-L144)
go to an [approximate equality check](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/testsuite/MDAnalysisTests/utils/test_units.py#L77-L81).
All seven speed cases passed on 2.9.0. The old femtosecond row alone passed
on 2.9.0 and failed on 2.10.0. Changing just its expected value from 1e-3 to
1e3 reversed those verdicts. Selecting that row isolates it from the old
millisecond and microsecond expectations, which also changed in the fix.

Run the standalone commands in the test header with only that file present.
They failed before and passed after. The random run had 0 failures in
10,000 pairs on 2.10.0, with exact equality. All numerical claims reproduced.

```sh
./replay mdanalysis-speed
old=.replay/envs/mdanalysis-buggy
cp "$old"/lib/python*/site-packages/MDAnalysisTests/utils/test_units.py test_units.py
sed '139s/1e-3/1e3/' test_units.py > test_changed.py
for e in buggy fixed; do
    p=.replay/envs/mdanalysis-$e/bin/python
    "$p" -c 'from MDAnalysis import units; x=units.convert(1,"A/fs","A/ps"); print(x,units.convert(x,"A/ps","A/fs"))'
    "$p" -m pytest -q test_units.py::TestConversion::test_speed -k fs
    "$p" -m pytest -q test_changed.py::TestConversion::test_speed -k fs
done
.replay/envs/mdanalysis-fixed/bin/python random/mdanalysis-speed.py 20261226 written
```

## pvlib sunrise

[Report](https://github.com/pvlib/pvlib-python/issues/2238) · [Fix](https://github.com/pvlib/pvlib-python/pull/2820) · [BSD 3-Clause](https://github.com/pvlib/pvlib-python/blob/8cc4e838298734b46067e40f00bc24ddb653e5ec/LICENSE)

The study cited 0.11.1. The adjacent stable releases around the fix are
0.15.2 and 0.16.0. The rule checks only the local day. At 40° N, 80° W
there is a sunrise every day. At 19:00 UTC−05, adding five hours advances
the UTC date. It cannot change which local sunrise was requested.
The [fix](https://github.com/pvlib/pvlib-python/blob/cba326c859b1448731d520da999123769fc5ed78/pvlib/solarposition.py#L451-L464)
takes the local date first.

For 1 January 2000, 18:00 and 19:00 local, the study's rounded readings
reproduced. Version 0.15.2 gave 1 January 07:41:51 and 2 January 07:41:58.
Version 0.16.0 gave 1 January 07:41:51 twice. These are observations.
Only the date is an independent answer.

**Accepted.** The [old assertion](https://github.com/pvlib/pvlib-python/blob/8cc4e838298734b46067e40f00bc24ddb653e5ec/tests/test_solarposition.py#L895-L908)
compared results for microsecond and nanosecond inputs. Both test zones
passed on both releases. On 1 January 2019 in US/Eastern, both formats
gave the next day's sunrise for the last five hours on 0.15.2. One extra
assertion comparing sunrise dates with input dates failed for US/Eastern
only on 0.15.2. Both zones passed on 0.16.0.

Run the standalone commands in the header with just the test file present.
They failed before and passed after. The grid broke for 12 of 24 inputs
before and none after. The repaired random run had 0 failures for each
of 5,000 microsecond and 5,000 nanosecond inputs.

```sh
./replay pvlib-sunrise
git clone --branch v0.15.2 --depth 1 https://github.com/pvlib/pvlib-python.git pv-src
mkdir tests
cp pv-src/tests/{__init__,conftest,test_solarposition}.py tests/
sed '908a\    assert (rst_ns.sunrise.dt.date == index_ns.date).all()' tests/test_solarposition.py > tests/test_changed.py
for e in buggy fixed; do
    for t in solarposition changed; do
        .replay/envs/pvlib-$e/bin/python -m pytest -q tests/test_$t.py::test_rise_set_transit_spa_microsecond_index
    done
done
.replay/envs/pvlib-fixed/bin/python random/pvlib-sunrise.py 20261226 written
```

## GeoCAT-comp vapour pressure slope

[Report](https://github.com/NCAR/geocat-comp/issues/879) · [Fix](https://github.com/NCAR/geocat-comp/pull/880) · [Apache 2.0](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/LICENSE)

Use the parent 59122e9 and fix f862408. The repaired release was missing
from PyPI when checked. Both commands in the standalone file pin full commits.

[FAO 56 equation 11](https://www.fao.org/4/x0490e/x0490e0g.gif) gives
pressure as a function of temperature in °C. Differentiating its exponent
gives 17.27 × 237.3 / (T + 237.3)². This checks the slope without taking
the disputed coefficient from either implementation.
[Equation 13](https://www.fao.org/4/x0490e/x0490e0i.gif) rounds the product
4098.171 to 4098. The relative difference is 0.00417%. Allow 0.005%.
The old 4096 misses by 0.053%. At 68 °F the derivative is 0.144746228
kPa/°C. Equation 13 gives 0.144740188 and the old formula gives 0.144669549.

### Stored array

The [old fixture](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L606-L618)
documents output from an [NCL script](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/ncl_tests/test_satvpr_slope_fao56.ncl).
[NCL source](https://github.com/NCAR/ncl/blob/06f54867f64067d5e0815feb5aa747b3ffee4422/ni/src/examples/gsun/crop.ncl#L455-L463)
uses 4096. The [release note](https://github.com/NCAR/geocat-comp/blob/f86240808af0210273358f1aca0b0ff4f7091fd7/docs/release-notes.rst#L34-L36)
says “inherited from NCL”. The version used to generate the file is unknown.

**Accepted.** The [old NumPy assertion](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L620-L623)
compares 1 through 100 °F with the stored file. The first 32 entries are
missing. At 68 °F the file gives 0.144669592. Multiplying the stored
expectation by 4098/4096 changes only the coefficient and preserves the
missing entries. This edit tests the fixture separately from the derivative rule.

On the parent all 68 finite results matched the file. The largest absolute
gap was 1.14e-7. On the fix none matched. The smallest gap was 2.25e-5.
The unmodified array test passed before and failed after. Scaling the
expectation as above reversed both verdicts.

### Single value

The [old scalar assertion](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L625-L628)
expects 0.142793 at 67.55 °F (19.75 °C). Equation 13 gives 0.142792678,
which rounds to that value. A tolerance of 0.000001 kPa/°C allows one unit
in the last decimal place, with zero relative allowance.

**Accepted.** At the old absolute allowance of 0.005 both 0.142722989
before and 0.142792678 after passed. Tightening only the tolerance as
above gave a failure before and a pass after.

### Commands

Both old tests come from the parent. Run the standalone header commands
with only the standalone file present. They failed before and passed after.
The audited array and scalar values reproduced. The random run had 0
failures in 10,000 pairs on the fix.

```sh
./replay geocat-vapor-slope
git clone --no-checkout https://github.com/NCAR/geocat-comp.git geo-src
git -C geo-src archive 59122e919e1f02db0ee7be24e06f3e506cfe8624 test/test_meteorology.py test/data/satvpr_slope_fao56_output.nc | tar -x
sed -e '622s|, ncl_gt,|, ncl_gt * (4098 / 4096),|' -e '628s/atol=0.005/atol=1e-6, rtol=0/' test/test_meteorology.py > test/test_adjusted.py
for e in buggy fixed; do
    for t in meteorology adjusted; do
        .replay/envs/geocat-$e/bin/python -m pytest -q test/test_$t.py::Test_saturation_vapor_pressure_slope -k 'numpy_input or float_input'
    done
done
.replay/envs/geocat-fixed/bin/python random/geocat-vapor-slope.py 20261226 written
```
