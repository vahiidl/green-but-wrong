# Fix: https://github.com/scverse/scanpy/pull/2589
# Scanpy affected: 1.9.3 | repaired: 1.9.4
# Wrong value: -1.3863 instead of +1.3863
# uv run --python 3.11 --exclude-newer 2023-10-01 --with scanpy==1.9.3,scikit-learn==1.3.0,pytest pytest scanpy-group-scores.py
# uv run --python 3.11 --exclude-newer 2023-10-01 --with scanpy==1.9.4,scikit-learn==1.3.0,pytest pytest scanpy-group-scores.py

from math import log
import numpy as np
import pandas as pd
import pytest
import scanpy as sc


def test_scores_follow_their_groups():
    # Reordering groups put correctly fitted scores and top features under the wrong names.
    # With one constant feature the fitted fractions are the group frequencies.
    # For counts 2, 4, 8 the C-to-A odds are (8/14)/(2/14) = 4, giving ln(4).
    for counts, order in [((2, 4, 8), "CBA"), ((8, 3, 5), "BCA"), ((3, 2, 6), "ABC")]:
        data = sc.AnnData(np.ones((sum(counts), 1)))
        data.obs["group"] = pd.Categorical(np.repeat(list("ABC"), counts))
        sc.tl.rank_genes_groups(data, "group", groups=list(order), method="logreg",
                                solver="lbfgs", multi_class="multinomial", penalty=None,
                                fit_intercept=False, tol=1e-10)
        scores = data.uns["rank_genes_groups"]["scores"][0]
        gap = float(scores["C"]) - float(scores["A"])
        expected = log(counts[2] / counts[0])
        # Allow for solver convergence and single precision score storage.
        assert gap == pytest.approx(expected, rel=1e-4)
