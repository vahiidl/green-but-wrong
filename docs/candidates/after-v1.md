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
