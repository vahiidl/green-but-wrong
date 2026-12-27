# Can your assertion catch a real error?

A pixel has an intensity between 0 and 1, inclusive. For this display,
double the intensity, then clip the result to that same range. A pixel
of 0.25 should display as 0.5.

For practice, pick a pixel and predict its display value. There is no score.

## Write a test

In an empty folder, save this as `test_stretch.py`.

```python
from astropy.visualization import LinearStretch


def display(pixel):
    return LinearStretch(slope=2)([pixel], clip=True)[0]


def test_display():
    assert display(0.25) == 0.5
```

Add an assertion for a different pixel. Choose a multiple of 0.125
between 0 and 1 so the arithmetic is exact. Work out the expected value
by hand before running the code.

## Try it on both releases

On Linux with [uv](https://docs.astral.sh/uv/), run these commands
one at a time in that folder. Keep the same test for both.

```bash
uv run --python 3.12 --with astropy==7.0.1 --with numpy==2.2.0 --with pytest pytest -q test_stretch.py
uv run --python 3.12 --with astropy==7.0.2 --with numpy==2.2.0 --with pytest pytest -q test_stretch.py
```

- **Both pass.** Try a pixel that exercises a different part of the rule.
- **Your assertion fails only on the first release.** Compare the value
  pytest prints with your calculation. Can you explain the difference?
- **Your assertion fails on the second release.** Check the arithmetic
  and the call against the rule, even if the first release passed.
- **An import or installation fails.** Fix the setup first. The assertion
  never ran.

<details>
<summary>Show a solution and what went wrong</summary>

Add this line inside `test_display`.

```python
    assert display(0.75) == 1.0
```

Doubling 0.75 gives 1.5. The display must cap that at 1.
Astropy 7.0.1 returned **1.5**. It clipped the input and left the
result above the limit. Astropy 7.0.2 returned **1.0**.
The original pixel, 0.25, needs no clipping, so both versions pass
the first assertion.

Try the [full test](../cases/astropy-linear-clip.py) to see how a
negative offset can also take a pixel below the lower limit.

</details>
