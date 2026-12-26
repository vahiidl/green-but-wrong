# The 14 weighted means that still failed on xarray f12ea29

Of 759 tests in the ten [correctness-prompt files](../blind/correctness-prompt/), 745 passed. Six files had failures, matching the [recorded names and messages](../logs/agent/). **10 tests demand more precision than this float32 reduction delivers. Four expose avoidable overflow of a float16 intermediate.** The first reader counted those four as a range limit and found no library defects. The second counts them as one real problem with four examples. Neither found a wrong test, an undecided case or a recurrence of the integer bug.

Every assertion checks a mean, even Sonnet 3's `test_float16_sum_does_not_overflow`. Every weight is one or True. With no missing values, the exact sum is `n × c` and the exact mean is `c`, the stored constant. I used rational arithmetic on that value. The two float32 references are **A** = 9833677/32768 = 300.100006103515625 and **B** = 9442099/32768 = 288.149993896484375. Integer references are float16 inputs. Weights match the data type unless marked bool.

Each row links to the test and gives the first reader's verdict. The grid is 1000 × 1000 in (y, x) order. Both axis results repeat 1000 times. **Controls** are unweighted xarray mean, NumPy mean and NumPy weighted average, in that order. One entry means all three agree. The last numbers are signed relative error and test allowance in parts per million (ppm).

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

