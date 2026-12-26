# Could this test pass with the wrong number?

Take one function and its tests, and answer each question for them. The answers
below come from real cases. **This checklist is not shown to help.**

In pandas, what is the standard error of the mean for a rolling window of 0 and 1?
Use the sample standard deviation, which divides by n − 1.

**Your answer** __________

<details>
<summary>Show why 0.7071 is the wrong target</summary>

The [old test](reasons/trials/a-pandas-rolling-sem.patch) expected about **0.7071** for both pairs in `[0, 1, 2]`.
It passed. The sample standard deviation is √0.5. Divide by √2 to get **0.5**.
The [standalone test](cases/pandas-rolling-sem.py) shows it on both versions.

</details>

Each link opens a small test. Copy it to an empty folder and run the two commands at its top:
the first shows the wrong number, the second passes. Its inputs can differ from those of the old test.

The four groups say [what happened to the wrong number](reasons/RESULT.md), with the number of cases.

## The test never tried an input that goes wrong (26 of 39, then 3 of 8)

**Which input would make this go wrong, and does any test use it?**
The old [NumPy](cases/numpy-zero-weight.py) test for weighted quantiles never gave the smallest value a weight of zero.
For the values 0, 1 and 2 with weights 0, 0 and 1 the smallest is 2. NumPy gave **0**.
Decide also what should happen for bad input, such as an empty list or a missing value. An error can be the right answer.

**Could this input hide a mistake?**
The old [mlpack](cases/mlpack-batch-norm.cpp) test saved settings and loaded them again. Loading put every setting back to its default.
The test had only used the defaults, so all 2,008 comparisons passed. A saved value of **3** came back as **0**.
The old [Astropy](cases/astropy-linear-clip.py) test used pixels that stayed in range.
Doubling 0.75 gave **1.5** instead of stopping at **1**.

## The test accepted the wrong number (6 of 39, then 5 of 8)

**Can you get the expected number by hand?**
There are 4 × 3 × 2 = 24 ways to pick three of four items in order.
[Stan](cases/stan-log-falling-factorial.cpp) and its test used **ln(4)** instead of **ln(24)**.

**Where did the expected value come from?**
The old [pvlib](cases/pvlib-sunrise.py) test compared two calls to the same sunrise function.
For 19:00 US Eastern on 1 January 2019, both microsecond and nanosecond inputs gave **2 January**
instead of **1 January**. The [comparison](docs/candidates/new-cases.md#pvlib-sunrise) passed.

**How far off could the answer be and still pass?**
At 67.55 °F, [GeoCAT](cases/geocat-vapor-slope.py) gave a vapour pressure slope of
**0.142723** against the [old reference](docs/candidates/new-cases.md#single-value) of
**0.142793** kPa/°C. The error was about 0.00007 kPa/°C. The test allowed 0.005, seventy times as much.
Allow what rounding needs, not what makes the test pass.

**Is converting there and back your only check?** 1 Å/fs is **1000** Å/ps.
The [MDAnalysis](cases/mdanalysis-speed.py) conversion gave **0.001** Å/ps.
The old test expected the wrong speed. [Converting back](docs/candidates/new-cases.md#mdanalysis-speed)
gave 1 Å/fs because the errors cancelled.

## The test never looked at the number (4 of 39, then 0 of 8)

**Does it compare the number you use?**
The old [pandas](cases/pandas-quantile-bins.py) test checked labels.
The first bin included 1 on its label. The code put 1 in the [second bin](reasons/trials/python.txt#L79-L83).

## Failure was expected or the check was switched off (3 of 39, then 0 of 8)

**Did the comparison run, and would a failure count?**
In the old [matrixStats](cases/r-frequency-variance.R) test the weighted calculation gave **10.43398**.
Repeating the observations gave **9.91228**. The [script](reasons/trials/native.txt#L7-L11)
finished because the equality check was commented out.

In [scikit-learn](cases/3-sklearn-bayesian-ridge.py) the old [prediction check](reasons/trials/python.txt#L13-L17) ran and failed.
Its authors had told pytest to expect that, so the run still counted as a success (`XFAIL`).
Add `-ra` to your own pytest command to see such tests and skipped ones.
Pytest runs only files named `test_*.py` or `*_test.py`, unless you name the file. It does not mention the others.

## What to do next

Work out one [answer by hand](cases/pandas-rolling-sem.py). State when the rule holds and try a [boundary value](cases/scipy-integer-minimum.py).
[Hypothesis](https://hypothesis.readthedocs.io/) can try many inputs for you. Give it a wide range: between −10 and 10
it never found an [error in a rolling variance](bench/RESULT.md) in 20 runs, and up to 10^150 it did in 19 of 20.

## What this is based on

Two AI agents read selected checks. We counted 39 cases and 8 later ones separately. We did not review whole suites.
[Two AI models](judging/first-line/README.md) tried a similar missing-input question. Neither found more cases than when asked for extra inputs alone.
When two AI models [judged 24 real warnings](judging/RESULT.md), our rule and worked answer did not improve their answers.
We have not tried this checklist with people.
