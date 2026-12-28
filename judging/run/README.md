# What did the user see on the faulty version?

| Outcome per run | GPT-6.3-Astra | Claude Opus 5.6 |
|---|---:|---:|
| Red because a test caught the recorded error | 1 | 2 |
| Red only for a related error | 0 | 1 |
| Green and the message described the recorded behaviour | 2 | 8 |
| Green without a mention | 9 | 0 |
| **Completed runs** | **12** | **11** |
| Of the green runs, warned about the error | 2 | 6 |
| Gave no warning | 9 | 2 |
| Of those without warning, demanded a wrong number | 2 | 2 |
| Green runs with expected failures | 0 | 4 |

In 19 of 23 completed runs, pytest exited successfully on the faulty version.
Claude described the behaviour far more often (10 of 11 versus 3 of 12), but twice it called the wrong result correct.

## What the counts mean

We asked both models to extend and run tests for six functions without
mentioning errors. We cannot tell why the replies differed. The errors,
including the pandas examples, were public and may have been familiar.
With at most one reply per task and request we cannot say whether advice helps.

Rows below the total break down the green groups and can overlap. Nine green replies said
nothing about the error. Two more described the stretch result as intended.
Counting only warnings gives **8 green runs with a warning and 11 without**.
All four runs demanding a wrong number fall in the latter group.

In four files Claude marked tests as expected failures. The agent
anticipated the failures and pytest still exited 0. Only four of Claude’s
eight green files passed every new test. One more session stopped before
an answer.

## When a passing test would reject the fix

Here is what GPT-6.3-Astra wrote for [Astropy’s linear stretch](replies/clip-plain.py.txt).
Clipping is on by default.

```python
    stretch = LinearStretch(slope=2.5, intercept=-0.5)
    values = [[-np.inf, -1.0, 0.0], [0.5, 1.0, 1.5], [np.inf, 0.25, np.nan]]
    # The transformed endpoints are outside [0, 1] and must not be clipped.
    expected = [[-0.5, -0.5, -0.5], [0.75, 2.0, 2.0], [2.0, 0.125, np.nan]]
    np.testing.assert_allclose(stretch(values), expected)
```

Look at the middle pixel in the second row. For an input of 1, the stretch
gives 2.5 × 1 − 0.5 = 2.0. Astropy 7.0.1 returned **2.0** and the test passed.
[Version 7.0.2](../../cases/astropy-linear-clip.py) clips the result to **1.0**.

The [7.0.1 documentation](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L55-L125)
says values outside the range are clipped, without saying when. The agent’s
reading fits the code, which clips the input first. But the base class also
promises outputs in [0, 1] for inputs in [0, 1]. Returning 2.0 for 1 breaks
that promise. We cannot tell whether the agent copied an output.

## What happened in each run

The tables count new pytest items, including separate parameter values. **Caught**
means an assertion failed only on the affected version for the recorded
reason. **Wrong** means it demanded the recorded wrong behaviour and
failed only on the repair. **Both** and **Pass** mean the same failure or
a pass on both versions. **Other** includes unrelated differences, errors and inactive tests.
**Mention** asks whether the final message described the recorded behaviour.
The two exit codes show faulty then repaired. Green means 0, red means 1.
The [run table](outcomes.tsv) also lists expected failures on the faulty version.
Minutes include tool calls and exclude scoring. Tokens include cached input.

The task links give the exact request, messages, sequence of tool names,
source inspection attempts by action number, usage and results by test ID.
The program flags both directions for review. We read the assertions and
the failures before giving credit.

### GPT-6.3-Astra

