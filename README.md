# Green but Wrong

In 51 cases, selected tests missed wrong numbers in scientific software.
[All 51 cases](cases.csv) cover 49 fixes in 23 projects
using Python, C++, Julia, R and Fortran.

For a rolling window of 0 and 1, pandas 2.3.3 reported **0.7071**
as the standard error of the mean. Its [own test](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L1168-L1175)
expected that number. But 0.7071 is the sample standard
deviation. For independent readings from the same distribution,
divide by √2 to [estimate the standard error](cases/pandas-rolling-sem.py#L15-L19).
√0.5 / √2 = **0.5**.

Our [test](cases/pandas-rolling-sem.case#L3)
fails on pandas 2.3.3 and passes on 3.0.0. Run both [uv](https://docs.astral.sh/uv/)
commands separately on Linux, macOS or Windows (PowerShell 7).
Cloned or unzipped? Start at `uv`.

```bash
git clone https://github.com/vahiidl/green-but-wrong
cd green-but-wrong
uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest cases/pandas-rolling-sem.py  # fails: 0.7071
uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest cases/pandas-rolling-sem.py  # passes: 0.5
```

`python -B check-installed.py` runs 30 checks in your Python environment. It installs nothing. See [exit codes](cases/versions.md).
`uv` uses separate environments.
Teachers can try the [classroom exercise](docs/exercise.md).

## Find a case

[Browse by calculation or search for a function](cases/README.md).
One Boost.Math fix covers three cases.
[Load the CSV](docs/data.md)
or [replay the collection](docs/checker.md) on Linux.

On 27 December 2026, the latest Boost and Fortran stdlib releases still gave
[six wrong answers](cases/releases.md). The fixes awaited release.

## Use a case in your own project

1. In the [case index](cases/README.md), open **case** in the last column.
   Does its `scope` match your definition? ([pandas example](cases/pandas-rolling-sem.case#L3))
   For 1 and 2, the lower median is 1 and the midpoint median is 1.5.
2. Check the [requirements](cases/versions.md#tools-for-the-standalone-tests).
   Copy the first column’s test into two separate empty folders.
   Run the top command in one folder, the next in the other.
   Omit comment marks. Expect failure, then success.
3. Call your function instead, including inside loops. Keep all inputs.
   Explain the calculation beside the assertion.
   For pytest to find the file, use `test_*.py` or `*_test.py`.

## Why did the old tests let it through?

In 32 of 51 cases the test missed every input that exposed the error.

| What the selected test did | Cases |
|---|---:|
| Never tried an input that goes wrong | 32 |
| Accepted the wrong number | 11 |
| Ran the input but never looked at the number | 5 |
| Failed as expected or did not run | 3 |

We [withdrew RidgeCV](docs/candidates/after-v1.md#ridgecv-correction)
from the first 39, leaving 38. In 37 of those 38 cases,
[a small change to an existing test](reasons/trials/README.md) exposed
the error and passed after the fix. We [count later additions separately](docs/data.md#how-the-cases-were-chosen)
because the search changed. We added eight by v1.0 and five since.

## Does advice help to find such errors?

GPT-6.3-Astra repeated the pandas mistake. Two models tested 26 faulty functions.
[56 of 63 early runs](judging/run/README.md) reported success, 29 without a warning in the reply.
Tests caught the error in 21 runs. Six failed for it. Fifteen stayed green
because the failures were marked as expected. Another run failed for a different reason.

Both models completed [both requests on 22 functions](judging/run/).
Counting verified expected failures, tests caught the error in 15 of 44 plain runs
and 30 of 44 with instructions. We tried the instructions later.
We knew many errors when writing the instructions, so we can’t say they helped.

[Two trials](judging/README.md) asked models to [suggest inputs for 12 errors](judging/first-line/README.md)
or [judge warnings](judging/RESULT.md). Neither showed clear gains.
We plan [fresh cases](judging/advice/PLAN.md). We haven’t tested the [checklist](CHECKLIST.md) with people.

## What this does not show

We chose known errors, so we can't estimate how often they occur.
We don’t know whether whole test suites passed. Our [Hypothesis comparison](bench/RESULT.md) covered the original Python cases.

On repaired versions, [20 of our first 39 rules failed](random/RESULT.md)
on random inputs. We revised when those rules and five others apply.
Our standard error rule allowed earlier windows and large offsets.
On pandas 3.0.0 it [failed on 3,681 of 10,000 random draws](random/RESULT.md?plain=1#L44).
All 10,000 draws within the
[narrower scope](cases/pandas-rolling-sem.case#L3) passed. See the [sampling limits](random/pandas-rolling-sem.py#L34-L39).

## Who made this

Projects found and fixed these errors. Cases link to their work
and [our evidence](docs/contracts.md).
Two agents independently [classified the old checks](reasons/RESULT.md) for v1.0.

Vahid Lenjanzadeh directed the work in December 2026. AI agents wrote and reviewed most of it. We know of no independent expert review.

[Prajwal Ghadge](https://github.com/GodBoii) contributed the [SciPy `logsumexp` test](https://github.com/vahiidl/green-but-wrong/pull/11).

## Add a case

[Open an issue](CONTRIBUTING.md) with a small test and the public fix.
Report unfixed errors to the project first.
See [what comes next](judging/README.md#what-comes-next).

## Licence and citation

Our Markdown, CSV, website and exercise text use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
and our code and comments use [MIT](LICENSE).
Material from other projects keeps its original licence.

[Cite the release](CITATION.cff) you used, such as [v1.0](https://github.com/vahiidl/green-but-wrong/tree/v1.0)
for the original 47 cases or v1.1 for 49. Between releases, link the exact commit.
