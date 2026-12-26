"""Run with the repaired environment and arguments 20261226 written."""
import math
import random
import sys

from MDAnalysis import units

rng = random.Random(int(sys.argv[1]))
limit = sys.float_info.max / 1000
while not math.isfinite(limit * 1000):
    limit = math.nextafter(limit, 0)
families = {
    "integer": lambda: float(rng.randrange(10001)),
    "decimal": lambda: rng.randrange(100001) / 100,
    "ordinary": lambda: rng.uniform(0, 100),
    "exponent": lambda: math.ldexp(rng.uniform(1, 2), rng.randint(-1074, 1014)),
    "boundary": lambda: rng.choice([0., 5e-324, sys.float_info.min, limit]),
}
failures = 0
for name, draw in families.items():
    count = bad = 0
    while count < 2000:
        speed = draw()
        if speed > limit:
            continue
        bad += units.convert(speed, "A/fs", "A/ps") != speed * 1000
        count += 1
    print(name, count, bad)
    failures += bad
sys.exit(bool(failures))