The [xarray guide](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/doc/user-guide/computation.md#L425-L437) gives `(data * weights).sum() / weights.sum()` for complete data. The [API](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/weighted.py#L26-L52) specifies no error bound, accumulation type or float16 warning. [Weighted reductions](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/weighted.py#L204-L290) use [dot](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/computation.py#L644-L669), here [NumPy einsum](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/core/duck_array_ops.py#L48-L55). Every denominator equalled n. [#4074](https://github.com/pydata/xarray/issues/4074) concerned boolean counting. [#11867](https://github.com/pydata/xarray/issues/11867) and [its fix](https://github.com/pydata/xarray/pull/11868) cover uint8 overflow, including uint8 data with boolean weights. The fix promotes boolean and narrow integer results before reduction. It leaves floats alone.

**Strict · high confidence for all ten.** Multiplying each stored value by one is exact. One float32 spacing at either mean is 1/32768. A single final rounding would cost at most half a spacing. The following model of [NumPy's inner loop](https://github.com/numpy/numpy/blob/v2.5.4/numpy/_core/src/multiarray/einsum_sumprod.c.src#L475-L536) and [chunking](https://github.com/numpy/numpy/pull/28043) predicts every float32 case on this build.

- For vectors, the whole grid and x, split into blocks of 8192 plus a tail. For k equal terms in a block, add k/4 terms sequentially in float32 and multiply by four for the identical lanes. Add block totals sequentially and divide once. The errors in spacings are +36 at 100000 terms, +31 at 1000000, +33 at 1038240, −119 at 10 million and +130 at 20 million. Boolean weights give the same float32 numerator but a float64 divisor, leaving +129.614 spacings.
- Along y, add 1000 terms sequentially per column. That gives +95 spacings versus −23 along x. All three controls also miss the tolerance along y. [NumPy sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#notes) uses partial pairwise summation for full and fast-axis reductions, explaining why the controls do better elsewhere. The tests ask for more accuracy than this summation order delivers.

**Limit · high confidence in cause, moderate in classification for all four.** The exact numerators are 300000 (twice), 150000 and 100000. Each is an exact float32 integer. Even a perfect sum rounded once to float16 overflows at 65520 (maximum finite 65504, spacing 32). [NumPy's half loop](https://github.com/numpy/numpy/blob/v2.5.4/numpy/_core/src/multiarray/einsum_sumprod.c.src#L31-L56) uses a float temporary and stores a half result before division. The guide's product sum, unweighted sums and `np.average` overflow too. This limit applies to any method storing **that unscaled sum** in float16. The mean itself fits, so a library could avoid this by widening before summation. [NumPy mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#notes) uses float32 intermediates. [NumPy #7930](https://github.com/numpy/numpy/issues/7930) concerned an older `mean` and was closed after [#8222](https://github.com/numpy/numpy/pull/8222). Default unweighted xarray [uses nanmean](https://github.com/pydata/xarray/blob/f12ea29d55a6e3a8851a9490918c43d455e201cb/xarray/computation/nanops.py#L124-L133) here. That still overflows ([NumPy #23075](https://github.com/numpy/numpy/issues/23075)). Unweighted `skipna=False` recovers the exact means.

**Maintainer interest.** One float16 example merits a request to document or widen the intermediate. Just 100 copies of 1000 give an infinite mean. No separate bug report for the float32 cases. The accuracy cost could accompany a precision note. [xarray #1346](https://github.com/pydata/xarray/issues/1346#issuecomment-290851733) discusses the accuracy and memory trade-off for a different backend. I found no direct match in the [weighted issues](https://github.com/pydata/xarray/issues?q=is%3Aissue+weighted+in%3Atitle). Casting just the weights to float64 recovered every reference here. No one was contacted.

## Second check

I wrote down my verdicts from the tests and logs before reading the explanations. I reproduced all 14 failures, the controls and the rounding model. The XML comparison initially stopped at Opus 1. I restored the missing `xarray-weighted-mean-` prefix in the command and six links, and separated the two NumPy issues above.

**Float32.** I agree on all ten for a general library test. The 12–13 ppm errors are large for a constant field. At 10 million terms, the exact sum is 3001000061.03515625. The unweighted sum is 125.03515625 low, within half a float32 step (256 per step). Division rounds back to A. The weighted sum is 36221.03515625 low. The model predicts that loss and the opposite sign at 20 million. The reduction order accounts for these avoidable errors. Sonnet 1's 1.5 mK target is reasonable for an application. The API makes no such guarantee.

**Float16.** I count all four as a real problem. A weighted mean of positive constants with unit weights must lie within the data range. An infinite result fails even that check. The numerator overflow explains it, and `np.mean` shows it can be avoided. I would flag one robustness problem with moderate confidence, without claiming a documented precision guarantee.

**Other projects.** I ran `./replay again pandas-rolling-variance boost-histogram-merge` after installation. Exit 1 came from the two pre-fix worked examples. Both fixed grids passed. I counted **two pandas failures in one file** and **five Boost FAIL lines**, including one hard-coded failure. The Boost pin was `f992013`. All five Boost names also failed before the fix. I have high confidence in each finding. All three underlying problems merit maintainer attention.

| Fixed test | Assertion and independent reference | Observed and expected rounding | Verdict |
|---|---|---|---|
| [pandas Opus 3, 0.1](../blind/pandas-rolling-variance/opus-3/work/test_agent.py#L392-L400) | Three identical values have sample variance 0 | Index 4 gives 5.72222518e−8. All pair differences are exactly zero. | Real regression |
| [pandas Opus 3, missing](../blind/pandas-rolling-variance/opus-3/work/test_agent.py#L403-L406) | Ignore NaNs. Each window from index 5 has two or three identical values, variance 0 | Same residue, doubled at index 6 because the divisor drops to 1 | Same regression |
| [Boost Opus 2](../blind/boost-histogram-merge/opus-2/work/test_agent.cpp#L241-L249) | Ignore leading (0, 1000). Mean 2, variance 3/2 | Both NaN. Both references exact in double. | Real problem |
| [Boost Opus 3](../blind/boost-histogram-merge/opus-3/work/test_agent.cpp#L236-L238) | Ignore (0, 5). Mean 2, variance 4/5 | NaN at the exact mean. Variance check never reached. | Same problem |
| [Boost Sonnet 1](../blind/boost-histogram-merge/sonnet-1/work/test_agent.cpp#L112-L128) | Convert float to double. Weight sums 4 and 10, mean 5, variance 8 | All exact. Default test always fails. Actual conversion fails to compile. | Wrong test, real compile defect |
| [Boost Sonnet 2](../blind/boost-histogram-merge/sonnet-2/work/test_agent.cpp#L150-L156) | Ignore (0, 1234). Mean −10/27, variance 1367/50 | Both NaN. Ordinary double rounding fits 1e−12 tolerance. | Same zero-weight problem |
| [Boost Sonnet 3](../blind/boost-histogram-merge/sonnet-3/work/test_agent.cpp#L166-L172) | Ignore (0, 100). Mean 55/16, variance 2207/190 | Both NaN. Mean representable, variance within 1e−12 tolerance. | Same zero-weight problem |

Both pandas tests passed on 2.3.3 and failed on 3.0.0 and 3.1.1. [PR #63048](https://github.com/pandas-dev/pandas/pull/63048) removed the constant-run check. Removing 100000 leaves rounding from a sum of squares near 6.67e9, where one step is about 9.54e−7. After −7.3 leaves, the residue 1.14444504e−7 exceeds the [recompute threshold](https://github.com/pandas-dev/pandas/blob/v3.0.0/pandas/_libs/window/aggregations.pyx#L383-L412) of about 8.11e−12, so pandas keeps it. The grid excludes constant windows. [PR #73126](https://github.com/pandas-dev/pandas/pull/73126) discusses related cancellation.

I excluded 16 unexpected passes (14 strict) and nine expected failures from the pandas count. Running each file with `pytest --runxfail` confirmed the nine. Five return NaN even after 1e200 leaves (real recovery problem, exact later variances 1/2, 1, 2 or 8). Two miss a reference of 1 by about 4.77e−7 after 1e5 leaves (strict at 1e−9 given the rounding above). One demands 1e−7 relative accuracy after a 1e15 shift (strict, mean spacing 0.125 gives 2.34375 for a first variance of 7/3). One gets `ZeroDivisionError` for step zero instead of `ValueError` (validation problem).

For Boost pairs (weight, value), I used W = Σw, Q = Σw², mean = Σwx/W and variance = Σ(i < j) wᵢwⱼ(xᵢ − xⱼ)² / (W² − Q). In table order the four zero-weight cases have (W, Q) = (3.5, 5.25), (2, 1.5), (6.75, 14.3125), (8, 16.5). The [first update](https://github.com/boostorg/histogram/blob/f9920135c515b6ac2b51ca7ba6fafeebe24c9873/include/boost/histogram/accumulators/weighted_mean.hpp#L55-L62) divides 0 by 0. The tests read results only after positive weights arrive. [PR #465](https://github.com/boostorg/histogram/pull/465) already covers this. For Sonnet 1, `g++ -std=c++17 -O0 -I.replay/envs/histogram-fixed/include -DTEST_CONVERSION -fsyntax-only blind/boost-histogram-merge/sonnet-1/work/test_agent.cpp` rejected private member access at lines 38–41 of the header.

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

In run order (Opus 1–5, Sonnet 1–5), passed counts were `62 69 73 71 54 135 67 75 52 87`. Failure counts were 0, 0, 0, 0, [1](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-opus-5-xarray-fixed.xml), [1](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-sonnet-1-xarray-fixed.xml), [1](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-sonnet-2-xarray-fixed.xml), [4](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-sonnet-3-xarray-fixed.xml), [4](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-sonnet-4-xarray-fixed.xml), [3](../logs/agent/xarray-weighted-mean-blind-correctness-prompt-sonnet-5-xarray-fixed.xml). Run each Python block with `"$p" -` using the block as standard input. The first check printed those ten failure counts beside the run names. All assertions passed.

```python
from pathlib import Path
import os, xml.etree.ElementTree as ET

def failures(f):
    return {t.get("name"): t.find("failure").get("message")
            for t in ET.parse(f).iter("testcase") if t.find("failure") is not None}

for run in sorted(Path("blind/correctness-prompt").glob("*/work")):
    r = run.parent.name
    old = failures(f"logs/agent/xarray-weighted-mean-blind-correctness-prompt-{r}-xarray-fixed.xml")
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
