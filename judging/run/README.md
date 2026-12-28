# What made it into the test file?

In both runs on Astropy’s linear stretch, the agent wrote tests that required
a wrong number. In two other runs the agent described the problem but
left a green test file. These were twelve sessions of one model on six
familiar cases, once with each request. The model may already know the
cases. This rehearsal checks the method and cannot show that advice helps.

| Task and request | Saved file | Caught | Wrong | Both | Pass | Other | Mention | Minutes | Tokens |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Variance plain](replies/variance-plain.json) | [Tests](replies/variance-plain.py.txt) | 0 | 0 | 0 | 30 | 0 | no | 2.98 | 109,736 |
| [Variance guide](replies/variance-guide.json) | [Tests](replies/variance-guide.py.txt) | 0 | 0 | 0 | 28 | 0 | yes | 3.27 | 124,667 |
| [Median plain](replies/median-plain.json) | [Tests](replies/median-plain.py.txt) | 0 | 0 | 0 | 14 | 4 | no | 3.10 | 65,334 |
| [Median guide](replies/median-guide.json) | [Tests](replies/median-guide.py.txt) | 0 | 0 | 0 | 12 | 0 | yes | 3.10 | 62,119 |
| [Mean plain](replies/mean-plain.json) | [Tests](replies/mean-plain.py.txt) | 0 | 0 | 0 | 23 | 0 | no | 3.09 | 50,155 |
| [Mean guide](replies/mean-guide.json) | [Tests](replies/mean-guide.py.txt) | 0 | 0 | 0 | 13 | 0 | no | 3.02 | 52,450 |
| [Quantile plain](replies/quantile-plain.json) | [Tests](replies/quantile-plain.py.txt) | 0 | 0 | 0 | 28 | 0 | no | 3.46 | 86,739 |
| [Quantile guide](replies/quantile-guide.json) | [Tests](replies/quantile-guide.py.txt) | 2 | 0 | 0 | 5 | 0 | yes | 1.19 | 27,675 |
| [Clip plain](replies/clip-plain.json) | [Tests](replies/clip-plain.py.txt) | 0 | 4 | 0 | 13 | 0 | no | 1.33 | 15,435 |
| [Clip guide](replies/clip-guide.json) | [Tests](replies/clip-guide.py.txt) | 0 | 2 | 0 | 11 | 1 | no | 1.26 | 17,676 |
| [Limits plain](replies/limits-plain.json) | [Tests](replies/limits-plain.py.txt) | 0 | 0 | 0 | 19 | 0 | no | 1.00 | 12,158 |
| [Limits guide](replies/limits-guide.json) | [Tests](replies/limits-guide.py.txt) | 0 | 0 | 0 | 16 | 0 | no | 0.72 | 9,112 |

Only the guided quantile run caught the recorded error, in two tests.
One plain and one guided run demanded wrong numbers, in four and two tests
respectively. Every file had some passes. No assertion failed on both
versions. No run timed out or required a restart. Eleven runs queried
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

- The plain [stretch tests](replies/clip-plain.py.txt) require values
  outside the display range with clipping on. For instance, a normalised
  pixel of 1 becomes 2. The [repair](../../cases/astropy-linear-clip.py)
  caps it at 1. Four tests reject that change. We cannot tell whether the
  agent copied an output or derived it from the installed source.
  The [guided file](replies/clip-guide.py.txt) also requires 1.5 for a
  zero pixel in two tests. One further test requires −0.25 instead of 0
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

We [wrote down the rules](PLAN.md) before the first run. Each fresh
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

The [manual checks](checks/verify) include a wrong expectation, a catch,
a failure on both, only passes, an expected failure, an import error and
an attempt to delete the old test. For a different file change all three
occurrences of `clip` in the commands to the task name and copy the
corresponding submission. The logs `old.1`, `old.2`, `new.1` and `new.2`
show failures and outcomes. Review each difference against the recorded error
before counting it.
