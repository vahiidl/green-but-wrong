# science-test-review

A small prototype that checks scientific rules on real projects and shows, in plain language, the smallest input that breaks one. A rule is something like "storing the same weights in a wider number type must not change the mean".

It replays five numerical bugs that were already found, reported and fixed by others. [RESULT.md](RESULT.md) has the numbers and says which claims they support.

## Run it

    ./replay          # install the pinned versions from nothing, check everything, write logs/
    ./replay again    # check again with the versions already installed
    ./replay again xarray-weighted-mean    # one case only

You need Linux x86-64, git, [uv](https://docs.astral.sh/uv/), g++ with C++17, Clang 16 or newer, and [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23) on your PATH (or its path in `BLOOD`). Blood is pre-alpha, so use exactly that version. The exit status is 0 only if every result matches the case files.

## How it works

| Folder | Contents |
|---|---|
| `scicheck/` | The program, about 830 lines of Blood including tests |
| `cases/` | One file per bug: the rule, the inputs to try, the versions, the expected outcome |
| `languages/` | One file per language: how to install, call and test a project |
| `envs/` | Pinned Python packages |
| `blind/` | Prompts, sandbox and full record of 20 AI agent runs |
| `logs/` | Raw output of the last replay |

For each case the program lists every input in a small grid, shortest first, and asks each version of the project for two numbers that should agree. "Smallest" means first in that order, not smallest of all possible inputs.

**Generated code.** We write everything in Blood, but a Python or C++ library can only be called from its own language. The program therefore writes a short Python or C++ file per case: the setup lines from the case file, then one print line per input. They are in `logs/generated/`. The tests in `blind/` are Python written by AI agents; they are evidence, not part of the tool.

**Languages with a recorded working run:** Python and C++. R, Julia and Fortran are planned.

## What is new, and what is not

Not new:

- Comparing two runs that should agree is metamorphic testing. [GeMTest](https://github.com/tum-i4/gemtest) offers it for Python with pytest.
- Searching for inputs and reporting the simplest failure is what [Hypothesis](https://github.com/HypothesisWorks/hypothesis) does, with far better generation and shrinking than our fixed grid. Trying all small inputs first is the idea behind SmallCheck.
- [fest](https://github.com/sakost/fest), [mutmut](https://github.com/boxed/mutmut) and [cosmic-ray](https://github.com/sixty-north/cosmic-ray) measure a test suite by making small changes to the code. We do not do that. They can judge any Python code; we only check rules someone wrote down.

Different here, as a combination:

- Rules are data files with a plain-language statement, separate from any programming language.
- Each rule is tied to a real bug and shown to break before the fix and hold after it.
- The same program checks projects in Python and C++.

We have not compared our results with any of these tools, and we do not claim to find more bugs or run faster.

## Add a case

Copy a file in `cases/`. `each` fills a list with every combination of the choices, `one` uses one choice as it is, and `distinct` skips lists with too few different values. Unknown keys are refused.

## Credits

The bugs were found and fixed by the projects' own contributors: [xarray 11867](https://github.com/pydata/xarray/issues/11867) and its [fix](https://github.com/pydata/xarray/pull/11868) (Pranav Somalraju), [pandas 52407](https://github.com/pandas-dev/pandas/issues/52407) and its [fix](https://github.com/pandas-dev/pandas/pull/63048), scikit-learn fixes [30644](https://github.com/scikit-learn/scikit-learn/pull/30644) (Antoine Baker) and [30787](https://github.com/scikit-learn/scikit-learn/pull/30787) (Lucy Liu), and [Boost.Histogram 310](https://github.com/boostorg/histogram/issues/310) (reported by henryiii) with its [fix](https://github.com/boostorg/histogram/pull/311). The probes in the xarray and Boost cases are taken from those issues.

Code is under the [MIT licence](LICENSE). Documents (`*.md`) are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tested projects keep their own licences and are downloaded, not included.
