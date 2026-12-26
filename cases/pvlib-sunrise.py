# Fix: https://github.com/pvlib/pvlib-python/pull/2820
# pvlib affected: 0.15.2 | repaired: 0.16.0
# Wrong value: sunrise on 2 January 2000 for 1 January at 19:00 UTC−05
# uv run --python 3.12 --with pvlib==0.15.2 --with pandas==2.3.3 --with pytest pytest pvlib-sunrise.py
# uv run --python 3.12 --with pvlib==0.16.0 --with pandas==2.3.3 --with pytest pytest pvlib-sunrise.py

import pandas as pd
from pvlib.solarposition import sun_rise_set_transit_spa


def test_sunrise_local_day():
    # A fixed offset only. Days on which the clock changes are not covered here.
    # 19 + 5 = 24 UTC, but at 40° N, 80° W the date is still January 1.
    for day in ("2000-01-01", "2019-01-01", "2024-12-31"):
        for unit in ("us", "ns"):
            times = pd.date_range(day, periods=24, freq="h", tz="-05:00", unit=unit)
            sunrise = sun_rise_set_transit_spa(times, 40, -80).sunrise
            assert list(sunrise.dt.date) == list(times.date)
