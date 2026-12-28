# What should the test say?

[Open the printable session](https://vahiidl.github.io/green-but-wrong/exercise.html)
or use [site/exercise.html](../site/exercise.html) offline in your browser.
Our website and exercise text use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
and our code uses [MIT](../LICENSE).

Allow about 45 minutes for six functions. We haven’t timed people yet.
Give everyone paper, a pen and a calculator. For each passing check,
write one new test with an input, an expected result and a reason.

**Working alone?** Stay on the participant sheet until you finish all six.
The leader’s sheet and page two of the print preview show the answers.

Print one copy per person, single-sided on A4. Hand out only page one.
For ten people, prepare five pairs. Everyone marks a partner’s paper
at the same time using page two.

After marking, open the key in a browser. Its links lead to the
originals we adapted for paper. The commands at the top of each file
run the test before and after the fix.

## Optional feedback

Count people who tried at least one task. Use the group totals on the
leader’s sheet to count each error once. Note what confused people.
[Share those totals and problem spots](https://github.com/vahiidl/green-but-wrong/issues/new?template=exercise.yml)
only if you like. GitHub shows your account publicly. Leave out names,
institutions, individual scores and answers.

## After the exercise · ten minutes with a projector

The pandas bin labels pass the test. Where did the value go?
Before class, open an empty folder in an editor and a terminal with
[uv](https://docs.astral.sh/uv/) on Linux, macOS or Windows (PowerShell 7). Prepare step 1 in advance
to download both versions. Keep the same folder for the lesson.

### 1. Check the labels · 3 minutes

Save this as `bins.py`. It reproduces the [old pandas check](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/reshape/test_qcut.py#L178-L188)
for duplicate cuts set to `"drop"`.

```python
import pandas as pd

values = [0, 0, 0, 0, 1, 2, 3]
result = pd.qcut(values, 3, duplicates="drop")
expected = pd.IntervalIndex([pd.Interval(-0.001, 1), pd.Interval(1, 3)])
pd.testing.assert_index_equal(result.categories, expected)
print("Labels pass")
```

Run separately. Each prints `Labels pass`.

```bash
uv run --quiet --no-project --python 3.12 --with pandas==2.3.3 python bins.py
uv run --quiet --no-project --python 3.12 --with pandas==3.0.0 python bins.py
```

### 2. Ask the room · 3 minutes

Which bin gets 1? There are six gaps between seven observations.
The cuts at ⅓ and ⅔ fall at positions 2 and 4, counting from zero.
Those values are 0 and 1. The first cut repeats the minimum, so
pandas drops the duplicate. Two bins remain, labelled (−0.001, 1]
and (1, 3]. The square bracket includes 1 in the first bin, code 0.

### 3. Check membership · 4 minutes

Add these lines below the label check. Keep the input unchanged.

```python
print("Bin code for 1:", result.codes[4])
assert result.codes[4] == 0, "1 belongs in the first bin"
```

```bash
uv run --quiet --no-project --python 3.12 --with pandas==2.3.3 python bins.py
```

Expect a failure. The traceback is shortened here.

```text
Labels pass
Bin code for 1: 1
...
AssertionError: 1 belongs in the first bin
```

```bash
uv run --quiet --no-project --python 3.12 --with pandas==3.0.0 python bins.py
```

```text
Labels pass
Bin code for 1: 0
```

The [old check and the extra assertion](../reasons/trials/python.txt#L79-L83)
look at different results. A rounded label can look right while the
assignment is wrong. Which result would your analysis actually use?
