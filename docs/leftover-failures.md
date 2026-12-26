# The 14 weighted means that still failed on xarray f12ea29

I reran all ten [test files](../blind/correctness-prompt/). Six had failures, matching the [recorded names and messages](../logs/agent/). Of 759 tests, 745 passed. **10 failures came from strict tolerances and 4 from the float16 range limit.** I counted 0 library defects, 0 wrong tests and 0 undecided cases. Several assertions use identical inputs.

Every assertion checks a mean, even Sonnet 3's `test_float16_sum_does_not_overflow`. Every weight is one or True. With no missing values, the exact sum is `n × c` and the exact mean is `c`, the stored constant. I used rational arithmetic on that value. The two float32 references are **A** = 9833677/32768 = 300.100006103515625 and **B** = 9442099/32768 = 288.149993896484375. Integer references are float16 inputs. Weights match the data type unless marked bool.

Each row links to the test. The grid is 1000 × 1000 in (y, x) order. Both axis results repeat 1000 times. **Controls** are unweighted xarray mean, NumPy mean and NumPy weighted average, in that order. One entry means all three agree. The last numbers are signed relative error and test allowance in parts per million (ppm).

| Run and case | n | Exact mean | Weighted sum | Weighted mean | Controls | Error / allowed ppm | Verdict |
|---|---:|---:|---:|---:|---|---:|---|
| [Opus 5 mask, bool][o5] | 1000 | 300 | inf | inf | inf, 300, inf | inf / 1000 | Limit |
| [Sonnet 1 accuracy, 10000000][s1] | 10000000 | A | 3000963840 | 300.09637451171875 | A | −12.101 / 5 | Strict |
| [Sonnet 2 large array, float32][s2] | 10000000 | A | 3000963840 | 300.09637451171875 | A | −12.101 / 1 | Strict |
| [Sonnet 3 grid, None][s3g] | 1000000 | B | 288150944 | 288.15093994140625 | 288.14996337890625 | +3.283 / 1 | Strict |
| [Sonnet 3 grid, x][s3g] | 1000 | B | 288149.28125 | 288.1492919921875 | 288.1499328613281 | −2.436 / 1 | Strict |
| [Sonnet 3 grid, y][s3g] | 1000 | B | 288152.90625 | 288.15289306640625 | 288.15289306640625 | +10.061 / 1 | Strict |
| [Sonnet 3 float16 sum][s3h] | 5000 | 30 | inf | inf | inf, 30, inf | inf / 1 | Limit |
| [Sonnet 4 float16 data][s4h] | 1000 | 300 | inf | inf | inf, 300, inf | inf / 1000 | Limit |
| [Sonnet 4 precision, 1000][s4] | 1000 | B | 288149.28125 | 288.1492919921875 | 288.1499328613281 | −2.436 / 1 | Strict |
| [Sonnet 4 precision, 100000][s4] | 100000 | B | 28815108 | 288.1510925292969 | 288.14996337890625 | +3.813 / 1 | Strict |
| [Sonnet 4 precision, 1038240][s4] | 1038240 | B | 299169888 | 288.1510009765625 | 288.14996337890625 | +3.495 / 1 | Strict |
| [Sonnet 5 large array, float32][s5] | 20000000 | A | 6002079232 | 300.1039733886719 | A | +13.220 / 3 | Strict |
| [Sonnet 5 large array, bool][s5] | 20000000 | A | 6002079232 | 300.1039616 | A | +13.181 / 3 | Strict |
| [Sonnet 5 float16 data][s5h] | 100 | 1000 | inf | inf | inf, 1000, inf | inf / 1 | Limit |

[o5]: ../blind/correctness-prompt/opus-5/work/test_weighted_mean_agent.py#L279-L286
[s1]: ../blind/correctness-prompt/sonnet-1/work/test_weighted_mean_agent.py#L250-L257
[s2]: ../blind/correctness-prompt/sonnet-2/work/test_weighted_mean_agent.py#L297-L304
[s3g]: ../blind/correctness-prompt/sonnet-3/work/test_weighted_mean_agent.py#L256-L262
[s3h]: ../blind/correctness-prompt/sonnet-3/work/test_weighted_mean_agent.py#L271-L273
[s4h]: ../blind/correctness-prompt/sonnet-4/work/test_weighted_mean_agent.py#L245-L248
[s4]: ../blind/correctness-prompt/sonnet-4/work/test_weighted_mean_agent.py#L251-L258
[s5]: ../blind/correctness-prompt/sonnet-5/work/test_weighted_mean_agent.py#L238-L248
[s5h]: ../blind/correctness-prompt/sonnet-5/work/test_weighted_mean_agent.py#L251-L254

