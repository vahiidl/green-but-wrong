# A second run of the plain request

An AI agent tested [the input-only instructions](https://github.com/vahiidl/green-but-wrong/blob/b725c25/judging/first-line/TRY.md) on 26 December 2026
with GPT-6.3-Astra. The plain request found 5 of 12 cases here and
7 of 12 in the [original trial](../README.md). We did not store
the full request, so we cannot check that its wording was identical.

The agent’s [advice](advice.txt) concerned working out the expected
number, outside the scope of this exercise. With it the model found
**1 of 12** under the scoring of that day. In 18 of 36 pieces with
advice the model never called the function. The [counts](counts.txt)
cannot tell us whether that advice helps people test code.

These are the original [scores](scores.csv) and [judgments](differences.csv).
The scorer then treated every exception as a miss. In the [second NumPy
piece](answers/numpy-zero-weight/astra-2.txt) an assertion failed on the
affected release and passed after the fix. The current scorer flags that
pair for review. Run `python3 counts.py repeat` from the parent directory
to count the saved judgments with column labels.
