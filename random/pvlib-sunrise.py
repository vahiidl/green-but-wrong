"""Run with the repaired environment and arguments 20261226 written."""
import random
import sys

import pandas as pd
from pvlib.solarposition import sun_rise_set_transit_spa

rng = random.Random(int(sys.argv[1]))
hours = pd.date_range("2000-01-01", "2026-01-01", freq="h", inclusive="left", tz="-05:00")
failures = 0
for unit in ("us", "ns"):
    times = hours.take(rng.sample(range(len(hours)), 5000)).as_unit(unit)
    sunrise = sun_rise_set_transit_spa(times, 40, -80).sunrise
    bad = sum(sunrise.dt.date != times.date)
    print(unit, len(times), bad)
    failures += bad
sys.exit(bool(failures))
