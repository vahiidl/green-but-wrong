# What happened to the wrong number?

This records the original v1.0 study. We later [withdrew RidgeCV](../docs/candidates/after-v1.md#ridgecv-correction).

Two AI readers followed the [second pass](METHOD.md#second-pass) separately.
They agreed on **37 of the first 39** answers and **8 of the later 8**
before we settled the differences. Each case counts once, for the closest
check before the fix. We chose the cases knowing the errors.

| What the check did | First 39 A | B | Settled | Later 8 A | B | Settled |
|---|---:|---:|---:|---:|---:|---:|
| Never tried an input that went wrong | 27 | 26 | 26 | 3 | 3 | 3 |
| Accepted the wrong number | 5 | 6 | 6 | 5 | 5 | 5 |
| Ran the input but never looked at the number | 4 | 3 | 4 | 0 | 0 | 0 |
| Rejected it, with failure expected or the check excluded | 3 | 4 | 3 | 0 | 0 | 0 |

- [Boost.Histogram merge](trials/README.md#boosthistogram-merge). A chose
  the test that merged identical samples. B found the storage test. It
  accepted 0.242424… instead of 1 **for the supplied summaries**. We took B’s answer.
- [Dask lookup](trials/README.md#dask-lookup-partitions). B saw expected
  failures. All nine stopped at the names, before comparing values.
  We took A's answer, never looked at.

## Agreement on labels

These are the readers' original labels for the checks they each chose.
A case can have several labels. **Both** counts cases where both chose
the label. **Agree** also counts cases where neither chose it.

| Label | First 39 A | B | Both | Agree | Later 8 A | B | Both | Agree |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Coincidental correctness | 16 | 22 | 15 | 31 | 3 | 3 | 3 | 8 |
| Missing coverage | 11 | 4 | 4 | 32 | 0 | 0 | 0 | 8 |
| Incorrect oracle | 5 | 5 | 4 | 37 | 5 | 3 | 3 | 6 |
| Weak oracle | 3 | 3 | 3 | 39 | 0 | 0 | 0 | 8 |
| Oracle anchoring | 2 | 1 | 1 | 38 | 2 | 2 | 2 | 8 |
| Skipped test | 2 | 2 | 2 | 39 | 0 | 0 | 0 | 8 |
| Expected failure | 1 | 2 | 1 | 38 | 0 | 0 | 0 | 8 |
| Common source | 3 | 1 | 1 | 37 | 3 | 1 | 1 | 6 |
| Tolerance masking | 0 | 0 | 0 | 39 | 0 | 0 | 0 | 8 |
| Rotten green test | 0 | 0 | 0 | 39 | 0 | 0 | 0 | 8 |
| Unknown | 1 | 0 | 0 | 38 | 0 | 0 | 0 | 8 |

Both readers also proposed a common source for SciPy's noncentral t test.
That test records a comparison with an earlier version of SciPy.
We retained **common source** only for [GeoCAT](../docs/candidates/new-cases.md#stored-array).
Its test names the script that generated the stored answers. The script
calls NCL, which used the same wrong constant as GeoCAT. We do not know
which version of NCL generated the file.

We left out labels and rows marked `(second)` because they cover other
checks. For the later eight, both readers also found coincidental correctness
in a midnight sunrise test and tolerance masking in a [separate GeoCAT
test](../docs/candidates/new-cases.md#single-value).

### Where the labels differed

First 39, using the case names in [A](second-pass/reader-a.md) and
[B](second-pass/reader-b.md).

- A chose missing coverage and B chose coincidental correctness for
  `xarray-weighted-mean`, `astropy-masked-limit`, `dask-cumulative-product`,
  `julia-quantile-width`, `pandas-duration-median`, `r-mad-subset` and
  `statsmodels-fdr-order`. The readers drew different lines between a
  missing input type or option and code that ran on safe inputs.
- `boost-histogram-merge` got coincidental correctness from A and
  incorrect oracle from B. For `dask-lookup-partitions`, A wrote unknown
  and B chose expected failure.
- Only A added a common source for `boost-math-hypergeometric` and
  `scipy-tukey-support`. A also added oracle anchoring for the former
  and incorrect oracle for the latter.

For the later eight, [A](second-pass/reader-a-new.md) and
[B](second-pass/reader-b-new.md) both chose oracle anchoring for
`pvlib-sunrise` and `distributions-truncated-quantile`. Only A also
chose incorrect oracle and voted for a common source on each.

## Recount

<details>
<summary>Python script to count agreements and list disagreements</summary>

Run this with Python 3 from the repository root. Labels nobody chose
have zero votes and full agreement.

```python
from collections import Counter
from pathlib import Path

def read(who, suffix):
    answers, labels = {}, {}
    path = Path(f"reasons/second-pass/reader-{who}{suffix}.md")
    for line in path.read_text().splitlines():
        if not line.startswith("| ") or line.count("|") < 8:
            continue
        _, case, answer, _, tags, *_ = [s.strip() for s in line.split("|")]
        if case == "Case" or case.endswith(" (second)"):
            continue
        assert case not in answers
        answers[case] = answer
        labels[case] = {t for t in tags.split(", ") if not t.endswith(" (second)")}
    return answers, labels

for suffix, n in [("", 39), ("-new", 8)]:
    a, x = read("a", suffix)
    b, y = read("b", suffix)
    assert a.keys() == b.keys() and len(a) == n
    diff = {k: (a[k], b[k]) for k in a if a[k] != b[k]}
    print(n - len(diff), diff)
    final = a.copy()
    if not suffix:
        final["boost-histogram-merge"] = b["boost-histogram-merge"]
    for answers in (a, b, final):
        print(Counter(answers.values()))
    for tag in sorted(set.union(*x.values(), *y.values())):
        left = {k for k in a if tag in x[k]}
        right = {k for k in b if tag in y[k]}
        print(tag, len(left), len(right), len(left & right), n - len(left ^ right))
        print("A only", sorted(left - right), "B only", sorted(right - left))
```

</details>
