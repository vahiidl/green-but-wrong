"""Check every allowed length, then sample the same range with a fixed seed."""
from math import comb, fsum, isfinite, log2
import random
import sys

from rdkit import Chem
from rdkit.Chem.GraphDescriptors import AvgIpc

rng = random.Random(int(sys.argv[1]))
bits = 0.001 if sys.argv[2:] == ["written"] else 1e-8
for family, lengths in [
    ("all", range(2, 121)),
    ("uniform", [rng.randint(2, 120) for _ in range(10000)]),
]:
    bad = 0
    worst = 0
    for n in lengths:
        counts = [comb(n - k, k) for k in range(n // 2 + 1)]
        total = sum(counts)
        expected = -fsum((c / total) * log2(c / total) for c in counts)
        gap = abs(AvgIpc(Chem.MolFromSmiles("C" * n)) - expected)
        if family == "all" and n == 80: print("80 atoms, gap in bits", gap)
        bad += not isfinite(gap) or gap > bits
        worst = max(worst, gap)
    print(family, len(lengths), bad, worst)
    if bad:
        sys.exit(1)
