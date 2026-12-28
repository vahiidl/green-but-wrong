# Green but Wrong

Green but Wrong shows how tests missed 49 errors in scientific software.
If you use or maintain these libraries, try the pandas test below. [All 49 cases](cases.csv)
include tests to run before and after 47 fixes in 22 projects using
Python, C++, Julia, R and Fortran.

For a rolling window containing 0 and 1, pandas 2.3.3 reported **0.7071**
as the standard error of the mean. Its [own test](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L1168-L1175)
expected that number. For these two readings, 0.7071 is the sample standard
deviation. Assuming independent readings from the same distribution, we
divide it by √2 to [estimate the standard error](cases/pandas-rolling-sem.py#L15-L19).
That gives √0.5 / √2 = **0.5**.

Our [test](cases/pandas-rolling-sem.case#L3)
fails on pandas 2.3.3 and passes on 3.0.0. Run the two [uv](https://docs.astral.sh/uv/)
commands separately on Linux, macOS or Windows (PowerShell 7).
Already cloned? Start with `uv`.

```bash
git clone https://github.com/vahiidl/green-but-wrong
cd green-but-wrong
uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest cases/pandas-rolling-sem.py  # fails: 0.7071
uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest cases/pandas-rolling-sem.py  # passes: 0.5
```

From the clone, `python -B check-installed.py` tries 28 checks in
[your Python environment](cases/versions.md). It installs nothing.
The `uv` commands above use separate environments.
Teachers can try the [classroom exercise](docs/exercise.md).

GPT-6.3-Astra repeated the pandas mistake. Across 26 faulty functions,
[56 of 63 early runs](judging/run/README.md) reported success (green), 29 without a warning.
Tests caught the error in 21 runs. Six runs failed because of it.
The other fifteen stayed green because the failures were marked as expected.

## Find a case

[Browse by calculation or search for a function](cases/README.md).
One Boost.Math fix covers three cases.
[Load the CSV](docs/data.md)
or [replay the collection](docs/checker.md) on Linux.

On 27 December 2026, the latest Boost and Fortran stdlib releases still gave
[six wrong answers](cases/releases.md). The fixes were awaiting release.

## Use a case in your own project

1. In the [case index](cases/README.md), open **case** in the last column.
   Read [`scope`](cases/pandas-rolling-sem.case#L3). Does your definition match?
   For 1 and 2, the lower median is 1 and the midpoint median is 1.5.
2. Check the [requirements](cases/versions.md#tools-for-the-standalone-tests).
   Copy the first column’s test into two separate empty folders.
   Run one header command in each, omitting the comment mark.
   Expect failure first, then success.
3. Replace each call under test with yours, including loops. Keep all inputs.
   Explain your calculation beside the assertion.
   For pytest to find the file automatically, name it `test_*.py` or `*_test.py`.

## Why did the old tests let it through?

In 31 of 49 cases the old test missed the input that exposed the error.

| What the selected test did | Cases |
|---|---:|
| Never tried an input that goes wrong | 31 |
| Accepted the wrong number | 11 |
| Ran the input but never looked at the number | 4 |
| Failed as expected or did not run | 3 |

We [withdrew RidgeCV](docs/candidates/after-v1.md#ridgecv-correction)
from the first 39, leaving 38. In 37 of those 38 cases,
[a small change to an existing test](reasons/trials/README.md) exposed
the error and passed after the fix. We [count later additions separately](docs/data.md#how-the-cases-were-chosen)
because the search changed.

## Does advice help to find such errors?

[Two trials](judging/README.md) asked models to [suggest inputs for 12 errors](judging/first-line/README.md)
or [judge warnings](judging/RESULT.md). Neither showed clear gains.
[Catches doubled](judging/run/) in rehearsal. Runs with instructions came later,
and we knew many errors when writing the instructions. That doesn't prove they helped.
We plan [fresh cases](judging/advice/PLAN.md). The [checklist](CHECKLIST.md) remains untested with people.

## What this does not show

Selecting known errors prevents estimating their frequency.
The counts cover selected checks. We cannot say whether entire suites
passed. The [Hypothesis comparison](bench/RESULT.md) covers the original Python cases.

On repaired versions, [20 of our first 39 rules failed](random/RESULT.md)
on random inputs. We revised those rules and five others.
Our original standard error rule allowed earlier windows and large offsets.
On pandas 3.0.0 it [failed on 3,681 of 10,000 random draws](random/RESULT.md?plain=1#L44).
All 10,000 draws within the
[narrower scope](cases/pandas-rolling-sem.case#L3) passed. See the [sampling limits](random/pandas-rolling-sem.py#L34-L39).

## Who made this

Contributors to the original projects found and fixed the errors. Each case
links to their work and [the evidence we checked](docs/contracts.md).
Two agents independently [classified the old checks](reasons/RESULT.md) for v1.0.

Vahid Lenjanzadeh directed the work in December 2026. AI agents wrote and reviewed most of it. We know of no independent expert review.

## Add a case

To [propose a case](CONTRIBUTING.md), open an issue with a small test and
a link to the public fix. Report unfixed errors to the affected project first.
See [what comes next](judging/README.md#what-comes-next).

## Licence and citation

Our code and comments use the [MIT licence](LICENSE). Our Markdown and CSV
files use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Material from other projects keeps its original licence.

[Cite the release](CITATION.cff) you used, such as [v1.0](https://github.com/vahiidl/green-but-wrong/tree/v1.0)
for the original 47 cases. Between releases, link the exact commit.
