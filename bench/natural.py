import math

import numpy as np
from hypothesis import strategies as st


def text(value):
    """Python source for a value, also for non-finite floats and lists."""
    if isinstance(value, list):
        return "[" + ", ".join(text(v) for v in value) + "]"
    if isinstance(value, float) and not math.isfinite(value):
        return f"float('{value}')"
    return repr(value)


def render(lists=(), **values):
    """Inputs as text; n is the length of the first list, else 1, unless given."""
    values.setdefault("n", len(values[lists[0]]) if lists else 1)
    return {k: v if k in ("group", "unit") else text(v) for k, v in values.items()}


def block(lists=(), **inputs):
    """Strategy for a block whose inputs are independent."""
    return st.fixed_dictionaries(inputs).map(lambda values: render(lists, **values))


def ints(low, high, min_size, max_size):
    return st.lists(st.integers(low, high), min_size=min_size, max_size=max_size)


@st.composite
def weighted_mean(draw):
    kind = draw(st.sampled_from(["bool", "uint8", "int8", "uint16", "int16"]))
    top = 1 if kind == "bool" else int(np.iinfo(kind).max)
    weights = draw(ints(0, top, 1, 50).filter(any))
    size = len(weights)
    values = draw(st.lists(st.integers(-1000, 1000).map(float), min_size=size, max_size=size))
    return render(["values"], group=kind, values=values, weights=weights)


@st.composite
def polar_angle(draw):
    radius = draw(st.floats(1e-6, 1e9))
    height = draw(st.floats(0, 1e8 * radius, exclude_min=True))
    return render(radius=radius, height=height)


@st.composite
def cumulative_product(draw):
    factors = draw(st.lists(st.floats(0, 64, exclude_min=True), min_size=1, max_size=10))
    chunk = draw(st.integers(1, len(factors)))
    return render(["factors"], factors=factors, chunk=chunk)


@st.composite
def integer_minimum(draw):
    low, high = int(np.iinfo(np.int64).min), int(np.iinfo(np.int64).max)
    values = draw(ints(low, high, 1, 20))
    offset = draw(st.integers(max(low, low - min(values)), min(high, high - max(values))))
    return render(["values"], values=values, offset=offset)


# Largest round magnitude whose squares can still be summed in float64.
squarable = st.floats(-1e150, 1e150)

