"""How far do the bounds of one range decide the result? Prints CSV.

uv run --python 3.12 --with pandas==2.3.3 --with numpy==2.2.6 --with hypothesis==6.179.0 bench/bounds.py 10
"""
import sys

from compare import close


def agrees(actual, reference):
    return close(actual, reference, 1e-3)


def search(index):
    @settings(deadline=None, database=None)
    @seed(index)
    @given(number, st.lists(number, min_size=2, max_size=20).filter(lambda w: len(set(w)) >= 2))
    def rule(earlier, window):
        actual = pd.Series([earlier] + window).rolling(len(window)).var().iloc[-1]
        assert agrees(actual, pd.Series(window).rolling(len(window)).var().iloc[-1])

    rule()


if __name__ == "__main__":
    import pandas as pd
    from hypothesis import given, seed, settings, strategies as st

    bound = float(sys.argv[1])
    number = st.floats(-bound, bound)
    for index in range(20, 40):
        try:
            search(index)
            found = "no"
        except AssertionError:
            found = "yes"
        print(f"{bound:g},{index},{found}", flush=True)
