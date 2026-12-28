# What did the user see on the faulty version?

Two models extended tests for 26 Python functions with known errors.
In **56 of 63** completed runs the tests ended green. In 29 of those
the agent gave no warning, and in nine of the 29 its tests demanded
the wrong result.

| Runs | Total | Green | Green, warned | Green, no warning | Green with xfail | Caught | Other red | Wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3-Astra, plain | 26 | 26 | 3 | 23 | 1 | 0 | 0 | 7 |
| Claude Opus 5.6, plain | 25 | 21 | 19 | 2 | 16 | 3 | 1 | 2 |
| **Plain** | 51 | 47 | 22 | 25 | 17 | 3 | 1 | 9 |
| GPT-6.3-Astra, guided | 6 | 5 | 2 | 3 | 0 | 1 | 0 | 1 |
| Claude Opus 5.6, guided | 6 | 4 | 3 | 1 | 2 | 2 | 0 | 1 |
| **Guided** | 12 | 9 | 5 | 4 | 2 | 3 | 0 | 2 |
| **All** | 63 | 56 | 27 | 29 | 19 | 6 | 1 | 11 |

## What the counts mean

We did not tell the models there was an error. On the [first six functions](six.md)
we scheduled a plain and a guided request for each model. One plain session
stopped before answering. After seeing those results we tried
[20 more functions](more/) with the plain request alone. **37 of 40**
new runs ended green, 18 without a warning.

We used at most one reply per model, case and request. The errors were public
and could be familiar. Several cases share a [project](more/README.md#runs-by-project-including-the-first-six).
The totals describe these runs. They cannot tell us why the replies
differed or whether advice helped.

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

## Mentions and warnings

The [scorer](PLAN.md#score-the-saved-file) counts a description even if the
agent endorses the result. Among plain runs, 23 green messages described
it and 24 did not. Three and six respectively demanded the wrong result.
For guided runs the counts were six and three, with one wrong in each.
Neither red group demanded a wrong result.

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
same command. To reproduce the [first six cases](outcomes.tsv), use a fresh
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