NATURAL = {
    # Weights span each type's nonnegative range; whole-number values keep float64 sums exact; total weight must be positive.
    "1-xarray-weighted-mean": weighted_mean(),
    # Scope only asks for finite values, so any float whose square is finite; windows of 2 to 20 with two distinct values.
    "2-pandas-rolling-variance": block(
        ["window"],
        earlier=squarable,
        window=st.lists(squarable, min_size=2, max_size=20).filter(lambda w: len(set(w)) >= 2),
    ),
    # x has four rows, so four responses of ordinary size and four row counts from 1 to 10.
    "3-sklearn-bayesian-ridge": block(
        ["y"],
        y=st.lists(st.floats(-1000, 1000), min_size=4, max_size=4),
        weights=ints(1, 10, 4, 4),
    ),
    # Signed integer errors as in the tolerance reason; any nonempty length, so odd and even counts both occur.
    "4-sklearn-median-error": block(["errors"], errors=ints(-1000, 1000, 1, 50)),
    # Zero tolerance needs exact binary fractions: multiples of 1/256 in [0, 1], and of 1/16 for either sign of slope and offset.
    "astropy-linear-clip": block(
        slope=st.integers(-64, 64).map(lambda k: k / 16),
        offset=st.integers(-32, 32).map(lambda k: k / 16),
        pixel=st.integers(0, 256).map(lambda k: k / 256),
    ),
    # A maximum needs no arithmetic, so all floats; scope asks only for one finite visible pixel, and the hidden one is free.
    "astropy-masked-limit": block(
        ["pixels"],
        pixels=st.lists(st.floats(), min_size=1, max_size=20).filter(lambda p: any(map(math.isfinite, p))),
        hidden=st.floats(),
    ),
    # Radii from a micrometre to a million kilometres; height is positive and at most 1e8 radii, as the scope says.
    "astropy-polar-angle": polar_angle(),
    # The three units named in the block; a refraction coefficient is a small nonnegative angle, at most 0.01 rad.
    "astropy-refraction-units": block(unit=st.sampled_from(["rad", "deg", "arcsec"]), a=st.floats(0, 0.01)),
    # Positive floats, fractions included as they are truncated; ten factors up to 64 give at most 2**60, within int64.
    "dask-cumulative-product": cumulative_product(),
    # Product IDs are the three in the price list, which can be cut into one to three partitions.
    "dask-lookup-partitions": block(["order"], order=ints(0, 2, 1, 20), parts=st.integers(1, 3)),
    # Any positive transform length up to 64, since the tolerance is meant for short transforms.
    "numpy-repeated-axis": block(n=st.integers(1, 64), length=st.integers(1, 64)),
    # Counts from 0 to 100 keep the repeated sample small; the appended 1 already makes the total positive.
    "numpy-zero-weight": block(["weights"], weights=ints(0, 100, 0, 20)),
    # Whole-second durations up to one year, with at least one observed and up to ten missing.
    "pandas-duration-median": block(
        ["seconds"], seconds=ints(0, 365 * 24 * 3600, 1, 20), missing=st.integers(0, 10)
    ),
    # Increasing values need a positive step, over twelve decades; n is drawn here because the scope needs at least two bins.
    "pandas-quantile-bins": block(n=st.integers(2, 50), step=st.floats(1e-6, 1e6)),
    # Small integers as in the tolerance reason, in short windows of at least two.
    "pandas-rolling-sem": block(["values"], values=ints(-1000, 1000, 2, 20)),
    # The whole int64 range, with an int64 offset limited so that every shifted value is in range.
    "scipy-integer-minimum": integer_minimum(),
    # Heavy-tailed to near-normal df, moderate shift of either sign, probabilities short of the extreme tails.
    "scipy-noncentral-t": block(
        df=st.floats(0.1, 1000), shift=st.floats(-30, 30), probability=st.floats(1e-6, 1 - 1e-6)
    ),
    # Zero tolerance relies on powers of two, so draw the exponents, from about 1e-6 to 1e6.
    "scipy-tukey-support": block(
        shape=st.integers(-20, 20).map(lambda k: 2.0**k), scale=st.integers(-20, 20).map(lambda k: 2.0**k)
    ),
    # Four features, one per joint outcome; positive weights and scale over twelve decades, a sum of positives is well conditioned.
    "scipy-yule-weights": block(
        ["weights"], weights=st.lists(st.floats(1e-6, 1e6), min_size=4, max_size=4), scale=st.floats(1e-6, 1e6)
    ),
    # The single fold validates two rows; integers keep the sums of squares exact and the weights are positive.
    "sklearn-grid-score": block(["y"], y=ints(-1000, 1000, 2, 2), w=ints(1, 100, 2, 2)),
    # x has four rows; integer targets and shifts of ordinary size and either sign suit the small solve.
    "sklearn-ridge-scale": block(["y"], y=ints(-1000, 1000, 4, 4), shift=st.integers(-1000, 1000)),
    # Any counts out of 100 unless both are 0 or 100 (zero standard error); a margin on proportions lies in (0, 1).
    "statsmodels-equivalence": block(
        ["counts"],
        counts=ints(0, 100, 2, 2).filter(lambda c: any(0 < k < 100 for k in c)),
        margin=st.floats(0, 1, exclude_min=True, exclude_max=True),
    ),
    # Valid p-values are all floats in [0, 1], ends included, for a family of 1 to 20 hypotheses.
    "statsmodels-fdr-order": block(["p"], p=st.lists(st.floats(0, 1), min_size=1, max_size=20)),
}


if __name__ == "__main__":
    import re
    from pathlib import Path

    from hypothesis import given, settings

    source = Path(__file__).with_name("rules.txt").read_text()
    parts = re.split(r"^=== (.+)\n", source, flags=re.M)[1:]
    blocks = dict(zip(parts[::2], parts[1::2]))
    assert blocks.keys() == NATURAL.keys(), blocks.keys() ^ NATURAL.keys()

    for name, body in blocks.items():
        expressions = re.findall(r"^(?:result|reference): (.+)$", body, flags=re.M)
        assert len(expressions) == 2, name
        seen = []

        @settings(max_examples=50, database=None, deadline=None)
        @given(NATURAL[name])
        def check(example):
            seen.append(example)
            assert all(isinstance(v, str) for v in example.values())
            for expression in expressions:
                for key, value in example.items():
                    expression = expression.replace("{" + key + "}", value)
                assert not re.search(r"\{\w+\}", expression), expression
                compile(expression, name, "eval")

        check()
        print(f"{name}: {len(seen)} examples")
        for example in seen[10::20]:
            print("   ", str(example)[:260])
