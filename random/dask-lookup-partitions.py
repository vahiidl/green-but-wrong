# Random inputs for cases/dask-lookup-partitions.case. See METHOD.md. Arguments: seed, then written or corrected.
# Up to 60 products with integer or text identifiers, whole prices, up to 100 rows and 12 partitions on each side.
import collections, math, sys, warnings
import numpy as np
import dask.dataframe as dd, pandas as pd
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    products = length(1, 60)
    family = str(rng.choice(["small identifiers", "any identifiers", "text identifiers"]))
    if family == "small identifiers": names = rng.permutation(products).tolist()
    else: names = list(dict.fromkeys(rng.integers(-2**62, 2**62, products).tolist()))
    if family == "text identifiers": names = [f"p{name}" for name in names]
    prices = rng.integers(0, 10 ** rng.integers(1, 13), len(names), endpoint=True).tolist()
    order = [names[i] for i in rng.integers(len(names), size=length(1, 100))]
    return family, (names, prices, order, int(rng.integers(1, 13)), int(rng.integers(1, 13)))

def pair(names, prices, order, left, right):
    prices = pd.Series(prices, index=names, dtype="int64")
    rows = dd.from_pandas(pd.Series(order), npartitions=left)
    got = rows.map(dd.from_pandas(prices, npartitions=right), meta=("price", "int64")).compute(scheduler="synchronous").sum()
    return got.item(), prices.loc[order].sum().item()


drawn, failed, undefined, worst, failures = collections.Counter(), collections.Counter(), 0, 0.0, []
for _ in range(200 * COUNT):
    if drawn.total() == COUNT: break
    family, inputs = draw() or (None, None)
    if family is None: continue
    try:
        a, b = pair(*inputs)
        if (a != a and b != b) or (a == b and abs(a) == math.inf):
            undefined += 1
            continue
        good = math.isfinite(a) and math.isfinite(b) and abs(a - b) <= RTOL * abs(b)
        gap = 0.0 if a == b else abs(a - b) / abs(b) if b and math.isfinite(a) and math.isfinite(b) else math.inf
    except Exception as error:
        a, b, good, gap = f"{type(error).__name__}: {error}"[:120], "no error", False, math.inf
    drawn[family] += 1
    worst = max(worst, gap)
    if not good:
        failed[family] += 1
        failures.append(f"{a} against {b} for {inputs}")
print(f"dask-lookup-partitions: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
