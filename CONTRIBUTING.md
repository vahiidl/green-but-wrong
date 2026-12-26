# Add a case

A case is a calculation that **returned a wrong number without an error** and
has been repaired. If you know one but have no time, open an issue with the
link to the fix. That already helps.

## What a case needs

1. **The error and its fix**, both public and linked. One pull request that
   describes and repairs it is enough. Never describe an error
   here that its maintainers have not heard about.
2. **A rule** that must hold for anyone who knows the subject, without knowing
   the error. Example: "the standard error in a complete window equals its
   sample standard deviation divided by the square root of its size".
3. **The right number, worked out without the library**, in a comment.
4. **A test that runs alone**: `cases/<project>-<topic>.py`, `.cpp`, `.jl` or `.R`.
   Copy [this one](cases/pandas-rolling-sem.py). The header has links to the report and the fix, both
   versions, the wrong number and one command per version. Both commands must
   work in a folder that contains only that file. The first fails with the wrong
   number, the second passes. If the right number is close to zero, give
   `pytest.approx` an `abs=0` as well. Otherwise it accepts anything within 10⁻¹².

Send this one file as a pull request. **That is all we need from you.**

## What we add afterwards

You can do this too, but you do not have to.

- A `.case` file that says where the rule holds, so that `./replay` can run both
  versions on many inputs. Copy [this one](cases/pandas-rolling-sem.case). Each
  name after `run:` is a file in [envs/](envs/) with the pinned packages.
  [Every line explained](docs/rules.md) · [how to run it](docs/checker.md#replay-recorded-cases)
- [Random inputs](random/METHOD.md) within that scope on the repaired version. If
  the rule fails, the scope must say more exactly where it holds, or the case stays out.
- What the old test did with the wrong number, read by two readers separately,
  and the smallest change to it that shows the error ([method](reasons/METHOD.md)).
- A row in the [list of cases](cases/README.md), a note in
  [docs/candidates/](docs/candidates/) and the new totals.

## Rules

- Claim only what a run shows. Report failures as plainly as successes.
- Link to other people's code and issues. Do not copy them, and describe the
  calculation, not the people.
- If you used an AI tool, say so in the pull request, and check the number yourself.
- One purpose per commit.

If you change the program itself, run `blood check`, `blood lint` and
`blood test` in `scicheck/`.
