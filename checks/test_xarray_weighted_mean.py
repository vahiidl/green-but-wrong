"""Rule: widening the weights' number type must not change the weighted mean."""
from itertools import product

import numpy as np
import pytest
import xarray as xr

from science_rules import Rule, assert_rule


def compute(case):
    dtype, values, weights = case
    data = xr.DataArray(np.array(values), dims="x")
    narrow = xr.DataArray(np.array(weights, dtype=dtype), dims="x")
    wide = narrow.astype("float64")
    return data.weighted(narrow).mean().item(), data.weighted(wide).mean().item()


def explain(case, result, reference):
    dtype, values, weights = case
    return (
        f"  values {list(values)} with weights {list(weights)}\n"
        f"  weights stored as {dtype}: mean = {result}\n"
        f"  same weights stored as float64: mean = {reference}"
    )


RULE = Rule(
    "widen-weights",
    "widening the weights' number type must not change the weighted mean",
    compute,
    explain,
)


def cases(dtype):
    top = 1 if dtype == "bool" else int(np.iinfo(dtype).max)
    for n in (1, 2, 3):
        for weights in product(sorted({0, 1, top}), repeat=n):
            for values in product((1.0, 2.0), repeat=n):
                yield dtype, values, weights


@pytest.mark.parametrize("dtype", ["bool", "uint8", "int8", "uint16", "int16"])
def test_widening_weights_keeps_mean(dtype):
    assert_rule(RULE, cases(dtype))
