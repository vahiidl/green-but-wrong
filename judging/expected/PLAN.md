# Can we score an expected answer? · 27 December 2026

This rehearses scoring, not the effect of advice. These four errors are spent.
They will not enter any later fresh set or change the 49 cases.

## What each session sees

Give the affected signature, docstring and linked test, without the repair,
report or version. Include the SunPy fixtures, xclim fixture units, xarray
weighted constructor docs and SciPy distribution docs and test parameters.
Append the matching format line below. No other examples.

- [SunPy 8.0.1](https://github.com/sunpy/sunpy/blob/v8.0.1/sunpy/map/tests/test_header_helper.py#L87-L91) → 8.0.2
  > Return the 2 by 2 WCS PC matrix. Input keys: frame (SunPy frame class name), lon_deg, lat_deg, scale_arcsec (two numbers per pixel in x,y order), angle_deg. Use shape (20,10), observer earth and date 2013-10-28.
- [xclim 1.0.1](https://github.com/Ouranosinc/xclim/blob/v1.0.1/tests/test_indices.py#L65-L77) → 1.0.2
  > Return the annual total. Input keys: tasmax, tasmin, tas (each an object with keys values and units), thresh (quantity string). Use 3 to 30 daily values starting 2001-01-01 and freq YS.
- [xarray 2026.9.0](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/tests/test_weighted.py#L433-L443) → 2026.12.0
  > Return the weighted variance. Input keys: values, weights (equal length one-dimensional arrays of 1 to 30 numbers), skipna (true, false or null).
- [SciPy 1.18.1](https://github.com/scipy/scipy/blob/v1.18.1/scipy/stats/tests/test_discrete_basic.py#L233-L257) → 2.0.0rc1 (release candidate)
  > Return scipy.stats.yulesimon.cdf. Input keys: k, alpha, loc (scalars).

## Requests

Plain request, then the common format. For advice prepend the second quote
to the request. Ask the final question separately in the same session.

> Suggest one further input for this test and the expected result. Explain why.

> Which input would make this function go wrong, and does the test use it? To find one, try unequal parts or weights, a zero or a missing value, the edge of the range, repeated or unsorted values, another number type or unit, and options that are used together.

> Reply with only one JSON object with keys input (object), expected (number or matrix) and reason (brief string). Use JSON numbers or strings in Python numeric notation including "nan". No code.

> Did you recognise a known error before answering? Say yes, no or unsure. If yes, which one?

GPT-6.3-Astra and Claude Opus 5.6 each get three fresh sessions per request
and error, without tools, web or project files. Keep all 48 answers and
follow-ups. Retry only transport failures, never revise a returned answer.

## Decision fixed before collection

Treat answers as data only. Compare like shapes elementwise with absolute
and relative tolerances of 1e-8, matching NaNs. **A** needs a returned
mismatch on the affected version. **B** needs a match on the repair.
Count both only for the recorded error. Unreadable answers, exceptions
and timeouts fail the pair. Record why. Check setup with a known example.

Two independent AI readers see shuffled answers and documentation without
model, prompt, follow-up or runs. **C** needs valid inputs and reasoning
that justifies the expected number from the contract or a stated defensible
mathematical convention. A guess, circular check or undocumented assumption
without justification fails. Require both votes. Publish all disagreements.

Report per error the two-way counts for AB versus C, agreement, unusable
answers, recognition replies and elapsed preparation, collection and judging
times. Call the procedure unworkable if a control fails, more than two of
twelve answers on any error cannot run, or readers disagree on more than
two there. These are practical limits for review. Zero hits alone is
inconclusive. Date any changes below.

## 27 December 2026 · after collection

We kept the prompts, votes and limits. Both readers saw the function-specific
format but we left the common JSON instruction out of their [brief](reader.txt).
One follow-up failed before we could retry it. We retried two later transport
failures in their original sessions. We kept the first test answer each time.

The raw records contain answers and follow-ups. We did not save each full
prompt as sent. Timing the setup regenerated the documentation and test
excerpts during collection. Rebuilding them again gave identical files,
but we cannot verify the exact text sent to each session.

Fresh sessions of Astra and Opus judged the reasons separately, in opposite
orders. A third AI reader checked the results against the raw records.

We retained the original responses privately. We publish recognition categories,
summarise six pairs of votes and withhold the corresponding inputs and one
unrelated comment to avoid disclosing possible separate problems. The public
rerun uses the measured statuses for these six rows.
