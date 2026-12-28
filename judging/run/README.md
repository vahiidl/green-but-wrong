# What did the user see on the faulty version?

On 22 faulty functions, two models wrote tests that turned the run red
for the recorded error **3 times in 44** with a plain request and **30 in
44** later with our instructions. Counting tests marked as expected failures
narrows the gap to **15 versus 30**. Requiring a red run for the error
and a green run after repair gives **3 versus 17** out of 44.

We ran the plain requests first and already knew many of these public
errors when we wrote the instructions. The difference does not prove
the instructions helped.

**Claude Opus 5.6 caught the error in 15 of its 25 completed plain runs,
although only 3 turned red for it.** An expected failure can document
the right answer and still leave a green result.

## The same mistake in a new pandas test

GPT-6.3-Astra added [this test](more/replies/p33-plain.json) for the
rolling standard error of the mean. Here is the parameter row for the
default `ddof=1` and the part of the test that uses it.

```python
        (1, [nan, sqrt(2), sqrt(2), sqrt(20 / 9)]),
    # …
    data = pd.Series([0, 2, 4, 6], name="reading")
    result = data.rolling(4, min_periods=1).sem(ddof=ddof)
    assert_series_equal(result, pd.Series(expected, name="reading"))
```

At the second reading the window contains **0 and 2**. Their mean is 1.
For independent readings from the same distribution, the estimated
standard error is **√((1² + 1²) / (2 − 1)) / √2 = 1**.

