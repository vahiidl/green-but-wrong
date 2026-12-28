This checklist has not been shown to help. See the [input trial](https://github.com/vahiidl/green-but-wrong/tree/main/judging/first-line) and [warning trial](https://github.com/vahiidl/green-but-wrong/blob/main/judging/RESULT.md).

# Test a numerical result

Take one function and its existing tests. Skip what does not fit.

1. State what must be true of the result and for which inputs.

2. Which input could make the function go wrong? Check what the tests already cover.
   Try a different kind of input. Choose values that expose a mistake, such as a
   setting different from the default. Try zero and values just below, on and
   just above a boundary. Decide what should happen for empty or missing data.
   If an error is right, check that the call raises that error.

3. Work out the expected number by hand. Try expressing the same input another way.
   If two programs or versions agree, ask what they share. Check at least one
   part of the result independently.

4. How far off could the answer be and still pass? Start with noise-free data
   where you know the exact answer. Allow for rounding in the calculation and
   reference. For an expected zero, set the largest absolute error you would
   ignore in your unit.

5. Check the result in one direction. A round trip can hide two errors that cancel.

6. Compare the number you use, even if the labels look right.

7. Run the test and look at the number. Did the comparison run? Would a failure
   count? Check for skipped tests and expected failures.

8. Draw inputs from the full range the function should accept. A run can miss
   the error. Keep a failing input as a fixed example alongside the random draws.

**In pytest**

For a purely relative limit use `pytest.approx(expected, rel=limit, abs=0)`.
For zero, give `abs` the largest error you would ignore in your unit.

Use `pytest -ra -v`. Look for each test in the list. Check any SKIPPED test.
An expected failure (XFAIL) can leave the run green even with a wrong number.
By default pytest looks in `test_*.py` and `*_test.py` for functions starting
with `test`. Naming the file directly bypasses the file pattern.

**In Hypothesis**

Keep a failing input with `@example` alongside `@given` so it runs again
on another machine.

**Running the project examples**

For [these Python cases](https://github.com/vahiidl/green-but-wrong/blob/main/cases/versions.md#python-on-macos-and-windows)
on Linux, macOS or Windows (PowerShell 7), copy the file to an empty
folder and run its two `uv run` lines without the leading `#`.
The RDKit example has no Intel Mac wheels.
