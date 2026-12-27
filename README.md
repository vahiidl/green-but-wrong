# Green but Wrong

Scientific software gave a wrong number. Its own test did not stop it.
We ran selected project checks without running whole test suites.

**What is the standard error of the mean of two independent readings, 0 and 1?**
The [sample standard deviation](cases/pandas-rolling-sem.py#L15-L19) is √0.5,
so the standard error is √0.5 / √2 = **0.5**.

pandas gave **0.7071** in a rolling window from version 1.2.0 of December 2020
until 3.0.0 of January 2026, [five years](docs/candidates/python-b.md#how-long-pandas-gave-the-wrong-rolling-standard-error).
Its [old assertion](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L1168-L1175)
expected 0.7071. We also tested our own rule against the repaired version.
It [failed on 3,681 of 10,000 random inputs](random/RESULT.md?plain=1#L44).
After we [narrowed the scope](cases/pandas-rolling-sem.case#L3), all 10,000
draws within it passed.

On Linux with git and [uv](https://docs.astral.sh/uv/), run one command
at a time. Skip the first two if you already have a clone.

```bash
git clone https://github.com/vahiidl/green-but-wrong
cd green-but-wrong
uv run --python 3.12 --with pandas==2.3.3 --with pytest pytest cases/pandas-rolling-sem.py  # fails: 0.7071
uv run --python 3.12 --with pandas==3.0.0 --with pytest pytest cases/pandas-rolling-sem.py  # passes: 0.5
```

Something that moves 1 Å per femtosecond moves 1000 Å per
picosecond. MDAnalysis gave [0.001](cases/mdanalysis-speed.py), and its test
[expected that too](docs/candidates/new-cases.md#mdanalysis-speed). Converting back
gave 1 again, so a round trip looked fine.

In both examples the old test expected the wrong number. More often it
[never tried an input that goes wrong](#why-did-the-old-tests-not-notice).

## What is here

**[All 49 cases](cases/README.md)** cover 47 fixes in 22 projects, among them NumPy,
SciPy, scikit-learn, Astropy, RDKit, Boost.Math, Stan Math and matrixStats. 28 cases
are in Python, 10 in C++, 5 in Julia, 5 in R and 1 in Fortran. Each has a rule, the wrong
and right numbers, a link to the fix and a standalone test.
Each fix corrects the reported error. A pandas rolling variance can
[still be wrong](https://github.com/pandas-dev/pandas/issues/72910) after several large values.

## Use a case in your own project

[Check your Python packages](cases/versions.md) · [Try writing an assertion](docs/exercise.md)

1. [Find your calculation](cases/README.md) and open its test. If nothing
   fits, try the [checklist](CHECKLIST.md).
2. Read `scope` in the matching `.case` file. Does your function promise the
   same thing? For a lower median, the answer for 1 and 2 is 1. For a
   midpoint median it is 1.5.
3. Copy the test to an empty folder. Run its two header commands there,
   removing the leading `#`, `//` or `!`. The first fails and prints the wrong
   number. The second passes.
4. Call your function in the test. Keep every input, including loops,
   and explain your expected answers. Name Python files `test_….py` or
   `…_test.py` so pytest finds them.

**Choose a tolerance for your inputs.** The [rolling variance test](cases/2-pandas-rolling-variance.py#L12-L26)
allows 0.1% for its four windows. The [wider rule](cases/2-pandas-rolling-variance.case#L19-L20)
allows 1% after [random trials found errors up to 0.4%](random/RESULT.md?plain=1#L66).

Step 3 uses Bash on Linux. Python tests need uv, which fetches Python, pytest and
the library for that command. The xarray and GeoCAT tests also need git.
C++ tests use `g++` with C++17 and git, except mlpack, which uses curl, GNU tar,
xz and ar in place of git. Julia and R tests need Docker. All but Distributions.jl
and performance also need git. The Julia integer mean test uses `sed` too.
Where a command has `git clone --revision`, git must be 2.49 or newer.
Fortran needs gfortran, gcc, CMake, Make, uv, curl and GNU tar.

## Why did the old tests not notice?

We checked the [affected versions’ documentation](docs/contracts.md) and
[removed RidgeCV](docs/candidates/after-v1.md#ridgecv-correction).
The original v1.0 study counted it among the four checks that never looked.
Here are the retained cases from that study, before [later additions](docs/candidates/after-v1.md#additions).

| The old test | 38 of the first 39 | 8 added later |
|---|---:|---:|
| never tried an input that goes wrong | 26 | 3 |
| compared the wrong number and accepted it | 6 | 5 |
| ran the input but never looked at the number | 3 | 0 |
| failed as expected, or the check was switched off | 3 | 0 |

In 37 of those 38 cases, one small change to an old test is enough to show
the wrong number, such as another input or a corrected expected value.
[We ran each change](reasons/trials/README.md) before and after the fix.

Two AI agents read the tests separately. They agreed on 37 of the first 39
and on all 8 later cases. [Counts and disagreements](reasons/RESULT.md)

## Does advice help to find such errors?

We tried twice, with AI models in place of people, and **could not show that it does**.

**Asking for the input that goes wrong.** Models suggested inputs for 12 old tests.
We counted the cases in which one of the inputs exposed the known error:

| Request | GPT-6.3-Astra | Claude Opus 5.6 |
|---|---:|---:|
| Suggest further inputs | 7 of 12 | 8 of 12 |
| Also: "Which input would make this function go wrong, and does the test use it?" | 5 | 8 |
| Also a list of things to try, such as a zero or unequal weights | 4 | 10 |

The plain request alone, asked again later, [found 5 instead of 7](judging/first-line/repeat/),
so a difference of two can come from repeating alone. To score an input we compared the versions
before and after the fix. In real work nobody has the repaired version, so this does
not show that anyone would notice. [Result](judging/first-line/README.md) ·
[one answer and its score](judging/first-line/README.md#one-answer-and-its-score)

**Explaining a warning.** Two models judged 24 warnings three times each. We had labelled
half of them false alarms, one of them [with doubt](judging/RESULT.md). The models agreed with
our labels 85.4% of the time with only the failing test, 83.3% with our rule and worked
answer added, and 86.8% with a free explanation.
[Result](judging/RESULT.md)

Both trials are small. In the input trial, GPT [recognised](judging/first-line/recognised.csv)
5 of 12 errors and Claude 8 of 12, so much of the result may be memory.
If you have advice about choosing inputs, you can
[try it](judging/first-line/TRY.md) on the same 12 cases, with at least 24 model calls and about
2.4 GB of disk space.

The [checklist](CHECKLIST.md) sums up on one page what we saw in the cases. It
has not been shown to help, and we have not tried it with people.

## Could an existing tool have found them?

Given the rule and a wide enough range of inputs,
[Hypothesis](https://hypothesis.readthedocs.io/) finds the 23 Python errors
among the first 39 too, with the rules as they were before we narrowed them. With ranges written by an AI agent it found 21 in every
run and the other two in 18 and 19 of 20 runs. That agent recognised eight of
the errors, and these are errors we already knew.
[Comparison](bench/RESULT.md)

## What this does not show

- **How common such errors are.** We chose the cases knowing the errors. The
  later eight come from a search in other fields that also looked for old tests
  that may have accepted the error, so we count them apart.
- **Anything about whole test suites.** We ran selected checks. In 35 of the
  first 39 cases at least one of them passed normally on the version with the error.
- **That our rules came out right the first time.** We tried the first 39 on
  random inputs with the repaired versions, and only 19 showed no
  failure as first written. We then said more exactly where the other 20 hold, and
  5 of the 19 too. For example, "giving every sample the same weight must equal giving no weights"
  fails for a median error with a weight of 0.3, because the sum of the weights
  rounds. It now covers whole-number weights. [All changes](random/RESULT.md)
- **That a person has checked everything.** AI agents wrote and reviewed most
  of this. You can run every case again. The answers of the AI models are stored
  here, because a new run would give other answers. Found a mistake? Please open
  an issue.

## Learned from

The text here is our own. These gave us ideas:

- [rseng-testing](https://github.com/fdiblen/rseng-agent-skills/blob/main/skills/rseng-testing/SKILL.md), a guide for testing research software: keep the arithmetic for the expected number next to the test.
- [CodeRefinery, Test design](https://coderefinery.github.io/testing/test-design/): think of integers that become too large. Several of our cases are about that.
- [Software Carpentry, Defensive Programming](https://swcarpentry.github.io/python-novice-inflammation/10-defensive.html): ask on which side a value at the boundary belongs.
- [Hypothesis](https://hypothesis.readthedocs.io/) and [GeMTest](https://github.com/tum-i4/gemtest): state what must hold for many inputs, or between two runs, instead of one expected number.
- Studies that gave names to the ways a test can miss an error: [expectations that move with the fault](https://arxiv.org/abs/2608.17214), [right by coincidence](https://arxiv.org/abs/1808.09233), [too wide a tolerance](https://arxiv.org/abs/2605.17437), [tests that never reach their check](https://hal.inria.fr/hal-03281836), [weak checks and missing coverage](https://arxiv.org/abs/2506.12320), [wrong expected values in generated tests](https://arxiv.org/abs/2610.11835), and [tests of scientific software](https://pmc.ncbi.nlm.nih.gov/articles/PMC4128280/) in general.

## More

- [Repeat every case](docs/checker.md) with Blood. Standalone tests need no Blood.
- [Add a case](CONTRIBUTING.md) · [What comes next](ROADMAP.md)
- [Cite the project](CITATION.cff) with [v1.0](https://github.com/vahiidl/green-but-wrong/tree/v1.0)
  for the original 47 cases. For later work, include the full commit ID
  from `git rev-parse HEAD` and link to that commit.

The errors were found and fixed by the contributors of each project. Every case
links to their work. Code and its comments are under the [MIT licence](LICENSE),
the `.md` files under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
