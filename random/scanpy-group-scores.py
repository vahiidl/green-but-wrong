"""Run with the repaired Python, the seed and written or corrected."""
import math
import random
import sys
from itertools import permutations

import numpy as np
import pandas as pd
import scanpy as sc

rng = random.Random(int(sys.argv[1]))
orders = list(permutations("ABC"))
total = 0
for family in ("uniform", "edges", "ties", "near ties"):
    failures = 0
    worst = 0.0
    for _ in range(2500):
        a, b, c = rng.choices(range(2, 13), k=3)
        if family == "edges":
            a, b, c = rng.choices((2, 12), k=3)
        elif family == "ties":
            c = a
        elif family == "near ties":
            a = rng.randint(2, 11)
            c = a + 1
            if rng.randrange(2):
                a, c = c, a
        order = rng.choice(orders)
        labels = list(np.repeat(list("ABC"), [a, b, c]))
        rng.shuffle(labels)
        data = sc.AnnData(np.ones((len(labels), 1)))
        data.obs["group"] = pd.Categorical(labels)
        sc.tl.rank_genes_groups(data, "group", groups=list(order), method="logreg",
                                solver="lbfgs", multi_class="multinomial", penalty=None,
                                fit_intercept=False, tol=1e-10)
        scores = data.uns["rank_genes_groups"]["scores"][0]
        got = float(scores["C"]) - float(scores["A"])
        expected = math.log(c / a)
        if not abs(got - expected) <= 1e-4 * abs(expected):
            if not failures:
                print(a, b, c, order, got, expected)
            failures += 1
        worst = max(worst, abs(got - expected))
    print(f"{family}: {failures} failures in 2500, largest gap {worst}", flush=True)
    total += failures
sys.exit(int(total != 0))
