# One second into a time series

Asked for the reading after 1,000 milliseconds, xarray 2026.9.0 silently
gave **2,010 instead of 12**.

We chose this [reported error](https://github.com/pydata/xarray/issues/11946)
because anyone who has plotted a straight line can check the answer.
Even the wrong reading lies between the two samples. A range check would pass.

This is a worked example outside the 51 cases. We already used this repair in
[an earlier trial](../expected-three/README.md#untouched-errors). It cannot
serve as a fresh error again.

## What to hand out

Give each participant **only the [sheet](sheet.md)**. Give judges the
[promise](promise.md) and each proposed test without its author or run
results. Send copies of the texts so readers cannot see the solution
in this folder. These are practice materials. They differ from the earlier
trial prompts and have not been tried with people.

**A limit on hiding the answer.** A judge needs to know when a target
can be represented exactly. Mentioning precision can itself suggest
the error. The first promise even included the repair and the worked
input. We moved both to the [evidence](evidence.md).

We asked two fresh AI readers to guess the hidden mistake from the
three-test sheet alone. GPT-6.3-Astra guessed an assumption of equal
spacing because the old check used daily readings. Claude Opus 5.6
guessed mixed time units because the sheet asked separately for sample
and target array types. We combined those requests once. The sheet
still names `datetime64`. Two guesses tell us little, and we have
not tested the revised wording.

## Check the number

Two readings rise from 10 to 4,010 in 2,000 seconds. Two AI agents received
the same times and readings separately. We asked one for a rate in seconds
and one for a weighted average in milliseconds. [Both calculations](evidence.md)
give **12**. They share the same straight-line assumption.

Read the [standalone test](interpolation.py). From the repository root,
run this with Bash, GNU `timeout` and [uv](https://docs.astral.sh/uv/).

```bash
./check-case judging/worked/interpolation.py
```

On [macOS or Windows (PowerShell 7)](../../cases/versions.md#python-on-macos-and-windows),
copy just that file to an empty folder and run both `uv run` lines without the leading `#`. We checked
the source was stored in seconds and varied only the target representation.

| Target since midnight on 1 January 1970 | Expected | xarray 2026.9.0 | xarray 2026.12.0 |
| --- | ---: | ---: | ---: |
| 1 second (control) | 12 | 12 | 12 |
| 1,000 milliseconds | 12 | 2,010 | 12 |

Treating the count 1,000 as seconds gives 10 + 2 × 1,000 = 2,010.
The [repair](https://github.com/pydata/xarray/pull/11947)
uses one time unit for both coordinates.

## Why the old check passed

The closest [datetime check](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/tests/test_interp.py#L690-L721)
did compare the readings, including 0.5 and 1.5 at consecutive noons.
Its source times were already in nanoseconds. None of its targets used
a finer unit. The [new test](https://github.com/pydata/xarray/blob/v2026.12.0/xarray/tests/test_interp.py#L897-L911)
crosses four source units with four target units.

We ran the old parametrized test unchanged with just its imports on both
releases. Five examples passed on each. A separate scalar string example
in that test failed as expected on both. The full old module imports a
test helper missing in the newer release.

## What the work took

From choosing this known repair to the first write-up took 5.88 minutes
by the clock, including waiting and a session interruption. We timed
these steps separately to the nearest second. They overlap and exclude
handoffs, so do not add them up. We published durations without the timestamps.

| Step | Minutes |
| --- | ---: |
| Choose, check sources, try both versions and prepare the two assignments | 1.03 |
| Calculate by rate and by weights, in parallel | 0.23 and 0.13 |
| Check the old test and retry with its imports alone | 2.10 |
| Draft the promise and prepare the review | 0.37 |
| Review the promise, sources and arithmetic independently | 0.50 |
| Write and run the test during that review | 0.23 |
| Revise once and rerun with time unit checks | 0.43 |
| Write the participant sheet | 0.28 |
| Write up the example and checklist | 0.38 |

The AI reviewer accepted the arithmetic but questioned the wording about
equal offsets and what the old documentation established. We clarified
both and separated the calculations from the measured results. These
times exclude finding the original report, repository checks and publication.
We have no timing for a person.

## Make the next one

A person reviewing a proposed case should do these checks in order.

1. Open the report, repair and release history. Check that the input was
   allowed and the old answer was wrong under the definition. Record what
   only the later documentation says. Leave unresolved claims open.
2. Check the calculation independently before seeing the outputs. Compare
   assumptions as well as numbers.
3. Read the closest old test and run it. Identify exactly what it missed.
4. Read the standalone commands. Reproduce the assertion failure and its
   value, then the pass. Check a neighbouring input passes on both.
5. Read the participant sheet alone for missing details or hints. Keep
   solutions, versions and links separate. Check for previous use before
   calling any error fresh.
