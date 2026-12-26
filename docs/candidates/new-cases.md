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
