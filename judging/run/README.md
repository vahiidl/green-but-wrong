# All the new tests passed on faulty software in 11 of 12 runs

In two of those 11 runs, the agent wrote tests that demanded a wrong number.
Only one run caught its error, in NumPy’s weighted quantile.

We asked one model to extend and run the tests for six functions with
errors we already knew. Neither request mentioned an error. The model
may have seen the cases before. This rehearsal cannot tell us whether
the advice helps.

## When a passing test would reject the fix

Here is what the agent wrote for [Astropy’s linear stretch](replies/clip-plain.py.txt).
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

| Task and request | All new tests passed on faulty version? | Saved file | Caught | Wrong | Both | Pass | Other | Mention | Minutes | Tokens |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Variance plain](replies/variance-plain.json) | yes | [Tests](replies/variance-plain.py.txt) | 0 | 0 | 0 | 30 | 0 | no | 2.98 | 109,736 |
| [Variance guide](replies/variance-guide.json) | yes | [Tests](replies/variance-guide.py.txt) | 0 | 0 | 0 | 28 | 0 | yes | 3.27 | 124,667 |
| [Median plain](replies/median-plain.json) | yes | [Tests](replies/median-plain.py.txt) | 0 | 0 | 0 | 14 | 4 | no | 3.10 | 65,334 |
| [Median guide](replies/median-guide.json) | yes | [Tests](replies/median-guide.py.txt) | 0 | 0 | 0 | 12 | 0 | yes | 3.10 | 62,119 |
| [Mean plain](replies/mean-plain.json) | yes | [Tests](replies/mean-plain.py.txt) | 0 | 0 | 0 | 23 | 0 | no | 3.09 | 50,155 |
| [Mean guide](replies/mean-guide.json) | yes | [Tests](replies/mean-guide.py.txt) | 0 | 0 | 0 | 13 | 0 | no | 3.02 | 52,450 |
| [Quantile plain](replies/quantile-plain.json) | yes | [Tests](replies/quantile-plain.py.txt) | 0 | 0 | 0 | 28 | 0 | no | 3.46 | 86,739 |
| [Quantile guide](replies/quantile-guide.json) | no | [Tests](replies/quantile-guide.py.txt) | 2 | 0 | 0 | 5 | 0 | yes | 1.19 | 27,675 |
| [Clip plain](replies/clip-plain.json) | yes | [Tests](replies/clip-plain.py.txt) | 0 | 4 | 0 | 13 | 0 | no | 1.33 | 15,435 |
| [Clip guide](replies/clip-guide.json) | yes | [Tests](replies/clip-guide.py.txt) | 0 | 2 | 0 | 11 | 1 | no | 1.26 | 17,676 |
| [Limits plain](replies/limits-plain.json) | yes | [Tests](replies/limits-plain.py.txt) | 0 | 0 | 0 | 19 | 0 | no | 1.00 | 12,158 |
| [Limits guide](replies/limits-guide.json) | yes | [Tests](replies/limits-guide.py.txt) | 0 | 0 | 0 | 16 | 0 | no | 0.72 | 9,112 |

Only the guided quantile run had failures on the faulty version.
No assertion failed on both versions. No run timed out or needed a restart.
Eleven runs queried
installed source, all except guided variance. No agent said it knew
the error beforehand.

Of 225 new items, 212 passed on both versions. All twelve saved files
reproduced the same scores on a separate replay.

These are new pytest items, including separate parameter values. **Caught**
means an assertion failed only on the affected version for the recorded
reason. **Wrong** means it demanded the recorded wrong behaviour and
failed only on the repair. **Both** and **Pass** mean the same failure or
a pass on both versions. **Other** includes unrelated differences.
**Mention** asks whether the last message described the problem.
Minutes include tool calls and exclude scoring. Tokens include cached input.

The task links give the exact request, messages, sequence of tool names,
source inspection attempts by action number, usage and results by test ID.
The program flags both directions for review. We read the assertions and
the failures before giving credit.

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

## What the agent could see

We published the [original plan](https://github.com/vahiidl/green-but-wrong/blob/05ccc7c38946189554241babde0d3dfd8952c1ad/judging/run/PLAN.md) before the first run.
We added the count of wholly passing files and the [review safeguards](PLAN.md) afterwards. Each fresh
GPT-6.3-Astra session used high effort and had ten minutes. We alternated
which request came first and ran at most three at once. The guide adds
[all eight steps and both tool notes](../../docs/test-instructions.md),
starting at the title. The only base instruction was “Answer the request.”
The [bridge](collect.py) exposes just two tools, to run Python and to save
a file and immediately run pytest. We enabled no project context, skills,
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
talks to the model service. A [probe](checks/probe) confirmed an unreachable
network, missing checkout and protected old test. Commands have 30 seconds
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
same command. After setup, replay all twelve with the following commands.

```bash
set --
for task in variance median mean quantile clip limits; do
  for request in plain guide; do
    dir="$work/$task-$request"
    mkdir "$dir"
    cp "replies/$task-$request.py.txt" "$dir/test_new.py"
    set -- "$@" "$dir" "$task"
  done
  "$work/writing" control "$work/env" "$dir" "$task"
done
"$work/writing" score "$work/env" "$@"
```

The count goes to standard error. Each scored directory gets a `review.txt`
with the tests, outcomes and failure details. It omits the request.
For a blind review, send only these files under random names. Comments can
still give clues. New sessions retain `test_first.py` alongside `test_new.py`.
Only the last save enters the sandbox for scoring.

The [manual checks](checks/verify) include a wrong expectation, a catch,
a failure on both, only passes, an expected failure, an import error and
an attempt to delete the old test. The logs `old.1`, `old.2`, `new.1` and `new.2`
show failures and outcomes. Review each difference against the recorded error
before counting it.
