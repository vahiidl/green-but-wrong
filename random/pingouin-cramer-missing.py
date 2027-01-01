"""Compare Cramér's V with the count formula for symmetric binary tables."""
import random
import sys

import pandas as pd
import pingouin as pg


def matches(rng):
    a, b = rng.randint(5, 50), rng.randint(5, 50)
    missing = rng.randint(1, 50)
    rows = [(0, 0), (1, 1)] * a + [(0, 1), (1, 0)] * b + [(1, None)] * missing
    rng.shuffle(rows)
    data = pd.DataFrame(rows, columns=["x", "y"])
    _, _, stats = pg.chi2_independence(data, "x", "y", correction=False)
    actual = stats.set_index("test").at["pearson", "cramer"]
    expected = abs(a - b) / (a + b)
    return abs(actual - expected) <= 1e-12 * expected


if __name__ == "__main__":
    seed = int(sys.argv[1])
    rng = random.Random(seed)
    failed = sum(not matches(rng) for _ in range(10000))
    print(f"pingouin-cramer-missing: seed {seed}, 10000 pairs, {failed} failures")
    sys.exit(int(failed > 0))
