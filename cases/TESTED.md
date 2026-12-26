# Standalone test results

Each affected version failed the worked example. Each repaired version passed the example and the other inputs. The numbers below are for the worked example. Commit IDs are shortened here. The test headers give the full IDs and a command for a repaired version.

| Case | Affected | Wrong value | Repaired | Result | Date |
|---|---|---:|---|---|---|
| [1-xarray-weighted-mean](1-xarray-weighted-mean.py) | 6a18b1d02329 | 512 | f12ea29d55a6 | Pass (1.9922178988326849) | 2026-12-26 |
| [2-pandas-rolling-variance](2-pandas-rolling-variance.py) | 2.3.3 | 0.3294270831781129 | 3.0.0 | Pass (0.3333333333333333) | 2026-12-26 |
| [pandas-duration-median](pandas-duration-median.py) | 2.3.3 | 1 s | 3.0.0 | Pass (5 s) | 2026-12-26 |
| [pandas-quantile-bins](pandas-quantile-bins.py) | 2.3.3 | 1 | 3.0.0 | Pass (2) | 2026-12-26 |
| [pandas-rolling-sem](pandas-rolling-sem.py) | 2.3.3 | 0.7071067811865476 | 3.0.0 | Pass (0.5) | 2026-12-26 |
