# What the trials showed

Neither AI trial showed that advice helped. [Suggesting inputs](first-line/)
tested whether a model could expose an error. [Judging warnings](RESULT.md)
tested whether an explanation helped a model tell errors from false alarms.
Two AI agents selected and checked the [warnings](warnings/README.md).
See [reader 1](reader-1.md), [reader 2](reader-2.md) and the [explanations and sources](texts/sources.md).

We kept the [input](first-line/answers/) and [warning](raw/) replies.
Some follow-ups publish only parsed or redacted answers. Repeating a
request can give a [different result](first-line/repeat/).

## How should we judge an expected result?

[Try your own advice](first-line/TRY.md) with six public tasks and two judges.

These follow-ups tested the scoring method. An **open** prediction is
one that at least one reader could not settle from the supplied text.

- [Asking for one input](expected/) produced too many unusable answers
  and reader disagreements. The [three-input revision](expected-three/)
  met the limits on two new errors but missed them on two earlier ones.
- [Asking for a quote](quote/) left 36 of 72 predictions open either way.
  [Giving readers written promises](promise/) left 17 of 144 open
  against 46 without. All extra catches came from masked pixels.
- [Judge twelve predictions yourself](review/) or see what happened
  when we [gave readers five more rules](review/second/).

## Check the warning scores

Use Python 3 on Linux, from the repository root. Scoring checks the archived
requests and replies without Git or a model login.

1. Copy the `label,side` columns from [selected.csv](selected.csv) to
   `sides.csv` with header `warning,side`. Change `real` to `real error`
   and `false alarm` to `not a real error`.
2. Run `python3 judging/score.py sides.csv`. To test the schedule, pilot,
   retries and scoring, run `python3 -m unittest discover -s judging`.

The original text commit in the manifest is unavailable in a public
clone. [These public copies](https://github.com/vahiidl/green-but-wrong/tree/2cb394e4764a4215a677ff36227462762b2abd73/judging/texts)
without the final paragraphs reproduce all 96 request hashes. They appeared in the
public history **after** the answers. The hashes verify content.
They cannot establish when the texts were fixed or whether guesses
were blind.

<details>
<summary>How the warning sessions ran</summary>

See [the plan](PLAN.md) and [the isolation check](ISOLATION.md).
For a new trial, use a separate clone and move `judging/raw` aside
first. Keep the original answers for scoring the published trial.
New sessions need both command line clients signed in and `TMPDIR`
set to a private scratch folder.

- `python3 judging/run.py pilot` uses only the two examples in the script. Both judges returned readable answers. We kept the wording.
- `python3 judging/run.py trial COMMIT --existing-tests include` reads both texts from the named Git commit. Use `omit` to remove the final paragraph about existing tests from both texts and the facts-only check.
- The runner shuffles all 432 judgements and 48 separate checks with seed 20261226. It runs up to four sessions at once. Run the same command again after a stop. A completed answer stays in place. A failed command stops the run. Only an unreadable reply gets a second attempt, saved separately.
- `raw/manifest.json` records the full text commit, the setting, the seed and a SHA-256 checksum of each exact UTF-8 request. The two models and all repeats use the same request for a given warning and version. Both resuming and scoring check the manifest.

Commit new answers before scoring them.

</details>

## Reading the scores

Accuracy is a fraction. Differences and their intervals are in percentage points. Confidence is the mean reported percentage among readable answers, also split by whether the answer was right. A second unreadable reply scores zero and has no verdict or confidence.

We draw as many projects as there are in the sample, with replacement. Each draw keeps all warnings of the project. The interval uses the 2.5th and 97.5th percentiles. The exact two-sided permutation test flips the differences of all warnings from a project together. It counts ties as extreme.

The sensitivity check drops a warning for both models if any of its 18 main replies says it was recognised. The facts-only check excludes nothing. The project score assigns each project its more frequent side in this sample. It is the highest accuracy possible with one fixed verdict per project, fitted and scored on the same warnings.
