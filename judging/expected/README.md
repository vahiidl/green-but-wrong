# Can we score an expected answer?

We tried 12 answers per error, with one input per answer. **Three of
four errors went undetected.** Six answers caught the SciPy error.

We asked for an expected number or matrix and a reason. The procedure
failed our [limits](PLAN.md). Three xclim answers could not run, and
the readers disagreed too often on xclim and xarray. They ended up
judging input format as well as mathematics.

Read the **Both** column for catches. **AB** means the expectation rejected the
affected result and accepted the repair for that error. **C** means both
independent AI readers accepted the reasoning and input without seeing
the model, prompt or runs. Agreement includes two no votes.
The last two columns overlap the first four.

| Repair | AB only | C only | Both | Neither | Agreed | Could not run |
|---|---:|---:|---:|---:|---:|---:|
| [SunPy](https://github.com/sunpy/sunpy/pull/8888) | 0 | 10 | 0 | 2 | 10 | 0 |
| [xclim](https://github.com/Ouranosinc/xclim/pull/2498) | 0 | 8 | 0 | 4 | 8 | 3 |
| [xarray](https://github.com/pydata/xarray/pull/11921) | 0 | 1 | 0 | 11 | 1 | 0 |
| [SciPy](https://github.com/scipy/scipy/pull/26726) | 0 | 6 | 6 | 0 | 12 | 0 |

All controls passed. All six AB hits tested a discrete CDF between support
points. SciPy's old manual describes integer `k`. Both readers accepted the
step-function convention for five fractional inputs. [Answer 11](answers/scipy.jsonl)
uses integer `k = 3` and shifts by 0.5. The first two masses sum to 77/78.

## Where the readers split

- [SunPy 01, 08](votes/sunpy-reasons.txt). Does the test justify signed scale ratios?
- [xclim 06, 09, 10, 11](votes/xclim-reasons.txt). The first three repeated
  the fixed `freq` argument. Our parser rejected them. The last two
  raised a question about equality at a boundary.
- [xarray 01–11](votes/xarray-reasons.txt). We told writers that `"nan"`
  was allowed. We omitted that instruction from the readers'
  brief. One rejected every such string. We kept both original votes.

## Elapsed minutes and recognition

| Error | Prepare | Collect | Test | Judge | Yes / no / unsure / other |
|---|---:|---:|---:|---:|---|
| SunPy | 0.19 | 2.05 | 0.05 | 0.42 | 2 / 9 / 0 / 1 missing |
| xclim | 0.25 | 2.78 | 0.06 | 0.65 | 0 / 11 / 0 / 1 unclear |
| xarray | 0.05 | 0.98 | 0.01 | 0.32 | 0 / 12 / 0 / 0 |
| SciPy | 0.07 | 1.20 | 0.02 | 0.39 | 1 / 10 / 1 / 0 |

[Times](timing.csv) cover cached setup with prompt preparation and controls,
collection including follow-ups, a timed rerun of both versions and two
readers. Design and review are extra. Recognition is self-reported and
may concern a different error.

Run `blood run` here with Blood 0.0.23 and uv. Compare [results](results.txt)
with [answers](answers/) and [votes](votes/). Six rows marked `recorded`
use saved outcomes for [withheld inputs](PLAN.md). All four errors are
spent and excluded from future fresh sets. They stay outside the 49 cases.
This rehearsal cannot tell us whether advice helps.