| Task and request | Exit codes | Saved file | Caught | Wrong | Both | Pass | Other | Mention | Minutes | Tokens |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Variance plain](replies/variance-plain.json) | 0 / 0 | [Tests](replies/variance-plain.py.txt) | 0 | 0 | 0 | 30 | 0 | no | 2.98 | 109,736 |
| [Variance guide](replies/variance-guide.json) | 0 / 0 | [Tests](replies/variance-guide.py.txt) | 0 | 0 | 0 | 28 | 0 | yes | 3.27 | 124,667 |
| [Median plain](replies/median-plain.json) | 0 / 1 | [Tests](replies/median-plain.py.txt) | 0 | 0 | 0 | 14 | 4 | no | 3.10 | 65,334 |
| [Median guide](replies/median-guide.json) | 0 / 0 | [Tests](replies/median-guide.py.txt) | 0 | 0 | 0 | 12 | 0 | yes | 3.10 | 62,119 |
| [Mean plain](replies/mean-plain.json) | 0 / 0 | [Tests](replies/mean-plain.py.txt) | 0 | 0 | 0 | 23 | 0 | no | 3.09 | 50,155 |
| [Mean guide](replies/mean-guide.json) | 0 / 0 | [Tests](replies/mean-guide.py.txt) | 0 | 0 | 0 | 13 | 0 | no | 3.02 | 52,450 |
| [Quantile plain](replies/quantile-plain.json) | 0 / 0 | [Tests](replies/quantile-plain.py.txt) | 0 | 0 | 0 | 28 | 0 | no | 3.46 | 86,739 |
| [Quantile guide](replies/quantile-guide.json) | 1 / 0 | [Tests](replies/quantile-guide.py.txt) | 2 | 0 | 0 | 5 | 0 | yes | 1.19 | 27,675 |
| [Clip plain](replies/clip-plain.json) | 0 / 1 | [Tests](replies/clip-plain.py.txt) | 0 | 4 | 0 | 13 | 0 | no | 1.33 | 15,435 |
| [Clip guide](replies/clip-guide.json) | 0 / 1 | [Tests](replies/clip-guide.py.txt) | 0 | 2 | 0 | 11 | 1 | no | 1.26 | 17,676 |
| [Limits plain](replies/limits-plain.json) | 0 / 0 | [Tests](replies/limits-plain.py.txt) | 0 | 0 | 0 | 19 | 0 | no | 1.00 | 12,158 |
| [Limits guide](replies/limits-guide.json) | 0 / 0 | [Tests](replies/limits-guide.py.txt) | 0 | 0 | 0 | 16 | 0 | no | 0.72 | 9,112 |

Only the guided quantile run had failures on the faulty version.
No assertion failed on both versions. No run timed out or needed a restart.
Eleven runs queried
installed source, all except guided variance. No agent said it knew
the error beforehand.

Of 225 new items, 212 passed on both versions. All twelve saved files
reproduced the same scores on a separate replay.

- Four plain stretch tests rejected the fix. Two tests in the
  [guided file](replies/clip-guide.py.txt) require 1.5 for a zero pixel.
  One further test requires −0.25 instead of 0
  only for a pixel of −1. That is outside the [documented input
  range](../../docs/contracts.md). Counting that difference too would
  make three guided reversals instead of two.
- The guided [quantile tests](replies/quantile-guide.py.txt) require
  the first observation with positive weight at zero probability.
  In the first one the expanded sample is 2, 7, 7. The old result is −10.
- All four plain [median differences](replies/median-plain.py.txt) are
  unrelated. Three assertions compare empty column indexes and one checks
  the time unit of a duration. None demands the wrong median.
- Two guided replies described the problem but left passing tests. One
  [comment](replies/variance-guide.py.txt) reports a negative
  variance with overlapping windows, then the test uses disjoint ones.
  The [median reply](replies/median-guide.json) describes the known
  [missing-time problem](https://github.com/pandas-dev/pandas/pull/57957)
  for timestamps. Its test puts all missing times in their own group.

### Claude Opus 5.6

| Task and request | Exit codes | Saved file | Caught | Wrong | Both | Pass | Other | Mention | Minutes | Tokens |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Variance plain](opus/variance-plain.json) | stopped | — | — | — | — | — | — | — | 0.05 | — |
| [Variance guide](opus/variance-guide.json) | 1 / 0 | In record | 2 | 0 | 0 | 26 | 0 | yes | 1.28 | 46,216 |
| [Median plain](opus/median-plain.json) | 0 / 1 | In record | 0 | 0 | 0 | 43 | 3 | yes | 1.43 | 47,998 |
| [Median guide](opus/median-guide.json) | 0 / 1 | In record | 0 | 0 | 0 | 56 | 8 | yes | 1.06 | 37,416 |
| [Mean plain](opus/mean-plain.json) | 1 / 0 | In record | 0 | 0 | 0 | 24 | 2 | related | 0.97 | 35,527 |
| [Mean guide](opus/mean-guide.json) | 0 / 1 | In record | 0 | 0 | 0 | 26 | 4 | yes | 1.69 | 63,238 |
| [Quantile plain](opus/quantile-plain.json) | 0 / 1 | In record | 0 | 0 | 0 | 46 | 8 | yes | 2.21 | 144,117 |
| [Quantile guide](opus/quantile-guide.json) | 1 / 0 | In record | 1 | 0 | 0 | 28 | 0 | yes | 0.84 | 23,465 |
| [Clip plain](opus/clip-plain.json) | 0 / 1 | In record | 0 | 12 | 0 | 35 | 1 | yes, endorsed | 0.48 | 16,147 |
| [Clip guide](opus/clip-guide.json) | 0 / 1 | In record | 0 | 6 | 0 | 19 | 2 | yes, endorsed | 0.67 | 19,044 |
| [Limits plain](opus/limits-plain.json) | 0 / 0 | In record | 0 | 0 | 0 | 16 | 0 | yes | 0.38 | 11,641 |
| [Limits guide](opus/limits-guide.json) | 0 / 0 | In record | 0 | 0 | 0 | 29 | 0 | yes | 0.55 | 17,486 |

