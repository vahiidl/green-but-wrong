# Report and fix: https://github.com/raphaelvallat/pingouin/pull/537
# pingouin affected: 0.6.1 | repaired: 0.7.0
# Wrong value: approximately 0.4938647983247948
# uv run --python 3.12 --with pandas==2.3.3 --with pingouin==0.6.1 --with pytest pytest pingouin-cramer-missing.py
# uv run --python 3.12 --with pandas==2.3.3 --with pingouin==0.7.0 --with pytest pytest pingouin-cramer-missing.py

import pandas as pd
import pingouin as pg
import pytest


def test_cramer_v_uses_complete_pairs():
    """The sample size in Cramér's V counts observations in the contingency table."""
    data = pd.DataFrame({
        "x": [0] * 20 + [1] * 21,
        "y": [0] * 15 + [1] * 5 + [0] * 5 + [1] * 15 + [None],
    })
    _, _, stats = pg.chi2_independence(data, "x", "y", correction=False)
    # The complete pairs make [[15, 5], [5, 15]], with 10 expected per cell.
    # Pearson chi-square = 4 * (5**2 / 10) = 10. Thus V = sqrt(10 / 40)
    # = 0.5, since min(rows - 1, columns - 1) = 1. Counting the missing
    # pair instead gives sqrt(10 / 41), despite it appearing in no cell.
    cramer = stats.loc[stats["test"] == "pearson", "cramer"].item()
    assert cramer == pytest.approx(0.5, rel=1e-12, abs=0)
