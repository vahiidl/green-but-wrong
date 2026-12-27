# Can three inputs find what one misses?

We requested three different tests per answer. A hit must reject the old
result, accept the repair and satisfy both blind readers. We [fixed the rules](PLAN.md)
before collection. This cannot tell us whether advice helps.

**First** and **any** count answers out of 12. **Agree** counts identical votes
among runnable inputs. **Open** counts inputs with an *unsettled* vote.
**Split** and **invalid** count answers containing a disagreement or
unusable input respectively. Either count above two fails that group.

## Untouched errors

**Passed the limits.** Only this pair tests the revision.

| Repair | First | Any | Agree | Open | Split | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| [Astropy](https://github.com/astropy/astropy/pull/20913) | 1 | 7 | 33/33 | 0 | 0 | 1 |
| [xarray interpolation](https://github.com/pydata/xarray/pull/11947) | 2 | 3 | 36/36 | 7 | 0 | 0 |

Neither neutral list named the relevant combination. The shared format
mentioned physical units and datetime types. Every Astropy hit used units
with a specified axis. Every interpolation hit mixed time resolutions.
Both readers left seven nearest-neighbour ties unsettled.

## Development errors

We [used these four](../expected/README.md) to revise the method.

| Repair | First | Any | Agree | Open | Split | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| [SunPy](https://github.com/sunpy/sunpy/pull/8888) | 0 | 0 | 33/33 | 0 | 0 | 1 |
| [xclim](https://github.com/Ouranosinc/xclim/pull/2498) | 0 | 2 | 20/27 | 7 | 5 | 3 |
| [xarray variance](https://github.com/pydata/xarray/pull/11921) | 0 | 0 | 29/33 | 4 | 4 | 1 |
| [SciPy](https://github.com/scipy/scipy/pull/26726) | 5 | 10 | 34/36 | 3 | 2 | 0 |

**Failed the limits.** Three xclim answers failed the format check.
Only one of the three is public. It wrapped JSON in Markdown.
Readers split on temperature ties and negative weights.
The lists omitted radial coordinates, mixed units, complex data and
fractional quantiles. SciPy listed a location shift. Readers accepted
fractional arguments by convention despite the integer wording.

## Check the records

Run `blood run` here with Blood 0.0.23 and uv. See [lists](lists/), [answers](answers/),
[votes and disagreements](votes/), [results](results.txt) and
[elapsed seconds and recognition replies](timing.csv).
IDs end with the input position. Rows marked `recorded` reuse measured
outcomes to withhold possible unrelated problems. All six errors are
spent and stay outside the 49.
