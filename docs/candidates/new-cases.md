# Replayed candidates

## MDAnalysis speed

[Report](https://github.com/MDAnalysis/mdanalysis/issues/5051) · [Fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [LGPL 2.1 or later](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/package/MDAnalysis/units.py#L8)

[One change](https://github.com/MDAnalysis/mdanalysis/commit/1f082ec7641172bf40ff160e32e449aef7adb2ab)
introduced both the inverted factor and the test for it. Neither appears in
2.0.0. Both appear in 2.1.0, the first release containing that commit.
This is a source history check. The runs use 2.9.0 and 2.10.0, the adjacent
releases around the fix. The study suggested building the repaired revision.

At 1 Å/fs a particle travels 1000 Å in a picosecond. Version 2.9.0 gave
0.001 Å/ps. Version 2.10.0 gave 1000 Å/ps. Converting each result back
gave 1 Å/fs. The round trip hides the error because the reverse conversion
uses the reciprocal of the same factor.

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
