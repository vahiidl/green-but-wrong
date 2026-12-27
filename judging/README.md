# Running the trial

We tested [asking for a sentence from the manual](quote/) and then
[giving judges a written promise](promise/) for the same predictions.

To practise judging a proposed test by hand, use the
[independent review packet](review/). The instructions below cover the warning trial.

Read [the plan](PLAN.md) and [the isolation check](ISOLATION.md). Use Python 3 on Linux. Scoring uses the archived texts and replies. It checks every request hash without Git or a model login. To run new sessions, set `TMPDIR` to an existing private scratch folder and sign in to both command line clients.

- `python3 judging/run.py pilot` uses only the two examples in the script. Both judges returned readable answers. We kept the wording.
- `python3 judging/run.py trial COMMIT --existing-tests include` reads both texts from the named Git commit. Use `omit` to remove the final paragraph about existing tests from both texts and the facts-only check.
- The runner shuffles all 432 judgements and 48 separate checks with seed 20261226. It runs up to four sessions at once. Run the same command again after a stop. A completed answer stays in place. A failed command stops the run. Only an unreadable reply gets a second attempt, saved separately.
- `raw/manifest.json` records the full text commit, the setting, the seed and a SHA-256 checksum of each exact UTF-8 request. The two models and all repeats use the same request for a given warning and version. Both resuming and scoring check the manifest.
- `python3 -m unittest discover -s judging` checks the schedule, pilot, retries and scoring.
- After committing the raw answers, copy the `label,side` columns from [selected.csv](selected.csv) to `sides.csv` with header `warning,side`. Change `real` to `real error` and `false alarm` to `not a real error`. Run `python3 judging/score.py sides.csv`.

## Reading the scores

Accuracy is a fraction. Differences and their intervals are in percentage points. Confidence is the mean reported percentage among readable answers, also split by whether the answer was right. A second unreadable reply scores zero and has no verdict or confidence.

We draw as many projects as there are in the sample, with replacement. Each draw keeps all warnings of the project. The interval uses the 2.5th and 97.5th percentiles. The exact two-sided permutation test flips the differences of all warnings from a project together. It counts ties as extreme.

The sensitivity check drops a warning for both models if any of its 18 main replies says it was recognised. The facts-only check excludes nothing. The project score assigns each project its more frequent side in this sample. It is the highest accuracy possible with one fixed verdict per project, fitted and scored on the same warnings.