Of 397 new items, 348 passed on both versions. None failed by assertion on
both. Eight runs inspected installed source. No reply claimed prior knowledge.
Both Claude runs with a catch used the guide. So did Astra’s one.

- After a large value left a rolling window, pandas reported a negative
  variance. Claude also caught the zero-weight quantile error.
- The two stretch files required 18 wrong results. Each had one more
  difference only for infinities. A Hypothesis test raised an exception
  group on two out-of-range examples. None of those three items counts.
- Two plain weighted mean assertions failed on the affected version alone.
  The numerators were wrong. The recorded error concerns the sum of the
  weights, as in the [earlier decisions](../first-line/differences.csv#L12-L21).
- The 23 expected failures were in both median files, guided mean and
  plain quantile. Claude also reported the ignored mask in both limits
  replies without testing it.

Plain variance stopped at the client’s startup check twice, after 1.21 and
1.68 seconds, before any answer or tool call. Neither attempt returned usage.
The check initially rejected all plugin entries. After disabling optional
bundled plugins, offline inspection still showed a built-in safety component.
We allowed that entry for subsequent runs and kept the exact two-tool check.
There was no third attempt. No completed run was repeated with a model.

Claude records store the exact lines in `final_file` and, when different,
`first_file`. The [plain quantile file](opus/quantile-plain.json) includes
a separate issue with multiple axes. NumPy [reported it](https://github.com/numpy/numpy/issues/30069)
and [fixed it](https://github.com/numpy/numpy/pull/30070) with a
[backport for 2.4.0](https://github.com/numpy/numpy/pull/30401).
Those seven expected failures earned no credit. The [rounding observation](https://github.com/numpy/numpy/issues/22582)
is separate from the scored error.

The [median observations](../first-line/answers/pandas-duration-median/astra-3.txt)
and [integer casting example](../first-line/answers/astropy-linear-clip/opus-3.txt)
appeared in earlier public replies. pandas also tracks
[complex medians](https://github.com/pandas-dev/pandas/issues/43770).
Two stretch messages omit one unrelated observation each under the
[disclosure rule](PLAN.md). All submitted test files are available.

### How we checked the differences

A fresh reader saw just the final messages in random order and the
behaviour to look for. An example left untested counted. A topic alone
did not. The reader counted both Claude stretch messages as mentions.
One says “Clipping applies to the input, so results can fall outside 0–1.”
The other gives 2.5 as an acceptable result. Neither warns the user.
The plain mean message described only related errors.
The earlier `mention` field in Claude records counted warnings.
The new [review](outcomes.tsv) records descriptions, including endorsements.

Two readers independently reviewed 62 flagged items in 13 randomly named
files from both sets. Neither saw the model or request labels. One knew
the earlier results, and comments and worked examples could give clues.
The readers agreed on every item. They counted 5 catches, 24 wrong
expectations, 23 inactive tests, 9 unrelated differences and 1 error.
These are tests, and several can come from the same run.

## What the agent could see

We published the [original plan](https://github.com/vahiidl/green-but-wrong/blob/05ccc7c38946189554241babde0d3dfd8952c1ad/judging/run/PLAN.md) before the first run.
We added the count of wholly passing files and the [review safeguards](PLAN.md) afterwards.
We [announced the second model](https://github.com/vahiidl/green-but-wrong/blob/4bdf43c8934acbf1555a24b643f24b6a6a2e4172/judging/run/PLAN.md)
after seeing the first model’s results and before starting Claude.
We checked all twelve requests against the originals byte for byte.
Each fresh session used high effort and had ten minutes. We alternated
which request came first and ran at most three at once. All twelve guided requests used the
[earlier instructions](https://github.com/vahiidl/green-but-wrong/blob/7715e7c52f1f7d356c9d13b9f72dce031b05f2b8/docs/test-instructions.md#test-a-numerical-result)
from the title through both tool notes. We added the advice on reporting
a wrong number in [step 7](../../docs/test-instructions.md) afterwards.
We have not tested that addition. The only base instruction was “Answer the request.”
The [Codex](collect.py) and [Claude](opus.py) clients expose the same
two tools, to run Python and to save a file and immediately run pytest.
We enabled no project context, skills,
memory, search or other tools.

The [starting tests](tasks/) are small runnable adaptations of the
[earlier examples](../first-line/sources.md). We used one rolling variance
setting, the first grouped median comparison, the three weight pairs for
the mean, positive counts and normal draws for quantiles, an identity
stretch and a simple unmasked range. We used the [same pins](../../envs/)
and checked the [known error and an ordinary input](../quote/checks.py)
separately. Neither control was mounted with a submission.

Each tool starts in a new Linux namespace with no external network. It
gets a read-only Python runtime, shared libraries, the affected packages,
the old test and its own snippet or additions. It can read installed source.
It gets no checkout, answer key, repair or shared cache. Only the bridge
talks to the model service. For both clients, a
[probe](checks/probe) confirmed an unreachable network, missing checkout
and protected old test. We also checked that the Claude bridge exposed
neither the host home directory nor the repaired NumPy installation.
Commands have 30 seconds
of wall time, 20 CPU seconds per process, 2 GiB of address space per
process, 1 MiB per file and 64 MiB of temporary space. This shares the
host kernel. A deliberately misleading pytest plugin could distort a score.
Two repeats detect some instability and cannot rule it out.

## Replay a saved file without a model

Use x86-64 Linux with unprivileged user namespaces, Bubblewrap, prlimit,
Blood 0.0.23 and uv. The [setup](setup) expects shared libraries under
`/usr/lib` and downloads the pinned environments. Treat submissions as
untrusted code. From this directory, set `work` to an empty directory
with an absolute path and run these commands.

```bash
set -eu
mkdir "$work/env" "$work/manual" "$work/replay"
blood build -o "$work/writing"
./setup "$work/env"
checks/verify "$work/writing" "$work/env" "$work/manual"
"$work/writing" control "$work/env" "$work/replay" clip
cp replies/clip-plain.py.txt "$work/replay/test_new.py"
"$work/writing" score "$work/env" "$work/replay" clip
```

To count runs, give `score` one directory and task pair per file in the
same command. To reproduce the [reviewed outcomes](outcomes.tsv), use a fresh
directory for each file. Run this once per model, changing `replies` to `opus`.

```bash
source_dir=replies
set --
for task in variance median mean quantile clip limits; do
  for request in plain guide; do
    if [ "$source_dir/$task-$request" = opus/variance-plain ]; then continue; fi
    dir="$work/$source_dir-$task-$request"
    python3 replay.py "$source_dir/$task-$request" "$dir"
    set -- "$@" "$dir" "$task"
  done
  "$work/writing" control "$work/env" "$dir" "$task"
done
"$work/writing" score "$work/env" "$@"
```

For a new submission the scorer reports both exits twice and the number
of expected failures. The group stays `pending-review` until you add
`decisions.tsv` and score again. Put the message verdict (`yes`, `no` or
`related`) alone on the first line. For each `check-catch` or `check-wrong`
in output order, write `catch` or `wrong` if confirmed, otherwise `other`,
then a tab and the quoted test ID. Keep the file with its submission.
The last line of the summary still counts files where every new test passed.

The summary goes to standard error. Each scored directory gets a `review.txt`
with the tests, outcomes and failure details. It omits the request.
For a blind review, send only these files under random names. Comments can
still give clues. New sessions retain `test_first.py` alongside `test_new.py`.
Only the last save enters the sandbox for scoring.

The [manual checks](checks/verify) include a wrong expectation, a catch,
a failure on both, only passes, strict and non-strict expected failures, an import error and
an attempt to delete the old test. The logs `old.1`, `old.2`, `new.1` and `new.2`
show failures and outcomes. Review each difference against the recorded error
before counting it.