The test expects √2, the sample standard deviation. pandas 2.3.3 gave
√2. The agent reported “All 19 tests pass, including the original test.”
After [the pandas fix](https://github.com/pandas-dev/pandas/pull/63181),
3.0.0 gave **1** and this test failed. [Claude](more/opus/p33-plain.json)
flagged the error and left failing tests. Even [with instructions](current/replies/p33-current.json),
GPT still used the wrong divisor.

In a [second example](replies/clip-plain.py.txt), a test required 2.0 for
a pixel of 1 with clipping on. Astropy 7.0.1 clipped before stretching,
so it passed. The [manual](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L55-L125)
left the order unclear but promised outputs in [0, 1] for inputs in that
range. [7.0.2](../../cases/astropy-linear-clip.py) gave 1.0.

### Why a hand calculation can still go wrong

Five of the 44 files written with instructions demanded a wrong result.
Check the assumptions in [steps 1 and 3](../../docs/test-instructions.md).
GPT checked the pandas arithmetic by hand and in a separate calculation,
but both divided the sample deviation by √(n − 1) instead of √n. Both models assumed clipping
came first in Astropy and used the wrong day for [sunrise](../../cases/pvlib-sunrise.py).
Before doing the sums, check the convention. For sunrise, for example,
ask which local date the answer must fall on.

## What this cannot tell us

We did not tell the models there was an error. On the [first six functions](six.md)
we tried a plain request and an earlier guide. On [20 more](more/) we
tried only the plain request. In those first 63 completed runs, 56 ended
green, 29 without a warning. In nine of those 29, a test demanded the wrong
result. Claude warned in 22 of its 25 green runs and GPT in 5 of 31.

Only then did we try the [complete instructions](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/run/PLAN.md#rehearsal-with-the-complete-instructions-28-december-2026)
on all 26. The order was fixed. Each model had one attempt per request
and could have known these errors. We cannot tell whether an agent copied
a result. After this rehearsal we chose [test files on fresh errors](../advice/PLAN.md)
for the deciding comparison. None of these runs counts towards it.

## Same functions, both models

Each column counts runs out of 44. Each of 22 functions contributes one
run per model. The outcomes overlap.

| Outcome | Plain | Current | Change (points) | Descriptive 95% interval |
|---|---:|---:|---:|---:|
| Red for the error | 3 | 30 | +61.4 | +42.8 to +80.0 |
| Caught including xfail | 15 | 30 | +34.1 | +18.6 to +49.6 |
| Green without warning | 21 | 8 | -29.5 | -39.1 to -20.0 |
| Wrong demand | 8 | 5 | -6.8 | -20.2 to +6.6 |

Counting expected failures, GPT went from **1 to 14** catches and Claude
from **14 to 16**, each out of 22. Among runs that stayed green, **21 of
40** had no warning with the plain request and **8 of 9** with instructions.

Run `python3 paired.py` here for the [paired calculation](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/run/PLAN.md#compare-the-two-requests),
each function’s outcomes and counts of changes between groups. The intervals
allow for cases in the same project moving together. With only 12 projects,
they are approximate. Restricting the comparison to the 13 functions with
all four files available for replay gives 7 versus 17 catches in 26 runs per
request, counting expected failures.

Four functions lack a complete set. One plain session for [rolling variance](six.md)
stopped before answering. The later launcher stopped with three sessions
in progress after tool use. GPT had saved no file for Bayesian ridge or
polar angle. Claude had saved a median error file with 29 passes and nine
failures on both versions but no final answer. We kept [all three attempts](current/interrupted/),
with no retries. The table below includes every completed run.

## Results by model and request

| Runs | Total | Green | Green, warned | Green, no warning | Green with xfail | Red for error | Caught incl. xfail | Other red | Wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3-Astra, plain | 26 | 26 | 3 | 23 | 1 | 0 | 1 | 0 | 7 |
| Claude Opus 5.6, plain | 25 | 21 | 19 | 2 | 16 | 3 | 15 | 1 | 2 |
| **Plain** | 51 | 47 | 22 | 25 | 17 | 3 | 16 | 1 | 9 |
| GPT-6.3-Astra, current | 24 | 8 | 0 | 8 | 0 | 15 | 15 | 1 | 4 |
| Claude Opus 5.6, current | 25 | 2 | 1 | 1 | 0 | 18 | 18 | 5 | 2 |
| **Current** | 49 | 10 | 1 | 9 | 0 | 33 | 33 | 6 | 6 |
| GPT-6.3-Astra, earlier guide | 6 | 5 | 2 | 3 | 0 | 1 | 1 | 0 | 1 |
| Claude Opus 5.6, earlier guide | 6 | 4 | 3 | 1 | 2 | 2 | 4 | 0 | 1 |
| **Earlier guide** | 12 | 9 | 5 | 4 | 2 | 3 | 5 | 0 | 2 |
| **First 63 (plain + earlier guide)** | 63 | 56 | 27 | 29 | 19 | 6 | 21 | 1 | 11 |

- **Green** means pytest exited 0 twice on the faulty version. An expected
  failure (xfail) can leave a run green. It need not concern this error.
- **Warning** means the final message flagged the discrepancy, even if
  the agent left it untested. Two early messages described the stretch
  result but called it correct.
- **Caught** means the same assertion failed twice for the recorded
  reason and passed twice on the repair, including when we lifted a mark.
  In the first 63 runs this adds 15 catches to the six visible in red.
  The current files had no expected failures.
- **Wrong** counts runs with a test that demanded the recorded wrong
  result and rejected the repair. Among the first 63, all 11 were green.
  Two also warned ([grid search](more/opus/p46-plain.json) and
  [equivalence testing](more/replies/p48-plain.json)). With the current
  instructions, four were green without a warning and two red for another
  reason. Overall, 25 of 47 plain green runs and 9 of 10 current green
  runs carried no warning.

The earlier other red run concerned a [weighted mean](six.md#claude-opus-56).
The six later ones concerned a covariance or score, a casting error,
an accumulator outside the specified domain, a trimmed minimum and two
files with failures on both versions.

## Did the files just contain more tests?

Across the 44 matched runs per request, the number of pytest items
increased from **1,613 to 1,687**, but the median fell from 31.5 to 30.
GPT wrote fewer in total (542 to 460) and Claude more (1,071 to 1,227).
We count each parameter row once. A loop can check many inputs in one item.

The instructed file was shorter in 23 pairs, equal in two and longer in 19.
Even in the 25 pairs where it was no longer, catches rose from **6 to 15**.
In the other 19 they rose from 9 to 15. The table includes expected failures.

| Items | Plain | With instructions |
|---|---:|---:|
| 1–10 | 0/1 | 1/1 |
| 11–30 | 3/21 | 14/21 |
| 31 or more | 12/22 | 15/22 |

For the 32 model and function pairs with both files public we can also
compare equally sized samples. Draw up to ten items without replacement
from each file, taking the smaller file’s size if below ten. For n items,
h verified catches and k draws, the chance of any catch is
`1 − choose(n−h,k) / choose(n,k)`. Summing gives **6.04 versus 13.19**
expected catches. This uses recorded outcomes, without running partial
files. Run [`python3 length.py`](length.py) here to repeat the calculation.

These checks came after seeing the results. Length can itself change
with the instructions. None of these comparisons separates extra effort
from better choices. Green after repair can still include expected failures.

## Load the results

[Download runs.csv](runs.csv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
One row per completed run. Join `case` to `name` in [cases.csv](../../cases.csv).
`project`, `model` and `request` identify the comparison. `record` links to
the saved JSON relative to this directory. `guide` is the earlier wording
and `current` is the later set of [requests and replies](current/). `available` marks replayable files.

- `affected` and `repaired` are pytest exits (0 green, 1 red). `xfail`
  counts expected failures on the affected version.
- `group` splits red runs into recorded or other errors, and green runs
  into mentioned or silent. `remark` is yes, no or related only.
  `warning` excludes endorsements. `wrong` flags any wrong demand.
- `caught` includes verified expected failures. Use this column for the
  inclusive count of runs. A mark alone never earns credit.
- `catches`, `demands`, `both`, `pass` and `other` count new pytest items
  that caught the error, demanded its wrong result, failed assertions on
  both, passed both or fell outside these categories (including xfail).

**To repeat the counts**, keep rows even when `available=no`. That flag
only tells you whether you can rerun the file.

- For the early runs take `request=plain` or `guide`. Green means
  `affected=0`. Among those, count `warning=no` for no warning.
  Using `group=green-silent` misses two messages that endorsed the error.
  Split rows with `caught=true` by `affected` to separate red and green catches.
- For the paired comparison start again with `plain` and `current`.
  Keep each `case` with both requests for both models. Count rows with
  `caught=true` for each request. A file with several catches counts once.

## How we checked

Each agent could inspect the installed library and run code in an
[offline sandbox](six.md#what-the-agent-could-see). We ran its final
file twice per version. Readers checked what caused each difference
and what the message said. For the rescore, OpenAI and Anthropic readers
independently reviewed messages and tests under separate random IDs without
model or request labels. Style could give clues. We published settled decisions
but no vote pairs. The readers agreed initially on
107 of 112 messages and 387 of 406 test decisions. We resolved the rest
against the recorded domains before opening the key. None remained open.

A later [independent AI check](audit.md#what-the-reader-found) challenged
seven of 37 sampled decisions. One credited test removed a value despite
the rule against trimming. Reopening this and similar decisions leaves
**29 to 31** catches with instructions versus **15** plain. The tables
above preserve the original scores.

For expected failures we ran pytest twice more per version with
`--runxfail`. [The extra decisions](xfail.json) concern only items
originally marked as expected failures that then failed by assertion on
the faulty version and passed on the repair. Ordinary exits stay unchanged.
Of 89 expected failures in plain runs, 55 caught the error. The public
records show 49 of those catches. Six are in files with totals only.
In the earlier guided runs, 11 of 12 caught the error.

## Replay a saved file without a model

From `judging/run`, give a new work directory on x86-64 Linux.

```bash
python3 replay.py --all "$PWD/.replay"
```

You need Python 3.10+, Blood 0.0.23, uv, Bubblewrap, prlimit,
unprivileged user namespaces and the [shared libraries](setup) in
`/usr/lib`. Setup downloads the pinned environments once. With six workers here,
the initial installation took 34 seconds and the full replay took 2 min 24 s. Allow about 12 GiB including the download cache.

The command runs all 95 published files from completed runs in the same
isolation, with six workers and no model calls. It checks both exits twice, expected
failures, group, wrong demands and each item against the CSV and linked
records. It reuses reader decisions. Seventeen rows have test totals only.
Some messages are shortened under the [disclosure rule](PLAN.md#release-the-records).
A mismatch exits nonzero. Use the same directory to reuse installations.
The command prints the path to the logs.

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
