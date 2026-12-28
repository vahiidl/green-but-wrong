# What the trials showed

- [Write and run tests](run/). On 26 faulty functions, 56 of 63 early runs ended green, 29 without a warning. An expected failure can expose an error and still leave a run green. Counting those too, the matched comparison gave 15 catches in 44 plain runs and 30 in 44 later runs with instructions.
- [Suggest inputs](first-line/). Asking which input could go wrong exposed two fewer errors with GPT and the same number with Claude.
- [Judge warnings](RESULT.md). Adding a rule and a worked answer changed accuracy from 85.4% to 83.3%.

The first was a rehearsal. We ran the plain requests first and knew many
errors when writing the instructions, so the difference does not prove
the instructions helped. Neither earlier trial showed a clear benefit
from advice. See the [input](first-line/answers/) and [warning](raw/) replies.
Some follow-ups publish only parsed or redacted answers.

[Try your own advice](first-line/TRY.md) on six familiar cases, or
[judge twelve predictions](review/) with a calculator.

## How should we judge an expected result?

We tested how to score a prediction and its reason. A prediction stays
open if either reader cannot settle it from the supplied text.

| Change | Result |
|---|---|
| [Ask for one input and its result](expected/) | Too many unusable answers and reader disagreements. |
| [Ask for three](expected-three/) | Readers disagreed too often on two of six cases. |
| [Ask for a quote from the manual](quote/) | 36 of 72 predictions stayed open either way. |
| [Give judges written rules](promise/) | Readers left 17 of 144 predictions open, down from 46. |
| [Add five rules for judges](review/second/) | The same four questions stayed open for both readers. |

## What comes next

The [draft plan for fresh errors](advice/PLAN.md) explains how to select
cases, review the [tests agents write and run](run/PLAN.md) and decide
whether our instructions increased catches. The [simulation](power/)
shows which gains could be detected. Predicting without execution
remains a practice exercise.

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
