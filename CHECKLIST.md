# Could this test pass with the wrong number?

Take one function and its tests. Skip what does not fit. This checklist is
[not shown to help](README.md#does-advice-help-to-find-such-errors).
AI agents read the selected checks. The groups follow
[how often each kind of miss occurred](README.md#why-did-the-old-tests-let-it-through).

1. State what must be true of the result and for which inputs.

## The test never tried an input that goes wrong

2. Which input could make the function go wrong? Check what the tests already cover.
   Try a different kind of input. Choose values that expose a mistake, such as a
   setting different from the default. Try zero and values just below, on and
   just above a boundary. Decide what should happen for empty or missing data.
   If an error is right, check that the call raises that error.

## The test accepted the wrong number

3. Work out the expected number by hand. Try expressing the same input another way.
   If two programs or versions agree, ask what they share. Check at least one
   part of the result independently.

4. **[How far off could the answer be and still pass?](docs/tolerance.md)** Start with noise-free data
   where you know the exact answer. Allow for rounding in the calculation and
   reference. For an expected zero, set the largest absolute error you would
   ignore in your unit.

5. Check the result in one direction. A round trip can hide two errors that cancel.

## The test never looked at the number

6. Compare the number you use, even if the labels look right.

## Failure was expected or the check was switched off

7. Run the test and look at the number. Did the comparison run? Would a failure
   count? Check for skipped tests and expected failures.

## What to do next

8. Draw inputs from the full range the function should accept. A run can miss
   the error. Keep a failing input as a fixed example alongside the random draws.

<details>
<summary>Examples from real tests and pytest commands</summary>

The old [NumPy](cases/numpy-zero-weight.py) test for weighted quantiles never gave the smallest value a weight of zero.
Read weights as counts. With values 0, 1, 2 and counts 0, 0, 1, only 2 remains. NumPy gave **0**. The [old coverage rule](docs/contracts.md) alone allows more than one answer at probability zero.
Decide also what should happen for bad input, such as an empty list or a missing value. An error can be the right answer.
In pytest, `with pytest.raises(ValueError):` above the call passes only if that error comes.

**Could this input hide a mistake?**
The old [mlpack](cases/mlpack-batch-norm.cpp) test saved a trained layer and loaded it again. Loading put its shift back to 0 and its scale to 1.
In the test they still had those values, so all 2,008 comparisons passed. A saved shift of **3** came back as **0**.
The old [Astropy](cases/astropy-linear-clip.py) test used pixels that stayed in range.
Doubling 0.75 gave **1.5** instead of stopping at **1**.

**Can you get the expected number by hand?**
There are 4 × 3 × 2 = 24 ways to pick three of four items in order.
[Stan](cases/stan-log-falling-factorial.cpp) and its test used **ln(4)** instead of **ln(24)**.

**Could both answers be wrong?**
Try a second way to express the same input. In a [separate xarray 2026.9.0 example](judging/worked/README.md),
1 second and 1,000 milliseconds gave different readings. That exposes a problem.
Agreement alone cannot rule one out.

The [old pvlib check](docs/candidates/new-cases.md#pvlib-sunrise) called
the same function twice, with times in microseconds and nanoseconds.
For 40° N, 80° W at 19:00 US Eastern on
1 January 2019, both gave sunrise on **2 January** in 0.15.2. Both gave
**1 January** in 0.16.0. Which pair is right? It was already 2 January
in UTC, but the request was for the **local day**. [Check the date](cases/pvlib-sunrise.py)
even if you cannot work out the time of sunrise.

At 67.55 °F, [GeoCAT](cases/geocat-vapor-slope.py) gave a vapour pressure slope of **0.142723**
against an [old reference](docs/candidates/new-cases.md#single-value) of
**0.142793** kPa/°C. Its test allowed about seventy times that gap.
Allow for rounding in the calculation and in the reference.
For a purely relative limit use `pytest.approx(expected, rel=limit, abs=0)`.
For an expected zero, give `abs` the largest error you would ignore, in your own unit.

**Is converting there and back your only check?** 1 Å/fs is **1000** Å/ps.
The [MDAnalysis](cases/mdanalysis-speed.py) conversion gave **0.001** Å/ps.
The old test expected the wrong speed. [Converting back](docs/candidates/new-cases.md#mdanalysis-speed)
gave 1 Å/fs because the errors cancelled.

**Does it compare the number you use?**
The old [pandas](cases/pandas-quantile-bins.py) test checked labels.
The first bin included 1 on its label. The code put 1 in the [second bin](reasons/trials/python.txt#L79-L83).

**Did the comparison run, and would a failure count?**
In the old [matrixStats](cases/r-frequency-variance.R) test the weighted calculation gave **10.43398**.
Repeating the observations gave **9.91228**. The [script](reasons/trials/native.txt#L7-L11)
finished because the equality check was commented out.

In [scikit-learn](cases/3-sklearn-bayesian-ridge.py) the old [prediction check](reasons/trials/python.txt#L13-L17) ran and failed.
Its authors had told pytest to expect that, so the run still counted as a success (`XFAIL`).
Run your own tests with `pytest -ra -v`, or without installing pytest with
`uv run --with pytest pytest -ra -v test_yours.py`. It lists every test that ran and marks these as `XFAIL` or `SKIPPED`.
Look for each of your tests in that list. By default pytest searches directories
for `test_*.py` and `*_test.py` and collects functions starting with `test`.
Passing a file by name bypasses the file pattern.

</details>

<details>
<summary>A worked example with Hypothesis</summary>

For [rolling variance](docs/contracts.md), try one earlier value and allow for rounding.
[Hypothesis](https://hypothesis.readthedocs.io/) draws inputs from the range you give.
Its default limit of 100 passing examples can differ from the number of calls.
Save this as `test_old_value.py`:

```python
import pandas as pd, pytest
from hypothesis import given, strategies as st

@given(st.floats(-1e150, 1e150))
def test_old_value_does_not_matter(old):
    var = pd.Series([old, 1, 2, 1]).rolling(3).var().iloc[-1]
    assert var == pytest.approx(1 / 3, rel=0.01)
```

```bash
uv run --python 3.12 --with pandas==2.3.3 --with hypothesis --with pytest pytest test_old_value.py
```

A draw can expose the error on pandas 2.3.3, but a run can miss it.
Make the range as wide as what your function should accept. In a [similar test](bench/RESULT.md) of ours it found nothing between −10 and 10, and with up to 10^150 it found the error in 19 of 20.

**Keep the failure.** One run gave us `old=9999250.0`. Yours may differ.
Add `from hypothesis import example` to the imports and put
`@example(old=9999250.0)` just above `@given`. Keep both decorators.
Hypothesis now tries that value even on a machine with no saved examples.
With that input alone, pandas 2.3.3 gave 0.329427 instead of 1/3 and
3.0.0 passed the assertion.

</details>

<details>
<summary>Using a coding agent</summary>

Try the [short instructions](docs/test-instructions.md)
on one task first. If you keep them, add them to existing instructions at the project root.
Use [`AGENTS.md` for Codex](https://developers.openai.com/codex/guides/agents-md/)
or [`CLAUDE.md` for Claude Code](https://code.claude.com/docs/en/memory).

</details>

## Further reading

The [guide comparison](docs/testing-guides.md) links advice to each kind
of miss. We took the idea of keeping arithmetic beside the test from
[rseng-testing](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md).
[CodeRefinery](https://coderefinery.github.io/testing/test-design/) discusses
integer overflow and [Software Carpentry](https://swcarpentry.github.io/python-novice-inflammation/10-defensive.html)
asks which side of a boundary includes the endpoint.
Our [comparison](bench/RESULT.md) uses [Hypothesis](https://hypothesis.readthedocs.io/)
and [GeMTest](https://github.com/tum-i4/gemtest) to test relationships
between results. The [classification method](reasons/METHOD.md#second-pass)
links to studies of similar testing problems.
