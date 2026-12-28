# Changes since v1.0

## RidgeCV correction

We wrongly called −0.583333 a bad prediction in v1.0.
[scikit-learn 1.5.2](https://github.com/scikit-learn/scikit-learn/blob/1.5.2/sklearn/linear_model/_ridge.py#L2577-L2583)
specified standardized stored predictions. We expected 14/3 in target
units, but 14/3 − 5.25 gives the stored value. We removed that case.

The [repair](https://github.com/scikit-learn/scikit-learn/pull/29842)
also corrected a real scoring error. The [score](https://github.com/scikit-learn/scikit-learn/blob/1.5.2/sklearn/linear_model/_ridge.py#L2599-L2601)
uses the chosen metric. For [percentage error](https://github.com/scikit-learn/scikit-learn/blob/1.5.2/doc/modules/model_evaluation.rst#L2454-L2470)
the denominator is the original target. On targets 5, 5, 5, 6 the negative
mean absolute percentage error was **−1.372549** in 1.5.2 and **−0.093627**
in 1.6.0. [Four refits and the hand calculation](ridge-score.py)
give **−0.093627** on both.

The [old shape check](https://github.com/scikit-learn/scikit-learn/blob/25bc29ab9703e1c7dba2af29943c9cf616124290/sklearn/linear_model/tests/test_ridge.py#L1444-L1468)
never inspected stored values. The [score check](https://github.com/scikit-learn/scikit-learn/blob/25bc29ab9703e1c7dba2af29943c9cf616124290/sklearn/linear_model/tests/test_ridge.py#L2255-L2278)
used squared error. Subtracting the same mean from both sides leaves
that error unchanged. Neither tried percentage error, so our original
“never looked” classification cannot carry over. We keep the score test
here for verification, outside the counts.

## Additions

These additions are outside the [two readers' counts](../../reasons/RESULT.md).
Each entry names the old check we ran and how we tested the rule.

## RDKit · information in a carbon chain

[Report and repair](https://github.com/rdkit/rdkit/pull/9657) ·
[test](../../cases/rdkit-chain.py) · [rule](../../cases/rdkit-chain.case)

**Never tried it.** The ten fixed examples in
[`testIpc`](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/UnitTestGraphDescriptors_2.py#L108-L137)
have at most seven heavy atoms. The optional file checks cover total `Ipc` only.
The test also compares two ways of calling
[the same calculation](https://github.com/rdkit/rdkit/blob/Release_2026_09_1/rdkit/Chem/GraphDescriptors.py#L127-L145).
It passed on 2026.9.1 and 2026.9.2. We ran `python -m pytest -q
UnitTestGraphDescriptors_2.py -k testIpc` on the file from each release
with its matching wheel. The wheels omit this file, so replay runs our rule only.

With 120 carbon atoms, 2026.9.1 gave **1.40068 bits**. The old calculation
lost precision when subtracting large terms. The repair builds the polynomial
from its roots. We checked the answer by counting ways to pair neighbours
instead. The number of ways to select k disjoint pairs is the number of
matchings of size k. The [same formula in the new test](https://github.com/rdkit/rdkit/blob/Release_2026_09_2/rdkit/Chem/UnitTestGraphDescriptors_2.py#L547-L556)
gives **3.75927 bits**, as did 2026.9.2.

The old test's 0.001 bits caught 29 of 119 lengths on 2026.9.1. It missed a
gap of 0.00000207 bits at 80 atoms. On 28 December 2026 we checked every
length from 2 through 120 again. The largest gap on 2026.9.2 was below
3e-13 bits. Allowing 1e-8 bits for rounding caught **47 of 119** on 2026.9.1.
All lengths and 10,000 draws passed on 2026.9.2. This covers only unbranched
chains of carbon atoms with single bonds.

After `./replay rdkit-chain`, run
`.replay/envs/rdkit-after/bin/python random/rdkit-chain.py 20261226 corrected`.
Use `rdkit-before` for the affected version (it stops after the exhaustive
check). Use `written` for the old allowance.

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

## Fortran stdlib · the middle of a logarithmic grid

[Report](https://github.com/fortran-lang/stdlib/issues/1055) ·
[repair](https://github.com/fortran-lang/stdlib/pull/1129) ·
[test](../../cases/fortran-logspace.f90) · [rule](../../cases/fortran-logspace.case)

**Never tried it.** Of the [six old checks](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/test/math/test_logspace.f90#L23-L37),
only [one](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/test/math/test_logspace.f90#L211-L226)
used integer endpoints, with a complex base rather than the real base here.
It took five points from exponent 1 to 5.
Every exponent was a whole number. All six checks passed on both the
repair commit and its parent. Replay runs the old file on both.

The report used `logspace(10, 23, 3)`. We reproduced its first value,
1,410,065,408 instead of 10,000,000,000, with gfortran 16.2.1.
Our smaller example avoids integer overflow. With [a real base of 4 and
integer endpoints](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/doc/specs/stdlib_math.md?plain=1#L186-L237),
`logspace(0, 1, 3, 4.0d0)` should give 1, 2, 4. The
[integer array](https://github.com/fortran-lang/stdlib/blob/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041/src/math/stdlib_math_logspace.fypp#L69-L75)
lost the half in the middle exponent. That gave 4⁰ = **1** instead
of √4 = **2**. The repair keeps the fraction.

For exponents a and b the midpoint is √(4ᵃ × 4ᵇ) = 2ᵃ⁺ᵇ.
Of the 289 ordered pairs from −8 through 8, the old version failed on
the 144 with an odd sum. The repair passed every pair and 10,000 seeded
draws from the same range. After `./replay fortran-logspace`, run

```bash
m=.replay/envs/stdlib-after/build/src/math
gfortran -I"$m/mod_files/fortran_stdlib_math" random/fortran-logspace.f90 "$m/libfortran_stdlib_math.a" -o .replay/sample
.replay/sample 20261226 written
```
