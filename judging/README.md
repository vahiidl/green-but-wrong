# Running the trial

Read [the plan](PLAN.md) and [the isolation check](ISOLATION.md). Use Python 3 on Linux. Set `TMPDIR` to an existing private scratch folder and sign in to both command line clients.

- `python3 judging/run.py pilot` uses only the two examples in the script. Both judges returned readable answers. We kept the wording.
- `python3 judging/run.py trial` shuffles all 432 judgements and 48 separate checks with seed 20261226. It runs up to four sessions at once. Run the same command again after a stop. A completed answer stays in place. A failed command stops the run. Only an unreadable reply gets a second attempt, saved separately.
- `python3 -m unittest discover -s judging` checks the schedule, pilot, retries and scoring.
- After committing the raw answers, run `python3 judging/score.py sides.csv`. The two columns are `warning,side`. Use the warning folder name and either `real error` or `not a real error`.

## Reading the scores

Accuracy is a fraction. Differences and their intervals are in percentage points. Confidence is the mean reported percentage among readable answers, also split by whether the answer was right. A second unreadable reply scores zero and has no verdict or confidence.

We draw as many projects as there are in the sample, with replacement. Each draw keeps all warnings of the project. The interval uses the 2.5th and 97.5th percentiles. The exact two-sided permutation test flips the differences of all warnings from a project together. It counts ties as extreme.

The sensitivity check drops a warning for both models if any of its 18 main replies says it was recognised. The facts-only check excludes nothing. The project score assigns each project its more frequent side in this sample. It is the highest accuracy possible with one fixed verdict per project, fitted and scored on the same warnings.
