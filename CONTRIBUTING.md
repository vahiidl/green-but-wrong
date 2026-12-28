# Add a case

A case is one wrong number and a small test that shows it.
See a [worked example and review checklist](judging/worked/README.md#make-the-next-one).
We need only the test.
Know an error but have no time? [Send the link](../../issues/new?template=new-case.yml).

## When we accept a case

1. **The number was wrong and nothing said so.** No error, and no warning about it. `NaN` or
   infinity counts where a real number exists. A crash, a typo in a text or a
   difference in the last digits does not.
2. **The project has repaired it**, and the repair is public. Is the error still open or
   unknown to the project? Tell them first, and do not describe it here.
3. **There is a rule** that anyone in the field would accept without knowing the error.
   Example: "the standard error in a complete window equals its sample standard
   deviation divided by the square root of its size".
4. **You can work out the right number without the library**, on paper or from a
   formula with a source.
5. **The test fails before the repair and passes after it**, on Linux, with public code
   and data only.
6. It is not in the [list](cases/README.md) yet.

## Your steps

1. Find the last normal release with the error and the first one without it, leaving out
   release candidates. The repair often names them, or look in the release notes.
   If there is no release with the fix yet, use the repair commit and its parent.
   What did the affected version’s manual promise, and could another reading explain the result?
   We [withdrew RidgeCV](docs/candidates/after-v1.md#ridgecv-correction) because
   the manual specified standardized predictions and we expected the original units.
2. Copy [this test](cases/pandas-rolling-sem.py) to `cases/<project>-<topic>.py`. For
   other languages start from this [C++](cases/stan-log-falling-factorial.cpp),
   [Fortran](cases/fortran-logspace.f90), [Julia](cases/distributions-truncated-quantile.jl)
   or [R](cases/performance-nagelkerke.R) test.
3. Change the lines at the top: links to the repair and to the report if there is one, both versions,
   the wrong number, and one command per version. Use the new filename in both
   commands, without `cases/`. Each runs in a folder with only that file.
   Julia and R tests run in a Docker image. Choose one that both versions support.
4. Write the test. Say the rule in its name or first line. Put the arithmetic for the right number in a comment.
   Near zero, the default `pytest.approx` accepts differences up to 10⁻¹² even if you set a tight relative limit.
   For a purely relative check use `pytest.approx(expected, rel=limit, abs=0)`.
5. Check it from the root of this repository. This needs Bash, `timeout` from GNU
   coreutils and [the tools for your language](README.md#use-a-case-in-your-own-project):

   ```bash
   ./check-case cases/pandas-rolling-sem.py   # put your own file here
   ```

   It runs both commands and shows the failure next to the wrong value you wrote.
   Check that the number and sign match, even if the script says “Good”.
   The commands run with your own permissions, so read them first if the file is not yours.
6. Open a pull request with this one file, from a branch in your fork. GitHub shows
   you a [short form](.github/pull_request_template.md) to fill in. **That is all we need from you.**

You keep the credit. The commit stays in your name, and if you want we list your
name, with a link of your choice, in the README. If you used an AI tool, say so
in the pull request and check the number yourself. Tools are not listed as authors.
Your test falls under the [MIT licence](LICENSE), like the others.

## What we do then

On pushes and pull requests, [GitHub Actions](.github/workflows/checks.yml)
runs the scoring tests and `./check-case` on each Python test in `cases/`
and separately on the [worked example](judging/worked/interpolation.py).
The affected version must fail on an assertion and the repaired version
must pass. We check the other languages by hand.
CI also runs the [rule examples](docs/rules.md), rebuilds [cases.csv](docs/data.md)
and checks the published counts.

A separate [weekly check](.github/workflows/releases.yml) tries the latest
Python package and Boost releases. Its summary flags changes for review.
It never updates the tables. With write access, you can also start it
from **Actions → Check current releases → Run workflow**.

For every language we review the links, the arithmetic and whether the
assertion failed for the stated reason, including the number and its sign.
We try the rule on [random inputs](random/METHOD.md) with the repaired version. If it
fails, we say more exactly where it holds, or leave the case out and tell you why. We also
read the [old test](reasons/METHOD.md) and link the assertion and any fixture or marker
that decides what it checks. We distinguish our examples from the reporter’s
and [record](docs/contracts.md) conflicting examples or objections in the
project discussion. Then we
write the [`.case` file](docs/rules.md) that repeats the check on many inputs
and add the case to the index. To [update the data](docs/rules.md#case-index)
from the repository root, run `(cd scicheck && blood run scicheck.dataset.main) > cases.csv`.

## Other help

- **Is something here wrong?** [Tell us](../../issues/new?template=wrong-statement.yml).
  A rule that fails for an input inside its scope is the most useful report we can get.
- **Does a command not work?** [Tell us](../../issues/new?template=tool-problem.yml) what you ran and what came out.
- **Do you want to change the program?** It is written in Blood. [How to build and test it](docs/checker.md)

Link to other people's code and issues, do not copy them. Describe the
calculation, not the people. Report failures as plainly as successes.