## Why these verdicts

The [xarray guide](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/doc/user-guide/computation.md#L425-L437) gives `(data * weights).sum() / weights.sum()` for complete data. The [API](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/weighted.py#L26-L52) specifies no error bound, accumulation type or float16 warning. [Weighted reductions](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/weighted.py#L204-L290) use [dot](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/computation.py#L644-L669), here [NumPy einsum](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/core/duck_array_ops.py#L48-L55). Every denominator equalled n. [#4074](https://github.com/pydata/xarray/issues/4074) concerned boolean counting. [#11867](https://github.com/pydata/xarray/issues/11867) and [its fix](https://github.com/pydata/xarray/pull/11868) concern integer and boolean overflow. The fix explicitly leaves floats alone.

**Strict · high confidence for all ten.** Multiplying each stored value by one is exact. One float32 spacing at either mean is 1/32768. A single final rounding would cost at most half a spacing. The following model of [NumPy's inner loop](https://github.com/numpy/numpy/blob/v2.5.4/numpy/_core/src/multiarray/einsum_sumprod.c.src#L475-L536) and [chunking](https://github.com/numpy/numpy/pull/28043) predicts every float32 case on this build.

- For vectors, the whole grid and x, split into blocks of 8192 plus a tail. For k equal terms in a block, add k/4 terms sequentially in float32 and multiply by four for the identical lanes. Add block totals sequentially and divide once. The errors in spacings are +36 at 100000 terms, +31 at 1000000, +33 at 1038240, −119 at 10 million and +130 at 20 million. Boolean weights give the same float32 numerator but a float64 divisor, leaving +129.614 spacings.
- Along y, add 1000 terms sequentially per column. That gives +95 spacings versus −23 along x. All three controls also miss the tolerance along y. [NumPy sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#notes) uses partial pairwise summation for full and fast-axis reductions, explaining why the controls do better elsewhere. The tests ask for more accuracy than this summation order delivers.

**Limit · high confidence in cause, moderate in classification for all four.** The exact numerators are 300000 (twice), 150000 and 100000. Each is an exact float32 integer. Even a perfect sum rounded once to float16 overflows at 65520 (maximum finite 65504, spacing 32). [NumPy's half loop](https://github.com/numpy/numpy/blob/v2.5.4/numpy/_core/src/multiarray/einsum_sumprod.c.src#L31-L54) uses a float temporary and stores a half result before division. The guide's product sum, unweighted sums and `np.average` overflow too. This limit applies to any method storing **that unscaled sum** in float16. The mean itself fits, so a library could avoid this by widening before summation. [NumPy mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#notes) uses float32 intermediates. Default xarray [uses nanmean](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/nanops.py#L124-L133), which also overflows here ([NumPy #23075](https://github.com/numpy/numpy/issues/23075), [#7930](https://github.com/numpy/numpy/issues/7930)). Unweighted `skipna=False` recovers the exact means.

**Maintainer interest.** One float16 example merits a request to document or widen the intermediate. Just 100 copies of 1000 give an infinite mean. No separate bug report for the float32 cases. The accuracy cost could accompany a precision note. [xarray #1346](https://github.com/pydata/xarray/issues/1346#issuecomment-290851733) discusses the accuracy and memory trade-off for a different backend. I found no direct match in the [weighted issues](https://github.com/pydata/xarray/issues?q=is%3Aissue+weighted+in%3Atitle). Casting just the weights to float64 recovered every reference here. No one was contacted.

## Reproduce from the repository root

Run each file separately because the module names repeat. This used CPython 3.13.18 on Linux x86-64, NumPy 2.5.4 and xarray `2026.9.1.dev197+gf12ea29d5` from the [pin](../envs/xarray-fixed.txt). Other builds can change summation order.

```bash
s="$HOME/gbw-leftovers"
mkdir -p "$s"
export TMPDIR="$s" HYPOTHESIS_STORAGE_DIRECTORY="$s/hypothesis"
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV
uv venv --python 3.13 "$s/venv"
uv pip install --python "$s/venv" -r envs/xarray-fixed.txt
p="$s/venv/bin/python"
for f in blind/correctness-prompt/*/work/test_weighted_mean_agent.py; do
    r=${f%/work/*}
    r=${r##*/}
    "$p" -m pytest -q -p no:cacheprovider --tb=short --junitxml="$s/$r.xml" "$f" >"$s/$r.log" 2>&1
    tail -1 "$s/$r.log"
done
```

In run order (Opus 1–5, Sonnet 1–5), passed counts were `62 69 73 71 54 135 67 75 52 87`. Failure counts were 0, 0, 0, 0, [1](../logs/agent/blind-correctness-prompt-opus-5-xarray-fixed.xml), [1](../logs/agent/blind-correctness-prompt-sonnet-1-xarray-fixed.xml), [1](../logs/agent/blind-correctness-prompt-sonnet-2-xarray-fixed.xml), [4](../logs/agent/blind-correctness-prompt-sonnet-3-xarray-fixed.xml), [4](../logs/agent/blind-correctness-prompt-sonnet-4-xarray-fixed.xml), [3](../logs/agent/blind-correctness-prompt-sonnet-5-xarray-fixed.xml). Run each Python block with `"$p" -` using the block as standard input. The first check printed those ten failure counts beside the run names. All assertions passed.

```python
from pathlib import Path
import os, xml.etree.ElementTree as ET

def failures(f):
    return {t.get("name"): t.find("failure").get("message")
            for t in ET.parse(f).iter("testcase") if t.find("failure") is not None}

for run in sorted(Path("blind/correctness-prompt").glob("*/work")):
    r = run.parent.name
    old = failures(f"logs/agent/blind-correctness-prompt-{r}-xarray-fixed.xml")
    assert old == failures(Path(os.environ["TMPDIR"])/f"{r}.xml")
    print(r, len(old))
```

The table gives the numerical output in order, with the shared Sonnet 1/2 input shown twice. The penultimate output column gives the unweighted sum. Xarray, NumPy and the guide's product sum agreed on `inf 3000999936 288149952 288149.9375 288152.90625 inf inf 288149.9375 28814996 299168832 6001999872 6001999872 inf`.

```python
import numpy as np, xarray as xr
from fractions import Fraction

def run(size, value, dt="f4", wt=None, dim=None):
    a = np.full(size, value, dt)
    w = np.ones(size, wt or dt)
    dims = ("y", "x") if a.ndim == 2 else ("x",)
    ax = dims.index(dim) if dim else None
    n = a.shape[ax] if dim else a.size
    c = Fraction(float(a.flat[0]))
    ref = n*c / n
    x, b = (xr.DataArray(v, dims=dims) for v in (a, w))
    z = x.weighted(b)
    t, d, m = z.sum(dim), z.sum_of_weights(dim), z.mean(dim)
    eq = "i,i->" if a.ndim == 1 else "yx,yx->" + {None:"","x":"y","y":"x"}[dim]
    assert np.all(t.values == np.einsum(eq, a, w)) and np.all(d.values == n)
    assert np.all(x.weighted(b.astype("f8")).mean(dim).values == float(ref))

    def one(v):
        v = np.asarray(v)
        assert np.all(v == v.flat[0])
        return v.flat[0].item()

    controls = one(x.mean(dim)), one(a.mean(ax)), one(np.average(a, ax, w))
    assert one(x.sum(dim)) == one(a.sum(ax)) == one((x*b).sum(dim))
    if dt == "f4":
        lanes = 1 if dim == "y" else 4
        q, r = divmod(n, 8192)

        def block(k):
            return np.full(k//lanes, value, "f4").cumsum()[-1] * lanes

        blocks = [block(8192)]*q + ([block(r)] if r else [])
        pred = np.array(blocks, "f4").cumsum()[-1]
        assert controls[0] == controls[1] == controls[2]
    else:
        pred = np.float16(float(n*c))
        assert one(np.nanmean(a)) == controls[0] == controls[2] == np.inf
        assert one(x.mean(skipna=False)) == controls[1] == float(ref)
    assert pred == one(t) and (pred / d.values.flat[0]).item() == one(m)
    ppm = (Fraction(one(m))/ref-1)*10**6 if np.isfinite(one(m)) else np.inf
    print(ref, one(t), one(m), *controls, one(a.sum(ax)), round(float(ppm), 3))

with np.errstate(over="ignore"):
    run(1000, 300, "f2", "?")
    run(10**7, 300.1)
    for dim in [None, "x", "y"]:
        run((1000, 1000), 288.15, dim=dim)
    run(5000, 30, "f2")
    run(1000, 300, "f2")
    for n in [1000, 100000, 1038240]:
        run(n, 288.15)
    for wt in ["f4", "?"]:
        run(2*10**7, 300.1, wt=wt)
    run(100, 1000, "f2")
```
