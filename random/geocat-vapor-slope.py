"""Run with the repaired environment and arguments 20261226 written."""
import math
import random
import sys

from geocat.comp import saturation_vapor_pressure_slope

rng = random.Random(int(sys.argv[1]))
families = {
    "integer": lambda: float(rng.randint(33, 100)),
    "decimal": lambda: rng.randint(3201, 10000) / 100,
    "ordinary": lambda: 100 - 68 * rng.random(),
    "near freezing": lambda: 32 + 2.0**rng.uniform(-47, 0),
    "boundary": lambda: rng.choice([math.nextafter(32., 33.), 100.]),
}
failures = 0
for name, draw in families.items():
    bad = 0
    for _ in range(2000):
        f = draw()
        c = (f - 32) * 5 / 9
        pressure = 0.6108 * math.exp(17.27 * c / (c + 237.3))
        slope = pressure * 17.27 * 237.3 / (c + 237.3)**2
        if not abs(saturation_vapor_pressure_slope(f) - slope) <= 5e-5 * slope:
            bad += 1
    print(name, 2000, bad)
    failures += bad
sys.exit(bool(failures))
