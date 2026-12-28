# What the trials showed

[Try your own advice](first-line/TRY.md) on six familiar cases, or
[judge twelve predictions](review/) with a calculator.

Neither AI trial showed a clear benefit. One asked models to
[suggest inputs](first-line/) that would expose errors. The other asked
them to [tell real errors from false alarms](RESULT.md).
We kept the [input](first-line/answers/) and [warning](raw/) replies.
Some follow-ups publish only parsed or redacted answers.

## How should we judge an expected result?

We tested how to score a prediction and its reason. A prediction stays
open if either reader cannot settle it from the supplied text.

| Change | Result |
|---|---|
| [Ask for one input and its result](expected/) | Too many unusable answers and reader disagreements. |
| [Ask for three](expected-three/) | Met the limits on two new errors but missed them on two earlier ones. |
| [Ask for a quote from the manual](quote/) | 36 of 72 predictions stayed open either way. |
| [Give judges written rules](promise/) | 17 of 144 stayed open against 46 without. All extra catches came from masked pixels. |
| [Add five rules for judges](review/second/) | The same four questions stayed open for both readers. |

## What comes next

A stronger comparison needs fresh errors kept out of the examples and the
same task with and without advice. Ask for three different inputs, each
with a prediction and reason.
A catch must reject the old result and accept the repair. Outside reviewers
should check the arithmetic and the [function's promise](worked/) without
seeing which advice was given.

In a [simulation](power/), 24 cases usually detected a gain of 25 percentage
points under the middle assumptions but missed most gains of ten points.
Twelve people could pilot the tasks.

## Check the warning scores

From the repository root on Linux, run `python3 judging/score.py judging/selected.csv`.
It checks the archived requests and replies offline. For the tests run
`python3 -m unittest discover -s judging`.

Two AI agents [selected the warnings](warnings/README.md). The original
text commit in the manifest is unavailable in a public clone. Without
their final paragraphs, [the public copies](https://github.com/vahiidl/green-but-wrong/tree/2cb394e4764a4215a677ff36227462762b2abd73/judging/texts)
reproduce all 96 request hashes. They appeared **after** the answers.
The hashes verify content but cannot establish timing or blinding.

<details>
<summary>How the warning sessions ran</summary>

See [the plan](PLAN.md), [sources](texts/sources.md) and [isolation check](ISOLATION.md).
For a new trial, use a separate clone and move `judging/raw` aside first.
Sign in to both command line clients and set `TMPDIR` to a private folder.

- `python3 judging/run.py pilot` uses the two examples in the script. Both judges returned readable answers. We kept the wording.
- `python3 judging/run.py trial COMMIT --existing-tests include` reads both texts from the named commit. Use `omit` to drop the final paragraph about existing tests from both texts and the facts-only check.
- The runner shuffles 432 judgements and 48 separate checks with seed 20261226. It runs up to four sessions at once. A failed command stops the run. Repeat the command to resume. Only an unreadable reply gets a second attempt, saved separately.
- Resuming and scoring both check `raw/manifest.json` for the text commit, setting, seed and SHA-256 hash of each UTF-8 request. Both models and all repeats get the same request per warning and version.

Commit answers before scoring. For separate labels, pass a CSV with
columns `warning,side` and verdicts `real error` or `not a real error`.

</details>

<details>
<summary>Reading the scores</summary>

Accuracy is a fraction. Differences and intervals are in percentage points.
Confidence is the mean reported percentage among readable answers, also split by correctness.
A second unreadable reply scores zero with no verdict or confidence.

We resample whole projects with replacement, keeping the project count
fixed. The interval uses the 2.5th and 97.5th percentiles. The exact
two-sided test flips all differences in a project together and includes ties.

One report of recognition in 18 main replies drops the warning for both
models in the sensitivity check. The facts-only check excludes nothing.
The project score uses each project's majority verdict in this sample.

</details>
