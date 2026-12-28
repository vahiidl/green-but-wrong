# Random inputs for cases/sklearn-grid-score.case. See METHOD.md. Arguments: seed, then written or corrected.
# One validation fold of any size, any finite targets and positive weights, a constant zero prediction.
# Corrected: also integer targets of every width whose squares fit, and integer weights.
# Corrected: nonzero squares, weights and their products between 1e-290 and 1e290.
import collections, math, sys, warnings
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import GridSearchCV
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 1e-12

def reals(n):
    """The family name and n finite float64 values."""
    family = str(rng.choice(["small integers", "decimals", "ordinary", "offset", "whole range", "boundary"]))
    if family == "small integers": x = rng.integers(-10, 11, n).astype(float)
    if family == "decimals": x = rng.integers(-10000, 10001, n) / 100
    if family == "ordinary": x = rng.normal(size=n) * 10 ** rng.uniform(-3, 3)
    if family == "offset": x = rng.choice([-1, 1]) * 10 ** rng.uniform(0, 15) + rng.normal(size=n)
    if family == "whole range":
        shared = rng.random() < 0.5
        x = rng.choice([-1, 1], n) * rng.uniform(1, 2, n) * 2.0 ** rng.integers(-1022, 1024, 1 if shared else n)
    if family == "boundary":
        x = rng.choice([0.0, 1.0, -1.0, 5e-324, 2.0**-1022, sys.float_info.max, -sys.float_info.max], n)
        if rng.random() < 0.3: x = np.full(n, x[0])
    return family, x


def positives(n):
    """The family name and n positive finite float64 values."""
    family = str(rng.choice(["small integers", "decimals", "ordinary", "whole range", "boundary"]))
    if family == "small integers": x = rng.integers(1, 11, n).astype(float)
    if family == "decimals": x = rng.integers(1, 1001, n) / 100
    if family == "ordinary": x = 10 ** rng.uniform(-3, 3, n)
    if family == "whole range":
        shared = rng.random() < 0.5
        x = rng.uniform(1, 2, n) * 2.0 ** rng.integers(-1022, 1024, 1 if shared else n)
    if family == "boundary": x = rng.choice([5e-324, 2.0**-1022, 1.0, sys.float_info.max], n)
    return family, x


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n, train = length(1, 60), length(1, 5)
    family, y = reals(n)
    other, w = positives(n)
    kind, weight_kind = "float64", "float64"
    if corrected and rng.random() < 0.5:
        kind = family = str(rng.choice(["int8", "uint8", "int16", "int32", "int64", "int64"]))
        top = math.isqrt(np.iinfo(kind).max)
        y = rng.choice([top, 0], n) if rng.random() < 0.1 else rng.integers(0 if kind == "uint8" else -top, top, n, endpoint=True)
    if corrected and rng.random() < 0.3:
        weight_kind = other = str(rng.choice(["uint8", "int64"]))
        w = rng.integers(1, 200 if weight_kind == "uint8" or rng.random() < 0.5 else 2**62 // len(y), len(y), endpoint=True)
    if corrected:
        squares = y.astype(float) ** 2
        sizes = np.concatenate([w, squares[y != 0], (squares * w)[y != 0]])
        if not (1e-290 < sizes.min() and sizes.max() < 1e290): return None
    return f"targets {family}, weights {other}", (train, y.tolist(), kind, w.tolist(), weight_kind)

def pair(train, y, kind, w, weight_kind):
    n, y, w = len(y), np.array(y, dtype=kind), np.array(w, dtype=weight_kind)
    fold = (np.arange(train), np.arange(train, train + n))
    search = GridSearchCV(DummyRegressor(strategy="constant", constant=0), {}, cv=[fold], scoring="neg_mean_squared_error", refit=False)
    search.fit(np.zeros((train + n, 1)), np.concatenate([np.zeros(train, y.dtype), y]), sample_weight=np.concatenate([np.ones(train, w.dtype), w]))
    return float(-search.best_score_), float(np.average(np.square(y), weights=w))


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
print(f"sklearn-grid-score: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
