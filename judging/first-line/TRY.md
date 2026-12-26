# Try your own advice

Does your advice help a model find inputs that expose a known error?
Compare it with the plain request **in the same run**. Set a threshold
beforehand, say two more cases with a hit among three inputs.
An answer counts when its input gives different numbers before and after
the fix. In real work nobody has the repaired version, so a hit does not
show that anyone would notice the wrong number.
Twelve cases can show only a large effect. Models may remember fixes.
In [our run](recognised.csv) GPT-6.3-Astra recognised 5 of 12 errors
and Claude Opus 5.6 recognised 8. Use our table only as an example.

**1. Set up.** Start in the root of a clean clone. Use one Bash shell on
Linux x86-64 with Git, Python 3.12+, [uv](https://docs.astral.sh/uv/),
GNU coreutils, `less`, `vi` and bubblewrap at `/usr/bin/bwrap` with user
namespaces enabled. Setup and collection need internet access.

```bash
mkdir -p .replay
run=$(mktemp -d "$PWD/.replay/advice.XXXXXX")
export ENVS="$run/envs"
cd judging/first-line
python3 -c 'from inputs import TRIAL; print(*TRIAL, sep="\n")'
```

**2. Install both releases** for the cases listed above. Allow about ten
minutes to download and install the 15 [shared environments](../../envs/).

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

**3. Write only your advice.** Request 1 says “Suggest up to three further
inputs for this test.” Request 2 puts your text before that sentence.
Both show the same old test, signature and documentation.

```bash
vi "$run/advice.txt"
```

**4. Collect.** Use a signed-in Codex CLI (`astra`) or Claude Code
(`opus`). For another model use the second line instead. Replace `mine`
with a label and `my-model` with a command on PATH or an absolute path
plus arguments. Read stdin, print only the answer to stdout and start
fresh without tools, web, files or memory. **Your money or quota pays
for 24 calls** plus one retry per unreadable answer.

```bash
python3 collect.py "$run" astra
# python3 collect.py "$run" mine my-model
```

**5. Read every answer.** The pieces are **untrusted code**. Stop if you
see anything beyond ordinary library calculations. In `recognised.csv`
add one row like `numpy-zero-weight,astra` for each case where either
answer recalls the recorded error. Leave just the header if none do.

```bash
for f in "$run"/answers/*/*.txt; do echo "$f"; cat -v "$f"; done | less
vi "$run/recognised.csv"
```

**6. Score only after review.** Record the hashes of the files you read.
Each piece runs on both releases in a Linux sandbox without network
access, with 30 seconds per release. A failed piece scores zero.

```bash
(cd "$run" && sha256sum answers/*/*.txt > reviewed.sha256)
python3 score.py "$run"
```

**7. Judge each flag by hand.** The script flags changed numbers.
A person decides if they show the recorded error. In our run 64 of
73 did. Compare each flagged piece in `answers/CASE/MODEL-VERSION.txt`
(use the retry if present) with the rule and fix in its
[case file](../../cases/). Fill the last two fields with `hit` or
`other` and a brief reason.

```bash
sed -n '1p;/,flag,/p' "$run/scores.csv"
vi "$run/differences.csv"
```

**8. Count.** Read each row as model, request, cases, hits among three,
first-input hits. The last three numbers repeat those counts after
excluding recognised cases from both requests. Apply your threshold to
the difference between requests 2 and 1.

```bash
python3 counts.py "$run"
```
