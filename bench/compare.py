from math import isfinite, isnan


def close(actual, reference, rtol=0):
    a, b = float(actual), float(reference)
    if isfinite(a) and isfinite(b):
        return abs(a - b) <= 1e-12 + rtol * abs(b)
    return a == b or (isnan(a) and isnan(b))
