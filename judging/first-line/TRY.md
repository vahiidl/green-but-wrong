# Try your own advice

**This measures only advice about choosing inputs. Each piece must call
the function under test.**

**Write your advice now, before you read on.** Step 1 prints the names of the
cases and the linked pages explain some of the errors. Both would help you.

The same opening question found 7 of 12 cases in [our trial](README.md)
and 5 of 12 in a [second run](repeat/) with GPT-6.3-Astra. So a
difference of two can come from repeating alone. Write down a larger threshold before you
start. We suggest four. From 7 the advice must then find 11 of 12, and above
8 four more is impossible, so this can show only a large effect.
One comparison costs at least 24 model calls. If it reaches the threshold,
run a second one. Two such gains are a good sign for this model and these
12 cases, not a proof.

**1. Set up.** Start in Bash at the root of a clean clone. Use
Linux x86-64 with Git, Python 3.12+, [uv](https://docs.astral.sh/uv/),
GNU coreutils, `less`, `vi` and bubblewrap at `/usr/bin/bwrap` with user
namespaces enabled. Setup and collection need internet access.

```bash
mkdir -p .replay
run=$(mktemp -d "$PWD/.replay/advice.XXXXXX")
printf 'run=%q\n' "$run"
export ENVS="$run/envs"
cd judging/first-line
python3 inputs.py
```

Save the printed `run=…` line. In a new shell at the clone root, paste
that line and repeat the last three commands above.

**2. Install both releases.** The 15 [environments](../../envs/) take
a minute or a few.

```bash
install_pins() {
  local py=$1 pin
  shift
  for pin in "$@"; do
    uv venv --managed-python --python "$py" "$ENVS/$pin" || return 1
    uv pip install --python "$ENVS/$pin" -r "../../envs/$pin.txt" || return 1
  done
}
install_pins 3.11 statsmodels-{013,014}
install_pins 3.12 numpy-2.1.{1,2,3} pandas-{buggy,fixed} astropy-7.0.{1,2} \
  scipy-{1.15.3,1.16.0} dask-{202509,202510}
install_pins 3.13 xarray-{buggy,fixed}
```

**3. Save the advice you wrote.** Leave it as it was. Request 1 says “Suggest up to three further
inputs for this test.” Request 2 puts your text before that sentence.
Both show the same old test, signature and documentation, and both ask
that each piece calls the function.

```bash
vi "$run/advice.txt"
```

**4. Collect** (about five minutes). Sign in to Codex
CLI (`astra`) or Claude Code (`opus`). For another model run only the
second line without the `#`. Replace `mine` with a label and `my-model`
with a command on PATH or an absolute path plus arguments. It must read
stdin, print only the answer to stdout and start fresh without tools,
web, files or memory. **You pay for 24 calls** in money or quota plus
one retry per unreadable answer. Rerun the same command to resume.
Keep model settings fixed.

```bash
python3 collect.py "$run" astra
# python3 collect.py "$run" mine my-model
```

**5. Read every answer.** Stop if this **untrusted code** goes beyond
ordinary calculations and assertions. Check the [cases](../../cases/)
from step 1. Add one `CASE,MODEL` row per case if either answer recalls
the specific error. Skip guesses and related errors such as Boolean
weights when the case concerns integer overflow. The header needs only `case,model`.

```bash
for f in "$run"/answers/*/*.txt; do echo "$f"; cat -v "$f"; done | less
vi "$run/recognised.csv"
```

**6. Score after review** (about one minute, no messages).
Each piece runs in an offline Linux sandbox for up to 30 seconds per release.

```bash
(cd "$run" && sha256sum answers/*/*.txt > reviewed.sha256)
python3 score.py "$run"
```

**7. Judge each flag by hand.** The script flags [numerical differences](PLAN.md#scoring)
and an `AssertionError` on the affected release followed by a numeric
result on the repaired release. A result it cannot read is flagged as `unreadable`.
Other failures score zero. The table shows only the first difference, which
can be rounding or an unset field. If in doubt, run the reviewed piece with
`"$ENVS/PIN/bin/python"` for both releases and print the result. Our own
[decisions](differences.csv) show what we counted. Check the
piece in `$run/answers/CASE/MODEL-VERSION.txt` (use the retry if present).
Enter `hit` for the recorded error, even if the same mask error changes
the lower limit instead of the upper one. Otherwise enter `other`,
also if the repaired release gives no number.
Give a brief reason in the last column.

```bash
sed -n '1p;/,flag,/p' "$run/scores.csv"
vi "$run/differences.csv"
```

**8. Count.** After two summary lines, the table counts cases. Subtract
request 1 from request 2 in the `any` column (hit among three) **in the
same run**. Below threshold, even if negative, means no improvement
shown. The last three columns exclude recognised cases from both rows.

```bash
python3 counts.py "$run"
```

To repeat, go back to the root of the clone and start at step 1, which makes
a new run folder. After saving your results you can delete the run folders. Each
can share files with uv's cache. On Linux, `du -sh "$ENVS"` showed
about 2.4 GiB for our 15 environments.
