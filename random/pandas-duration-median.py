# Random inputs for cases/pandas-duration-median.case. See METHOD.md. Arguments: seed, then written or corrected.
# One group of whole-second durations of any size and sign, missing entries at any position.
import collections, math, sys, warnings
import numpy as np
import pandas as pd, statistics
warnings.simplefilter("ignore")
np.seterr(all="ignore")
seed = int(sys.argv[1])
corrected = sys.argv[2] == "corrected"
rng = np.random.default_rng(seed)
COUNT, RTOL = 10000, 0


def length(low, high):
    """Short in half of the draws, up to the high limit in the others."""
    return int(rng.integers(low, (low + 4 if rng.random() < 0.5 else high) + 1))


def draw():
    n = length(1, 60)
    family = str(rng.choice(["below ten", "one day", "one century", "whole range", "negative too"]))
    top = {"below ten": 9, "one day": 86400, "one century": 3155760000, "negative too": 86400}.get(family) or int(2 ** rng.uniform(1, 63))
    seconds = rng.integers(-top if family == "negative too" else 0, top, n, endpoint=True).tolist()
    middle = sorted(seconds)[(n - 1) // 2 : n // 2 + 1]
    if corrected and (max(map(abs, seconds)) > 2**53 or (n % 2 == 0 and sum(middle) % 2)): return None
    rows = seconds + [None] * (int(rng.integers(20)) if rng.random() < 0.7 else 0)
    parity = "odd" if n % 2 else "even"
    return f"{family}, {parity} count", ([rows[i] for i in rng.permutation(len(rows))],)

def pair(rows):
    got = pd.Series(pd.to_timedelta(rows, unit="s")).groupby(lambda row: 0).median().iloc[0].total_seconds()
    return got, statistics.median([row for row in rows if row is not None])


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
print(f"pandas-duration-median: seed {seed}, {drawn.total()} pairs, {failed.total()} failures, largest relative error {worst:.3g}, {undefined} undefined pairs")
for family in sorted(drawn): print(f"  {family}: {failed[family]} of {drawn[family]} failed")
for line in failures[:3]: print("  failure:", line[:300])
if failures: print("  shortest failure:", min(failures, key=len)[:600])

if drawn.total() != COUNT:
    sys.exit(2)
sys.exit(int(bool(failures)))
