# Fix: https://github.com/NCAR/geocat-comp/pull/880
# GeoCAT-comp affected: PyPI 2026.4.0, tag v2026.04.0, commit 59122e9 | repaired: tag v2026.11.0, commit f862408
# Wrong value: 0.1446695487 kPa/°C at 68 °F
# uv run --python 3.12 --with git+https://github.com/NCAR/geocat-comp.git@59122e919e1f02db0ee7be24e06f3e506cfe8624 --with pytest pytest geocat-vapor-slope.py
# uv run --python 3.12 --with git+https://github.com/NCAR/geocat-comp.git@f86240808af0210273358f1aca0b0ff4f7091fd7 --with pytest pytest geocat-vapor-slope.py

from math import exp, isclose

from geocat.comp import saturation_vapor_pressure_slope


def test_vapor_pressure_derivative():
    # 68 °F = 20 °C. FAO 56 (11) gives 2.33828 kPa.
    # Its slope is 2.33828 × 17.27 × 237.3 / 257.3² ≈ 0.144746 kPa/°C.
    # Allow for rounding 17.27 × 237.3 to an integer in (13).
    for fahrenheit in (68.0, 33.0, 67.55, 100.0):
        c = (fahrenheit - 32) * 5 / 9
        pressure = 0.6108 * exp(17.27 * c / (c + 237.3))
        slope = pressure * 17.27 * 237.3 / (c + 237.3)**2
        assert isclose(saturation_vapor_pressure_slope(fahrenheit), slope, rel_tol=5e-5)
