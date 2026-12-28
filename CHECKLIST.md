# Could this test pass with the wrong number?

Take one function and its tests. Skip what does not fit. We have
[tried the instructions with agents](README.md#does-advice-help-to-find-such-errors)
but have yet to test the checklist with people. The groups follow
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
   Report a wrong result first, with expected and actual values. Keep the test
   failing on your branch unless maintainers agree to a strict expected failure
   linked to an issue.

## What to do next

8. Draw inputs from the full range the function should accept. A run can miss
   the error. Keep a failing input as a fixed example alongside the random draws.

<details>
<summary>What the old tests missed</summary>

**2. Inputs.** [NumPy](cases/numpy-zero-weight.py) gave **0** for the lowest
weighted quantile of 0, 1, 2 with counts 0, 0, 1. Only **2** remains.
The [old coverage rule](docs/contracts.md) alone allows several answers at probability zero.
[mlpack](cases/mlpack-batch-norm.cpp) passed 2,008 comparisons because it reset
the saved settings to the defaults the test used. A shift of **3** came back
as **0**. [Astropy](cases/astropy-linear-clip.py) only saw pixels in range.
Doubling 0.75 gave **1.5** despite a limit of **1**.

**3. Independent answers.** [Stan](cases/stan-log-falling-factorial.cpp) and its
test used ln(4) for three ordered picks from four items. There are 4 × 3 × 2 = 24
ways, so the answer is ln(24). [xarray](judging/worked/README.md) gave different
readings for 1 second and 1,000 milliseconds. Agreement can mislead too.
[pvlib](docs/candidates/new-cases.md#pvlib-sunrise) gave sunrise on 2 January
for both time units. At 19:00 US Eastern on 1 January 2019 it was already
2 January in UTC. The [local date](cases/pvlib-sunrise.py) was still 1 January.

**4. Tolerance.** At 67.55 °F [GeoCAT](cases/geocat-vapor-slope.py) gave
0.142723 against an [old reference](docs/candidates/new-cases.md#single-value)
of 0.142793 kPa/°C. The test allowed about seventy times that gap.

**5. One direction.** [MDAnalysis](cases/mdanalysis-speed.py) converted
1 Å/fs to **0.001** instead of **1,000** Å/ps. [Converting back](docs/candidates/new-cases.md#mdanalysis-speed)
gave 1 Å/fs because the errors cancelled.

**6. The number in use.** The first [pandas](cases/pandas-quantile-bins.py)
bin included 1 on its label. The code put 1 in the [second bin](reasons/trials/python.txt#L79-L83).

**7. A failure that counts.** [matrixStats](cases/r-frequency-variance.R) gave
10.43398 with weights and 9.91228 with repeated observations. The
[comparison](reasons/trials/native.txt#L7-L11) was commented out.
The [scikit-learn](cases/3-sklearn-bayesian-ridge.py) [prediction check](reasons/trials/python.txt#L13-L17)
ran and failed, but pytest expected that failure. See the [pytest checks](docs/test-instructions.md).

</details>

<details>
<summary>A worked example with Hypothesis</summary>

For [rolling variance](docs/contracts.md), an earlier reading outside the
window should have no effect. Save this as `test_old_value.py`.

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

In a [similar test](bench/RESULT.md), Hypothesis found nothing between −10
and 10. Widening the range to ±10¹⁵⁰ exposed the error in 19 of 20 runs.

**Keep the failure.** One run gave us `old=9999250.0`. Yours may differ.
Add `from hypothesis import example` to the imports and put
`@example(old=9999250.0)` just above `@given`. Keep both decorators.
Hypothesis now tries that value even on a machine with no saved examples.
With that input alone, pandas 2.3.3 gave 0.329427 instead of 1/3 and
3.0.0 passed the assertion.

</details>

## Further reading

Try the [agent instructions](docs/test-instructions.md) on one task before
adding them to [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/)
or [CLAUDE.md](https://code.claude.com/docs/en/memory) at the project root.

The [guide comparison](docs/testing-guides.md) links advice to each kind
of miss. We took the idea of keeping arithmetic beside the test from
[rseng-testing](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md).
The [classification method](reasons/METHOD.md#second-pass) links to related studies.
