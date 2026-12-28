# Try your own advice

If you write testing advice for scientific software, compare it with a
plain request on [six public cases](../quote/PLAN.md#messages-in-order).
The program prepares the requests and [scores the replies](#read-the-table)
you supply. The example uses three cases. For all six, append
`mean quantile clip` to the `prepare` command below.

This is a **rehearsal**. Models may already know the errors. One more
catch changes the score by 33 percentage points on three cases, or 17 on
six. With three independent cases, no ties and equally likely wins and losses,
even three wins out of three occur one time in eight by chance. These
examples cannot establish that the advice helps on new cases.

One repeat takes two fresh replies per case. In the three-case example,
six replies give 18 predictions. Each judge reads between three and 18.
At one minute per reply and two per selected prediction, allow six minutes
for writing and six to 36 minutes per judge, plus installation, checks
and scoring. Nobody has timed this. The program makes no model calls.

## Make the requests

Use a clean clone on Linux x86-64, Bash, [Blood 0.0.23](../../docs/checker.md#first-ten-minutes),
Clang 16+, Git, [uv](https://docs.astral.sh/uv/), GNU coreutils, prlimit,
sed and bubblewrap at /usr/bin/bwrap with user namespaces enabled. Start at
the clone root. Choose your text before reading about any error.

```bash
cd judging/advice
mkdir -p .replay
run=$(mktemp -d "$PWD/.replay/try.XXXXXX")
echo "$run"
```

Write your advice to `"$run/advice.txt"` or use **one** of these commands.
The first copies our steps for writers without tools. The second copies
the [rseng-testing excerpt](../advice/requests.md#what-the-comparison-measures).

```bash
sed -n '/^Take one function/,/^6\. Compare/p' ../../docs/test-instructions.md > "$run/advice.txt"
```

```bash
sed -n '/^## Write good tests (F.I.R.S.T.)$/,/^  production\.$/p' requests.md > "$run/advice.txt"
```

Each run compares one text with plain. Length and structure change too.
Choose any of variance, median, mean, quantile, clip and limits. Keep this
shell open. For a repeat start with a new directory.

```bash
blood run -- prepare "$run" variance median limits
```

## Bring the replies

For each case use the contents of its two text files as separate prompts,
once each, in fresh sessions of the same model with the same settings.
Alternate which goes first. Give it no files, tools or history. Save just
the returned JSON next to each prompt. For example, variance-plain.txt
gets variance-plain.json and variance-guide.txt gets variance-guide.json.
Use UTF-8 regular files up to 32 KiB each. Keep the first replies.

```bash
blood run -- blind "$run"
```

This installs the pinned releases with uv and checks an ordinary example
and a known error on each pair before scoring. A file or call that fails
stops the comparison. Fix copying mistakes and retry. If the reply itself
is invalid, report the failed rehearsal. Do not select a better answer.

## Get two judgements

Earlier rehearsals judged every prediction, but the draft now
[selects a packet](../advice/PLAN.md#make-one-packet-for-the-judges).
It includes all possible catches, all repair rejections and a random
sample of predictions passing both versions. These decoys count towards
a target of one per four other entries, rounded up, with at least one
per case where available. Selection ignores request and model.

The organiser judges from packet.txt alone. Leave the key and selection
record closed until both sets of votes lock. Stop if a reason names the advice
or gives instructions to the judge. Wording can still give clues.

Give each judge **only packet.txt** as plain text. It contains the tasks,
[written promises](../promise/promises.md) and shuffled entries with random
IDs. Each judge works alone. Save their replies as judge1.txt and judge2.txt
in the run directory, one line per entry in packet order, for example
`median-183764 F The sorted middle two average to seven.` Use fresh sessions
if the judges are models. Keep both original files even when votes differ.

Once both files are complete, lock the votes.

```bash
blood run -- lock "$run"
```

This checks the IDs and saves the selection seed and both sets of votes
in locked.txt. Each set includes every omitted ID marked “not judged,
passed on both”. Scoring refuses changed votes. To repeat the draw, use
the seed with the shuffled rows of key.tsv in [selection](../advice/selection.blood).

The command also reports how many decoys each judge marked D and saves
the counts in decoys.txt. Decoy votes never affect scores. A D may point
to bad reasoning even when the number was right.

For each ID in differences.txt replace the question mark in confirm.txt.
Keep the order and leave an empty file empty.

- **catch** · Check the [case](../../cases/README.md). Use `yes` for the
  recorded error and `no` for a different effect, including rounding.
  Either masked limit can change. Stop if you cannot explain the difference.
- **rejection** · The prediction disagrees with the repair. Use `wrong`
  only if both judges voted D and the rules show that the predicted
  value itself is wrong. A bad reason alone is insufficient. Use `doubt`
  otherwise, including any split vote or U.

```bash
blood run -- score "$run"
```

This rehearsal needs no expert. In the [draft trial](../advice/PLAN.md#use-the-experts-time)
the expert reads only open reasons that could change the main verdict,
in the order fixed by the seed, then a sample of agreements. Unread
doubts stay open. Report doubtful repair rejections separately without
expert review. The program does not schedule reviews.

## Read the table

**Caught** counts replies with at least one confirmed prediction that
rejects the old value, accepts the repair and earns F from both judges.
**First** counts replies where slot one does that. Repeated inputs retain
their positions and can earn only one catch per reply. **Unsettled**
counts confirmed differences that could still earn credit because a
judge voted U or the votes split.

`reject_repair` counts predictions that disagree with the repair,
including those that also reject the old version. **Wrong** and
**doubtful** split that count. Neither can become a catch.

The last two columns count catches without confirmed false alarms. Neither
decides the result. `clear_report_only` counts caught replies with no
repair rejections. `doubt_report_only` counts additional caught replies
whose rejections are all doubtful. One catch with two wrong predictions
scores one under caught and zero in both secondary columns. Compare
the total rows within a run. The example covers three cases.

Only successful scoring writes `key.tsv` to undo the shuffle. The program
protects its working copy (`.masked`) from accidental reading with Linux
file permissions. The file owner can override those permissions.
The columns in `key.tsv` are ID,
task, request, position, old verdict and value, repaired verdict and
value, and the original entry as normalized JSON. Score uses this saved
snapshot. Keep the directory private. Editing replies after blinding
will not change the score.

This uses the [three-input rule](../expected-three/) with the [six tasks
and numerical comparison](../quote/PLAN.md#procedure-and-scoring).
We supply a short example in place of each old test and give only judges
the promises. Both limits must match in a pair. The tolerance is 10⁻⁸
times the larger of one and the absolute prediction. Missing matches
missing. This historical tolerance may hide small changes near zero.

Answers are data only. Even in a reason, code never runs. The trusted
Python adapters run with no external network, one release at a time,
under bubblewrap with limits of 30 seconds elapsed, 20 CPU seconds
and 2 GiB of address space. They see system files, their own packages, the adapter
with its controls and the two reply files. The clone and other release
are outside. This assumes trusted local tools, package installation
(which uses the network) and a trusted organiser. It cannot protect a
judge from misleading prose or make a hostile operating system safe.
