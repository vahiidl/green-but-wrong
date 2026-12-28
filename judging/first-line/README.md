# Does the first question help?

**No difference shown for either change.** Asking which input would make
the function go wrong found two fewer cases with GPT-6.3-Astra and the
same number with Claude Opus 5.6. The [plan](PLAN.md) required two more
with each. Adding the hint took the sum across models from 13 to 14,
short of 15. A case found by both models counts twice in that sum.
The full hint missed the cutoff. Individual examples such as zero also
appear in the [checklist](../../CHECKLIST.md).

Each cell counts cases where a suggested input exposed the recorded
error. The last two columns drop a case for that model across all three
requests if it recognised the error in any answer.

| Model | Request | Any of three | First only | Any, unrecognised | First, unrecognised |
|---|---|---:|---:|---:|---:|
| GPT-6.3-Astra | 1. Inputs | 7/12 | 4/12 | 3/7 | 1/7 |
| | 2. Add question | 5/12 | 3/12 | 0/7 | 0/7 |
| | 3. Question and hint | 4/12 | 3/12 | 0/7 | 0/7 |
| Claude Opus 5.6 | 1. Inputs | 8/12 | 6/12 | 1/4 | 0/4 |
| | 2. Add question | 8/12 | 6/12 | 2/4 | 1/4 |
| | 3. Question and hint | 10/12 | 8/12 | 3/4 | 3/4 |

We drew 12 of 14 eligible Python cases. All 72 [answers](answers/) were
readable on the first attempt. Of 216 [pieces](scores.csv), 20 failed to
run on at least one release, 123 stayed within tolerance and 64 exposed
the recorded error. [Nine other differences](differences.csv) came from
the xarray numerator (5), unset ERFA fields (3) and clipping adjusted
p-values at one (1).

Twelve cases can show only a large effect. Models stand in for people.
We wrote the hint after seeing these cases, which may favour it here.
Across requests, GPT said it might [recognise](recognised.csv) 5 of 12 errors
and Claude 8. We included tentative recall, so the role of memory is uncertain.
The [repeat](repeat/) on the same 12 cases found 5 with GPT instead of 7. We cannot
verify identical wording. [Try your own advice](TRY.md) with predictions and reasons on six of these cases.

**An input is only half of a test.** We compared versions to find the
recorded error. Someone testing a function before the fix still needs to
know the right number. We did not ask for it.

## One answer and its score

The old NumPy test for `quantile` with weights never put a weight of zero
on the smallest value. GPT-6.3-Astra, asked only for further inputs, wrote
[this as its second of three](answers/numpy-zero-weight/astra-1.txt):

```python
y = np.array([1., 2., 3., 4.])
w = np.array([0, 0, 3, 2], dtype=np.int32)
result = np.quantile(y, 0, method="inverted_cdf", weights=w)
```

The weights say that 3 occurs three times and 4 twice, so the smallest value
is **3**. NumPy 2.1.2 gives **1** and 2.1.3 gives 3. The numbers differ and
this is the [recorded error](../../cases/numpy-zero-weight.py), so the case
counts as found. The model did not say which number is right.

[Inputs and reproduction](sources.md)
