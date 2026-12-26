# Could this test pass with the wrong number?

This checklist describes what we saw in the cases. **Not shown to help.**

In pandas, what is the standard error of the mean for a rolling window of 0 and 1 (`ddof=1`)?

**Your answer** __________

<details>
<summary>Show why 0.7071 is the wrong target</summary>

The [old test](reasons/trials/a-pandas-rolling-sem.patch) expected about **0.7071** for both pairs in `[0, 1, 2]`.
It passed. The sample standard deviation is √0.5. Divide by √2 to get **0.5**.
The [standalone test](cases/pandas-rolling-sem.py) shows it on both versions.

</details>

Each linked test runs in a folder of its own with the two commands at its top, one per version.
Its inputs can differ from those of the old test.

We group cases by [what happened to the wrong number](reasons/RESULT.md), most frequent first in the original 39.

## The test never tried an input that goes wrong (26 of 39, then 3 of 8)

**Which input would make this go wrong, and does any test use it?** [missing coverage]
The old [SciPy](cases/scipy-yule-weights.py) test called `cdist` for Yule distance without weights.
Four half weights gave **0** instead of **1**.

**Could this input hide a mistake?** [coincidental correctness]
The old [mlpack](cases/mlpack-batch-norm.cpp) test saved and loaded a layer whose scales were 1 and shifts 0.
Loading reset them to 1 and 0, so all 2,008 assertions passed. A saved shift of **3** came back as **0**.
The old [Astropy](cases/astropy-linear-clip.py) test used pixels that stayed in range.
Doubling 0.75 gave **1.5** instead of stopping at **1**.

## The test accepted the wrong number (6 of 39, then 5 of 8)

**Can you get the expected number by hand?** [incorrect oracle]
There are 4 × 3 × 2 = 24 ways to pick three of four items in order.
[Stan](cases/stan-log-falling-factorial.cpp) and its test used **ln(4)** instead of **ln(24)**.

**Where did the expected value come from?**
The old [pvlib](cases/pvlib-sunrise.py) test compared two calls to the same sunrise function.
For 19:00 US Eastern on 1 January 2019, both microsecond and nanosecond inputs gave **2 January**
instead of **1 January**. The [comparison](docs/candidates/new-cases.md#pvlib-sunrise) passed.

**How far off could the answer be and still pass?** [tolerance masking]
At 67.55 °F, [GeoCAT](cases/geocat-vapor-slope.py) gave a vapour pressure slope of
**0.142723** against the [old reference](docs/candidates/new-cases.md#single-value) of
**0.142793** kPa/°C. The error was about 0.000070 kPa/°C. The absolute allowance was 0.005 kPa/°C.

**Separate check, outside the count.** 1 Å/fs is **1000** Å/ps.
The [MDAnalysis](cases/mdanalysis-speed.py) conversion gave **0.001** Å/ps.
The old test expected the wrong speed. [Converting back](docs/candidates/new-cases.md#mdanalysis-speed)
gave 1 Å/fs because the errors cancelled.

## The test never looked at the number (4 of 39, then 0 of 8)

**Does it compare the number you use?** [weak oracle]
The old [pandas](cases/pandas-quantile-bins.py) test checked labels.
The first bin included 1 on its label. The code put 1 in the [second bin](reasons/trials/python.txt#L79-L83).

## Failure was expected or the check was switched off (3 of 39, then 0 of 8)

**Did the comparison run, and would a failure count?**
In the old [matrixStats](cases/r-frequency-variance.R) test the weighted calculation gave **10.43398**.
Repeating the observations gave **9.91228**. The [script](reasons/trials/native.txt#L7-L11)
finished because the equality check was commented out.

In [scikit-learn](cases/3-sklearn-bayesian-ridge.py) the old [prediction check](reasons/trials/python.txt#L13-L17) ran and failed.
Pytest reported XFAIL because the failure was expected. Add `-ra` to your own pytest command to see skips and expected failures.

## What to do next

Work out one [answer by hand](cases/pandas-rolling-sem.py). State when the rule holds and try a [boundary value](cases/scipy-integer-minimum.py).
In our [Hypothesis trial](bench/RESULT.md), widening the input range exposed the rolling variance error more often.

## What this is based on

Two AI agents read selected checks. We counted 39 cases and 8 later ones separately. We did not review whole suites.
[Two AI models](judging/first-line/README.md) tried a similar missing-input question. Neither found more cases than when asked for extra inputs alone.
When two AI models [judged 24 real warnings](judging/RESULT.md), our rule and worked answer did not improve their answers.
We have not tried this checklist with people.
