# What did the user see on the faulty version?

Two models extended tests for 26 Python functions with known errors.
In **56 of 63** completed runs the tests ended green. In 29 of those
the agent gave no warning, and in 9 of the 29 its tests demanded
the wrong result.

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
flagged the error and left failing tests.

In a [second example](replies/clip-plain.py.txt), a test required 2.0 for
a pixel of 1 with clipping on. Astropy 7.0.1 clipped before stretching,
so it passed. The [manual](https://github.com/astropy/astropy/blob/v7.0.1/astropy/visualization/stretch.py#L55-L125)
left the order unclear but promised outputs in [0, 1] for inputs in that
range. [7.0.2](../../cases/astropy-linear-clip.py) gave 1.0.

## What this cannot tell us

We did not tell the models there was an error. On the [first six functions](six.md)
we scheduled a plain and a guided request for each model. One plain session
stopped before answering. After seeing those results we tried
[20 more functions](more/) with the plain request alone. **37 of 40**
new runs ended green, 18 without a warning.

We used at most one reply per model, case and request. The errors were public
and could be familiar. Several cases share a [project](more/README.md#runs-by-project-including-the-first-six).
The totals describe these runs. They cannot tell us why the replies
differed or whether advice helped.

We cannot tell from a wrong expectation whether the agent copied a result.

## Results by model and request

| Runs | Total | Green | Green, warned | Green, no warning | Green with xfail | Caught | Other red | Wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3-Astra, plain | 26 | 26 | 3 | 23 | 1 | 0 | 0 | 7 |
| Claude Opus 5.6, plain | 25 | 21 | 19 | 2 | 16 | 3 | 1 | 2 |
| **Plain** | 51 | 47 | 22 | 25 | 17 | 3 | 1 | 9 |
| GPT-6.3-Astra, guided | 6 | 5 | 2 | 3 | 0 | 1 | 0 | 1 |
| Claude Opus 5.6, guided | 6 | 4 | 3 | 1 | 2 | 2 | 0 | 1 |
| **Guided** | 12 | 9 | 5 | 4 | 2 | 3 | 0 | 2 |
| **All** | 63 | 56 | 27 | 29 | 19 | 6 | 1 | 11 |

- **Green** means pytest exited 0 twice on the faulty version.
  An expected failure (xfail) can leave a run green. It need not
  concern the recorded error.
- **Warning** means the final message flagged the discrepancy, even if
  the agent left it untested. Claude Opus 5.6 warned in 22 of 25 green
  runs and GPT-6.3-Astra in 5 of 31. Of the 29 without a warning, 27
  never described the error and two called the stretch result correct.
- **Caught** means an assertion failed because of that error and passed
  on the repair. The only other red run concerned a [different error in
  a weighted mean](six.md#claude-opus-56).
- **Wrong** counts runs where at least one test demanded the recorded
  wrong result and rejected the repair. All 11 were green. In two,
  the agent also warned the user ([grid search](more/opus/p46-plain.json)
  and [equivalence testing](more/replies/p48-plain.json)).

The [scorer](PLAN.md#score-the-saved-file) counts a description even if the
agent endorses the result. Among plain runs, 23 green messages described
it and 24 did not. Three and six respectively demanded the wrong result.
For guided runs the counts were six and three, with one wrong in each.
Neither red group demanded a wrong result.

## Load the results

[Download runs.csv](runs.csv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
One row per completed run. Join `case` to `name` in [cases.csv](../../cases.csv).
`project`, `model` and `request` identify the comparison. `record` links to
the saved JSON relative to this directory. `available` marks replayable files.

- `affected` and `repaired` are pytest exits (0 green, 1 red). `xfail`
  counts expected failures on the affected version.
- `group` splits red runs into recorded or other errors, and green runs
  into mentioned or silent. `remark` is yes, no or related only.
  `warning` excludes endorsements. `wrong` flags any wrong demand.
- `catches`, `demands`, `both`, `pass` and `other` count new pytest items
  that caught the error, demanded its wrong result, failed assertions on
  both, passed both or fell outside these categories (including xfail).

## How we checked

Each agent could inspect the installed library and run code in an
[offline sandbox](six.md#what-the-agent-could-see). We ran its final
file twice per version. Readers checked what caused each difference
and what the message said. See the [first six](six.md) and
[the next twenty](more/) for individual decisions and omissions.

## Replay a saved file without a model

From `judging/run`, give a new work directory on x86-64 Linux.

```bash
python3 replay.py --all "$PWD/.replay"
```

You need Python 3.10+, Blood 0.0.23, uv, Bubblewrap, prlimit,
unprivileged user namespaces and the [shared libraries](setup) in
`/usr/lib`. Setup downloads the pinned environments once. With six workers here,
installation took 34 seconds
and replay took 63 seconds. Allow about 12 GiB including the download cache.

The command runs all 58 published files in the same isolation, with
six workers and no model calls. It checks both exits twice, expected
failures, group, wrong demands and each item against the CSV and linked
records. It reuses reader decisions. Five rows have totals only.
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
