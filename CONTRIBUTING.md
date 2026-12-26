# Add a case

A case is a calculation that **returned a wrong number without an error** and
has been repaired. If you know one but have no time, open an issue with the
link to the fix. That already helps.

## What a case needs

1. **The error and its fix**, both public and linked. Never describe an error
   here that its maintainers have not heard about.
2. **A rule** that must hold for anyone who knows the subject, without knowing
   the error. Example: "the standard error in a complete window equals its
   sample standard deviation divided by the square root of its size".
3. **The right number, worked out without the library**, in a comment.
4. **A test that runs alone**: `cases/<project>-<topic>.py`, `.cpp`, `.jl` or `.R`.
   Copy [this one](cases/pandas-rolling-sem.py). The header has links to the report and the fix, both
   versions, the wrong number and one command per version. Both commands must
   work in a folder that contains only that file. The first fails with the wrong
   number, the second passes.

Send these as a pull request. We can do the rest, or you can:

5. **A case file** with the same name ending in `.case`, which says where the
   rule holds. Copy [this one](cases/pandas-rolling-sem.case). The
   [rule reference](docs/rules.md) explains each line, and
   `./replay <project>-<topic>` runs it ([what you need](docs/checker.md)).
6. **What the old test did** with the wrong number, with a link to the line, and
   the smallest change to it that shows the error. Use the four answers from the
   [list of cases](cases/README.md). We ask a second reader before we count it.
7. **Random inputs** within the scope on the repaired version, 10,000 if they
   are quick ([method](random/METHOD.md), scripts in the same folder). If the rule fails,
   say more exactly where it holds, or leave the case out.
8. A row in the [list of cases](cases/README.md) under its kind of calculation and a note in
   `docs/candidates/`, also if the error did not reproduce.

## Rules

- Claim only what a run shows. Report failures as plainly as successes.
- Link to other people's code and issues. Do not copy them, and describe the
  calculation, not the people.
- If you used an AI tool, say so, and check the number yourself.
- One purpose per commit.

If you change the program itself, run `blood check`, `blood lint` and
`blood test` in `scicheck/`.
