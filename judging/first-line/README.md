# Does the first question help?

**No difference shown for either change.** Asking which input would make
the function go wrong found two fewer cases with GPT-6.3-Astra and the
same number with Claude Opus 5.6. The [plan](PLAN.md) required two more
with each. Adding the hint took the combined count from 13 to 14. It
needed to reach 15. Leave the checklist unchanged.

Each cell counts cases where a suggested input exposed the recorded
error. The last two columns drop a case for that model across all three
requests if it recognised the error in any answer.

| Model | Request | Any of three | First only | Any, unrecognised | First, unrecognised |
|---|---|---:|---:|---:|---:|
| GPT-6.3-Astra | 1. Inputs | 7/12 | 4/12 | 3/7 | 1/7 |
| | 2. Add question | 5/12 | 3/12 | 0/7 | 0/7 |
| | 3. Add hint | 4/12 | 3/12 | 0/7 | 0/7 |
| Claude Opus 5.6 | 1. Inputs | 8/12 | 6/12 | 1/4 | 0/4 |
| | 2. Add question | 8/12 | 6/12 | 2/4 | 1/4 |
| | 3. Add hint | 10/12 | 8/12 | 3/4 | 3/4 |

We drew 12 of 14 eligible Python cases. All 72 [answers](answers/) were
readable on the first attempt. Of 216 [pieces](scores.csv), 20 failed to
run on at least one release, 123 stayed within tolerance and 64 exposed
the recorded error. [Nine other differences](differences.csv) came from
the xarray numerator (5), unset ERFA fields (3) and clipping adjusted
p-values at one (1).

Twelve cases can show only a large effect. Models stand in for people.
We wrote the hint after seeing these cases, which may favour it here.
The models may have seen the fixes in training.

[Inputs and reproduction](sources.md) · [Recognition decisions](recognised.csv)
