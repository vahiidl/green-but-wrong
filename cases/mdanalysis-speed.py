# Fix: https://github.com/MDAnalysis/mdanalysis/pull/5053
# MDAnalysis affected: 2.9.0 | repaired: 2.10.0
# Wrong value: 0.001 Å/ps for 1 Å/fs
# uv run --python 3.12 --with MDAnalysis==2.9.0 --with pytest pytest mdanalysis-speed.py
# uv run --python 3.12 --with MDAnalysis==2.10.0 --with pytest pytest mdanalysis-speed.py

from MDAnalysis import units


def test_speed_per_picosecond():
    # 10^-12 / 10^-15 = 1000 fs in a ps, so 1 Å/fs gives 1000 Å/ps.
    assert units.convert(1, "A/fs", "A/ps") == 1000
    for speed in (0.0, 0.125, 2.75):
        assert units.convert(speed, "A/fs", "A/ps") == speed * 1000
