# Green but Wrong

Scientific software gave a wrong number. Its own test did not stop it.
In 31 of 49 cases the old check never tried an input that goes wrong.
The counts cover selected checks.

On 27 December 2026, the latest Boost and Fortran stdlib releases still gave
[six wrong answers](cases/versions.md#release-checks-on-27-december-2026). The fixes awaited release.
[GeoCAT-comp](cases/versions.md#geocat-comp) also failed on PyPI’s latest version
but passed on GitHub’s newer release.

Vahid Lenjanzadeh directed the work in December 2026. AI agents wrote and reviewed most of it. We know of no independent expert review.

**How do we estimate the standard error of the mean for readings 0 and 1?**
Assume independent readings from the same distribution.
The [sample standard deviation](cases/pandas-rolling-sem.py#L15-L19) is √0.5,
so our estimate is √0.5 / √2 = **0.5**.

pandas gave **0.7071** in a rolling window for
[five years](docs/candidates/python-b.md#how-long-pandas-gave-the-wrong-rolling-standard-error)
from 1.2.0 in December 2020.
Its [old assertion](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L1168-L1175)
expected 0.7071. **pandas 3.0.0 (January 2026) gives 0.5.**

On Linux, macOS or Windows (PowerShell 7), run the two [uv](https://docs.astral.sh/uv/)
commands separately.
Inside a clone or unpacked archive, skip `git clone` and `cd`.

```bash
git clone https://github.com/vahiidl/green-but-wrong
cd green-but-wrong
uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest cases/pandas-rolling-sem.py  # fails: 0.7071
uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest cases/pandas-rolling-sem.py  # passes: 0.5
```

1 Å per femtosecond is 1000 Å per picosecond.
MDAnalysis gave [0.001](cases/mdanalysis-speed.py), and its test
[expected that too](docs/candidates/new-cases.md#mdanalysis-speed). Converting back
gave 1 again, so a round trip looked fine.

## What is here

**[All 49 cases](cases/README.md)** cover 47 fixes in 22 projects.
One Boost.Math fix covers three cases. [Load the CSV](docs/data.md)
or run a test in Python, C++, Julia, R or Fortran. One checks
[array dimensions](cases/mdanalysis-frames.py) alone.

## Use a case in your own project

[Check your versions](cases/versions.md) · [Try writing an assertion](docs/exercise.md)

1. [Find your calculation](cases/README.md) and open its test. If nothing
   fits, try the [checklist](CHECKLIST.md).
2. Read `scope` in the matching `.case` file. Where the manual is silent,
   check our assumptions. For 1 and 2, the lower median is 1 and the
   midpoint median is 1.5.
3. Copy the test to an empty folder. Run its two header commands there,
   removing the leading `#`, `//` or `!`. The first fails and prints the wrong
   result. The second passes.
4. Call your function in the test. Keep every input, including loops,
   and explain your expected answers. Name Python files `test_….py` or
   `…_test.py` so pytest finds them.

The [rolling variance test](cases/2-pandas-rolling-variance.py#L12-L26)
allows 0.1% for four windows. The [wider rule](cases/2-pandas-rolling-variance.case#L19-L20)
allows 1% after [random draws found errors up to 0.4%](random/RESULT.md#tolerances-that-changed).
[pandas warns about earlier values](docs/contracts.md). With several large ones
[the error can persist](https://github.com/pandas-dev/pandas/issues/72910).

For [Python on all three systems](cases/versions.md#python-on-macos-and-windows),
uv fetches Python, pytest and the library. xarray and GeoCAT also need git.
The pinned RDKit versions have no Intel Mac builds on PyPI.
Use Linux for the [C++, Julia, R and Fortran tests](cases/versions.md#other-languages-on-linux) and the full replay.
C++ tests use `g++` with C++17 and git, except mlpack, which uses curl, GNU tar,
xz and ar in place of git. Julia and R tests need Docker. All but Distributions.jl
and performance also need git. The Julia integer mean test uses `sed` too.
`git clone --revision` needs git 2.49 or newer.
Fortran needs gfortran, gcc, CMake, Make, uv, curl and GNU tar.

## Why did the old tests let it through?

After checking the [old documentation](docs/contracts.md), we
[withdrew RidgeCV](docs/candidates/after-v1.md#ridgecv-correction)
from the first 39, leaving 38.

| The old test | 38 of the first 39 | 8 more in v1.0 | [3 since v1.0](docs/candidates/after-v1.md#additions) | All 49 |
|---|---:|---:|---:|---:|
| never tried an input that goes wrong | 26 | 3 | 2 | 31 |
| accepted the wrong number | 6 | 5 | 0 | 11 |
| ran the input but never looked at the number | 3 | 0 | 1 | 4 |
| failed as expected or did not run | 3 | 0 | 0 | 3 |

In 37 of those 38 cases, [a small test change](reasons/trials/README.md)
exposed the wrong number before the fix and passed afterwards.

Two AI agents independently classified what the selected check did.
They agreed on 37 of the first 39 and all 8 others in v1.0.
[Reader agreement and disagreements in v1.0](reasons/RESULT.md)

## Does advice help to find such errors?

Two small AI trials **could not show that it does**.

**[Asking for inputs](judging/first-line/README.md).** A case counted
if any of three suggestions exposed the known error.

| Request | GPT-6.3-Astra | Claude Opus 5.6 |
|---|---:|---:|
| Suggest further inputs | 7 of 12 | 8 of 12 |
| Add “Which input would make this function go wrong, and does the test use it?” | 5 | 8 |
| Keep the question and add hints such as zero or unequal weights | 4 | 10 |

A [second plain run with GPT](judging/first-line/repeat/) found 5 instead of 7.
We cannot verify identical wording.
[Comparing versions](judging/first-line/README.md#one-answer-and-its-score)
cannot tell us who would notice the error without the fix.

**[Explaining a warning](judging/RESULT.md).** For each format, two models
judged 24 warnings three times each. Agreement with our labels was 85.4%
with the failing test, 83.3% with our rule and worked answer added,
and 86.8% with a free explanation.

Across input requests GPT said it might
[recognise](judging/first-line/recognised.csv) 5 of 12 errors and Claude 8.
We included tentative recall, so the role of memory is uncertain.
[Try your advice](judging/first-line/TRY.md) on the same 12 cases with at least
24 model calls. The environments took about 2.4 GiB here.

We then asked for [predictions and reasons](judging/expected-three/),
tried [manual quotes](judging/quote/) and [written rules](judging/promise/),
and [simulated what gain a trial could detect](judging/power/).
See [one worked example](judging/worked/) from the three-input trial.
We haven't tested our [checklist](CHECKLIST.md) with people or shown it helps.
[Find a guide for a gap in your tests](docs/testing-guides.md).

## Could an existing tool have found them?

With wide enough input ranges, [Hypothesis](https://hypothesis.readthedocs.io/)
broke all 23 original Python rules, including the one we withdrew for RidgeCV.
With ranges written by an AI agent it broke 21 in every run and the other
two in 18 and 19 of 20 runs. The agent recognised eight cases.
[Comparison](bench/RESULT.md)

## What this does not show

- **How common such errors are.** We chose the cases knowing the errors. The
  later eight come from a search in other fields that also looked for old tests
  that may have accepted the error, so we count them apart.
- **That entire suites passed.** In 35 of the first 39 cases,
  at least one selected check passed normally before the fix.
- **That our rules came out right the first time.** We tried the first 39 on
  random inputs with the repaired versions, and only 19 showed no
  failure as first written. We then said more exactly where the other 20 hold, and
  5 of the 19 too. Our original rolling standard error rule
  [failed on 3,681 of 10,000 draws](random/RESULT.md?plain=1#L44)
  on pandas 3.0.0. It allowed earlier windows and large offsets.
  All 10,000 draws in the [narrower scope](cases/pandas-rolling-sem.case#L3) passed.
- **That a model would answer the same way twice.** We kept the [input](judging/first-line/answers/)
  and [warning](judging/raw/) replies. Some follow-ups publish only parsed or redacted answers.

## Learned from

- [rseng-testing](https://github.com/fdiblen/rseng-agent-skills/blob/main/skills/rseng-testing/SKILL.md), a guide for testing research software: keep the arithmetic for the expected number next to the test.
- [CodeRefinery, Test design](https://coderefinery.github.io/testing/test-design/): think of integers that become too large. Several of our cases are about that.
- [Software Carpentry, Defensive Programming](https://swcarpentry.github.io/python-novice-inflammation/10-defensive.html): ask on which side a value at the boundary belongs.
- [Hypothesis](https://hypothesis.readthedocs.io/) and [GeMTest](https://github.com/tum-i4/gemtest): state what must hold for many inputs, or between two runs, instead of one expected number.
- Studies of related problems, including [expectations that move with the fault](https://arxiv.org/abs/2608.17214), [right by coincidence](https://arxiv.org/abs/1808.09233), [too wide a tolerance](https://arxiv.org/abs/2605.17437), [tests that never reach their check](https://hal.inria.fr/hal-03281836), [weak checks and missing coverage](https://arxiv.org/abs/2506.12320), [wrong expected values in generated tests](https://arxiv.org/abs/2610.11835), and [tests of scientific software](https://pmc.ncbi.nlm.nih.gov/articles/PMC4128280/) in general.

## More

- [Repeat every case](docs/checker.md) with Blood. Standalone tests need no Blood.
- [Add a case](CONTRIBUTING.md) · [What comes next](ROADMAP.md)
- [Cite the release](CITATION.cff) you used, such as [v1.0](https://github.com/vahiidl/green-but-wrong/tree/v1.0)
  for the original 47 cases. Between releases, link the exact commit. Get its ID
  with `git rev-parse HEAD` in a clone, `unzip -z file.zip` or
  `gzip -dc file.tar.gz | git get-tar-commit-id` for GitHub archives.

Project contributors found and fixed the errors. Each case links to their work.
Our code and comments use the [MIT licence](LICENSE). Our Markdown and CSV files
use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Text, code and data from other projects keep their own licences.
