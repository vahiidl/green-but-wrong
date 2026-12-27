# Cases added since v1.0

These additions are outside the [two readers' counts](../../reasons/RESULT.md).
Each entry names the old check we ran and how we tested the rule.

## RDKit · information in a carbon chain

[Report and repair](https://github.com/rdkit/rdkit/pull/9657) ·
[test](../../cases/rdkit-chain.py) · [rule](../../cases/rdkit-chain.case)

**Never tried it.** The ten molecules in
[`testIpc`](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/UnitTestGraphDescriptors_2.py#L108-L137)
have at most seven heavy atoms. The test also compares two ways of calling
[the same calculation](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/GraphDescriptors.py#L127-L145).
It passed on 2026.9.1 and 2026.9.2. We ran `python -m pytest -q
UnitTestGraphDescriptors_2.py -k testIpc` on the file from each release
with its matching wheel. The wheels omit this file, so replay runs our rule only.

With 120 carbon atoms, 2026.9.1 gave **1.40068 bits**. The old calculation
lost precision when subtracting large terms. The repair builds the polynomial
from its roots. We checked the answer by counting ways to pair neighbours
instead. The [path formula](https://github.com/rdkit/rdkit/blob/Release_2026_09_2/rdkit/Chem/UnitTestGraphDescriptors_2.py#L547-L556)
gives **3.75927 bits**, as did 2026.9.2. We kept the old test's absolute
allowance of 0.001 bits.

After `./replay rdkit-chain`, run
`.replay/envs/rdkit-after/bin/python random/rdkit-chain.py 20261226 written`.
All 119 lengths from 2 through 120 passed, as did 10,000 draws from that
same range. With `rdkit-before`, 29 of the 119 lengths failed. This checks
only unbranched chains of carbon atoms with single bonds.

## MDAnalysis · one row per frame

[Report](https://github.com/MDAnalysis/mdanalysis/issues/5494) ·
[repair](https://github.com/MDAnalysis/mdanalysis/pull/5495) ·
[test](../../cases/mdanalysis-frames.py) · [rule](../../cases/mdanalysis-frames.case)

**Never looked.** The [old test](https://github.com/MDAnalysis/mdanalysis/blob/release-2.10.0/testsuite/MDAnalysisTests/analysis/test_gnm.py#L32-L65)
checked times and eigenvalues, but skipped the eigenvector array.
We ran `python -m pytest -q --pyargs MDAnalysisTests.analysis.test_gnm::test_gnm`
with matching MDAnalysis and MDAnalysisTests releases. Both the serial and
[two-worker runs](https://github.com/MDAnalysis/mdanalysis/blob/release-2.10.0/testsuite/MDAnalysisTests/analysis/conftest.py#L48-L63)
passed on 2.10.0 and 2.11.0. On the test's GRO/XTC input, both parallel
runs gave 10 times and 10 eigenvalues. The array for 214 selected atoms
had shape **5 × 428** before the fix and **10 × 214** after it.

Our test and replay need no trajectory files. Four frames of three
points give two workers two rows each. Joining the blocks side by side
gives **2 × 6**. Stacking the rows gives **4 × 3**. Both contain 12 numbers.
We check dimensions only, without comparing the signs of eigenvectors.

After `./replay mdanalysis-frames`, run
`.replay/envs/mdanalysis-2.11.0/bin/python random/mdanalysis-frames.py 20261226 written`.
All nine combinations of frame and atom counts passed, as did 1,000
seeded draws from those combinations. On 2.10.0 all nine failed.
The scope uses even splits. An uneven split could raise an exception.
