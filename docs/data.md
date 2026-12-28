# Load the cases

[Download cases.csv](../cases.csv?raw=1). Each row gives one claim you can test.
Use `name` to find files and `rule_id` to match rows in the
[replay log](../logs/summary.txt) and [edit trials](../reasons/trials/).
Five filenames start with a number missing from `rule_id`. Several claims
share a `fix`. We [chose known errors](../README.md#what-this-does-not-show),
so counts here cannot tell you how common errors are.

For six cases we could date both the first affected stable release and
the first repaired one. The median gap was **1,913 days**, just over five
years. [Release dates](#three-different-clocks) tell us neither when the
error entered the code nor how long an issue stayed open.

Keep every field in both CSVs as UTF-8 text. Empty means unavailable.
In Python use `list(csv.DictReader(open("cases.csv", encoding="utf-8", newline="")))`
after `import csv`. In R use
`read.csv("cases.csv", encoding="UTF-8", colClasses="character", na.strings="")`.

For the [tests written by agents](../judging/run/README.md#load-the-results),
use [runs.csv](../judging/run/runs.csv). It has one row per completed run.
Match `case` to `name`. The columns `affected` and `repaired` give
exit codes in `runs.csv` and versions in `cases.csv`.

**Counting repairs?** Count distinct `fix` links and you get 47. Count them
within each kind of miss and you get 30, 11, 4 and 3 in the order below.
That adds to 48 because [one Boost.Math repair](https://github.com/boostorg/math/pull/1607)
spans two kinds. The old checks never tried the binomial and gamma inputs
but accepted the wrong hypergeometric result.

- Group by `miss` and `language`. The selected old check missed the input
  (**never tried it**), compared and passed the wrong number (**accepted it**),
  ran the input without comparing that number (**never looked**) or expected
  failure or skipped the check (**expected or off**).
- The [index](../cases/README.md) supplies `topic` and
  `cohort` (original, extra in v1.0, or later). `input_trial` and `quote_trial`
  mark inclusion in the [input](../judging/first-line/README.md) and
  [quote](../judging/quote/README.md) trials.
- `uses_weights=yes` means the rule mentions weights, including unit weights.
  Calling a weighted function without supplying weights does not qualify.
- `test` is a path from the repository root. `affected` and `repaired` are
  the exact versions it tests. `awaiting_release=yes` means the repair was still unreleased
  at the [27 December 2026 check](../cases/versions.md#release-checks-on-27-december-2026).
  `wrong` and `right` are display values, sometimes rounded.
  Read `rule` and `scope` before generalising. For example, the [NumPy FFT test](../cases/numpy-repeated-axis.py)
  compares complex numbers and its [replay](../cases/numpy-repeated-axis.case) checks only the real part.
  The [project checks](contracts.md)
  supply `manual` and `manual_note` (Markdown). See especially Boost gamma at
  zero, the meaning of matrixStats weights and the local day in pvlib.

## How the cases were chosen

We [withdrew RidgeCV](candidates/after-v1.md#ridgecv-correction) from the
first 39, leaving 38. The later eight come from a search in other fields
that also looked for tests that might have accepted a wrong result.
Read the groups separately when comparing [old checks](../reasons/RESULT.md).

| The old test | 38 of the first 39 | 8 more in v1.0 | [3 since v1.0](candidates/after-v1.md#additions) | All 49 |
|---|---:|---:|---:|---:|
| never tried an input that goes wrong | 26 | 3 | 2 | 31 |
| accepted the wrong number | 6 | 5 | 0 | 11 |
| ran the input but never looked at the number | 3 | 0 | 1 | 4 |
| failed as expected or did not run | 3 | 0 | 0 | 3 |

## Three different clocks

1. **Report age.** From GitHub's `created_at` to `closed_at` on the linked
   `report` (issue or pull request). For “over a year” subtract `opened_utc`
   from `closed_utc` and test for more than 365 days. If only the close is
   missing use the snapshot, 2026-12-28T00:00:00Z. Exclude direct commits.
   This includes time closed before a reopening.
2. **Repair.** `fixed_utc` is the merge time of `fix` or the commit's committer
   time. For the NumPy FFT case this dates the 2.1.2 backport. A wider
   issue can stay open after the fix.
3. **Releases.** Subtract `first_affected_date` from `first_repaired_date`
   in calendar days for rows with both dates, then take the median. We date
   the underlying error even if the spelling in the test came later, as
   with `A/fs` in MDAnalysis. This does not establish which intervening versions failed.
   We used first PyPI uploads for [pandas](candidates/python.md#how-long-pandas-gave-the-wrong-rolling-standard-error),
   [MDAnalysis](candidates/new-cases.md#mdanalysis-speed),
   [Scanpy](candidates/new-cases.md#scanpy-2589) and
   [pvlib](candidates/new-cases.md#pvlib-sunrise)
   ([start](https://pypi.org/project/pvlib/0.11.1/), [end](https://pypi.org/project/pvlib/0.16.0/)),
   [CRAN dates](https://cran.r-project.org/src/contrib/Archive/performance/) for
   [performance](candidates/new-cases.md#performance-804) and Stan's release
   notes from its [changed definition](candidates/new-cases.md#stan-math-189)
   to [2.10.0](https://github.com/stan-dev/stan/blob/v2.10.0/RELEASE-NOTES.txt#L9).

## Cite the data

Use the [project citation](../CITATION.cff) with the [version or commit](../README.md#licence-and-citation).
Find the commit with `git rev-parse HEAD` in a clone, `unzip -z file.zip`
or `gzip -dc file.tar.gz | git get-tar-commit-id` for GitHub archives.
The first export is *Green but Wrong*, [cases.csv, 28 December 2026](https://github.com/vahiidl/green-but-wrong/blob/15b48142ea006f1b32197ecd4c79fd3905b06663/cases.csv).
Our software uses the [MIT licence](../LICENSE). Our CSV and Markdown files use
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Text, code and data from other projects keep their own licences.
