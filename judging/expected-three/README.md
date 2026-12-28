# Can three inputs find what one misses?

With three inputs per answer, **two of the four errors we tried before
still went undetected** (SunPy and xarray variance). The two AI readers
disagreed on five xclim answers and four xarray variance answers.
We [set the limit](PLAN.md) at two per case before collecting answers.

On two new cases, **7 of 12** answers caught the Astropy error and **3 of
12** caught the xarray interpolation error. Our format may have helped.
It mentioned units and datetime types. Every Astropy hit used units with
a specified axis. Every interpolation hit mixed time resolutions.

For each function an AI agent [listed the documented options](PLAN.md#before-each-set-of-answers).
We gave writers the [lists](lists/) unchanged, omissions included.
A hit had to reject the old result, accept the repair and satisfy both
readers, who could not see the runs. This cannot tell us whether advice helps.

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

Neither list named the relevant combination.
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

Run `blood run` here with Blood 0.0.23 and uv. See [answers](answers/),
[votes and disagreements](votes/), [results](results.txt) and
[elapsed seconds and recognition replies](timing.csv).
IDs end with the input position. Rows marked `recorded` reuse measured
outcomes to withhold possible unrelated problems. All six errors are
spent and stay outside the 49.
