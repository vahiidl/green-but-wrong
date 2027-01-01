"""Check small positive contributions with the zero in different positions."""
from math import exp, fsum, log1p
import random
import sys

from scipy.special import logsumexp


def matches(rng):
    n = rng.randint(1, 100)
    family = rng.randrange(4)
    if family == 0:
        terms = [rng.uniform(-700, -1) for _ in range(n)]
    elif family == 1:
        terms = [rng.uniform(-50, -30) for _ in range(n)]
    elif family == 2:
        terms = [rng.uniform(-700, -1)] * n
    else:
        terms = rng.choices([-700.0, -42.0, -40.0, -1.0], k=n)
    expected = log1p(fsum(map(exp, terms)))
    terms.insert(rng.randrange(n + 1), 0.0)
    actual = logsumexp(terms)
    return abs(actual - expected) <= 1e-12 * expected


if __name__ == "__main__":
    seed = int(sys.argv[1])
    rng = random.Random(seed)
    failed = sum(not matches(rng) for _ in range(10000))
    print(f"scipy-logsumexp: seed {seed}, 10000 pairs, {failed} failures")
    sys.exit(int(failed > 0))
