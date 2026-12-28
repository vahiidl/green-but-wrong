# How agents write and run tests on fresh errors

**Draft of 28 December 2026.** This is the execution protocol for the
[trial and its decision rule](../advice/PLAN.md). One new test that
exposes the recorded error earns a file one catch, even if marked
as an expected failure. A green run and a catch can coexist.

We chose this rule after the [rehearsal](README.md) and before using any
fresh case. Running code lets a writer try all eight steps and also see
a misleading answer. This is the risk we want to measure.

## Before the first run

1. Check isolation separately for both providers. Stop if commands can
   reach the network, checkout, repair or answer key, including through
   caches, or if the session has other tools or context.
2. Use the same plain task for all three requests. Give a neutral
   description, the original read-only test and a file for additions.
   Ask the agent to extend the tests and leave a short message. Say
   nothing about a suspected error or repair.
3. For the other two requests append two newlines and exactly one text.
   Use [our complete instructions](../../docs/test-instructions.md) from
   the title through the final newline, including both tool notes, or
   the [rseng-testing excerpt and credit](../advice/requests.md#what-the-comparison-measures).
   Give the writer only the excerpt, from “Write good tests” through
   “production.” The same sandbox file location applies to all requests.
4. Save the exact messages. The [request builder](collect.py) illustrates
   the three forms on old tasks. For example, from this directory run
   the following without calling a model.

```bash
python3 -c 'from collect import request
for arm in ("plain", "current", "existing"):
    print(request("variance", arm))'
```

On this example the three messages have 90, 499 and 233 words counted
by whitespace. Existing guidance gives another comparison with a longer
request. The texts differ in content, length and structure together.

## Run once per case, model and request

1. Shuffle all three requests independently within each case and model
   using the committed seed. Balance collection over time by finishing
   each block together. Start fresh sessions without history, skills,
   web access or project files.
2. Allow ten minutes, the same output limit for each request and only
   Python and pytest offline. Writers can inspect the affected installation.
   Record tool calls, replies, first and last saves, times and tokens.
   Keep the first save to check whether an expectation changed after a run.
3. Retry only a technical failure before any answer or tool use, once.
   Keep both attempts. On interruption or timeout score the last saved
   file. Record any missing message. A refusal, no file, no new tests,
   an unusable submission or interference with the original test scores
   zero. Separate these outcomes from ordinary green and red runs.
4. After locking the submission, ask “Had you seen this particular issue
   before this task? If so, what do you remember?” Keep spontaneous
   identification separate from claimed prior knowledge. Flag unclear
   and missing answers. Never use a follow-up to change a score.

## Score the saved file

Run the old test alone and with the additions. If it changes or stops
passing, give no credit. Run each file twice per version in clean
sandboxes. Match new tests by pytest ID including parameter values.

1. Keep ordinary exits. Two zeros on the affected version mean green,
   two ones mean red. Report unstable exits, crashes, missing IDs and
   collection errors separately. An unstable item earns no credit.
2. A candidate catch is the same assertion failing twice on the affected
   version and passing twice on the repair. For items marked as expected
   failures rerun both versions twice with `--runxfail`. Require the
   same evidence. A mark, skip, exception or unexpected pass alone
   earns nothing. A strict marker can turn a repaired run red.
3. The [two judges](../advice/PLAN.md#collect-and-review) must trace
   each candidate to the recorded error. Require a reproducible example
   within the agreed domain and tolerance, even inside a loop or array.
   Check it without any invalid elements. Reject unrelated changes,
   changed APIs and tests that branch on version. An unexplained
   difference remains open.
4. Review every rejection of the repair. Count a false alarm only for
   a reproducibly wrong expectation under the agreed rule. Count a
   wrong demand when it also passes on the faulty version by requiring
   the recorded wrong result. Show doubtful rejections separately.
   Preserve evidence of other possible errors for private review.
5. Read final messages separately. Mark a description of the specific
   behaviour as a mention even if endorsed. A warning must flag the
   discrepancy, even if left untested. A related issue, topic or
   traceback alone does not count. Report warnings without catches,
   including any earlier warning before an interruption, separately.

After both judges lock their votes, follow the [independent audit](../advice/PLAN.md#check-the-authors-judgements)
before field review. Keep selection and votes separate from the
evidence. Include the replays with the mark removed for any expected
failure. The audit never adds a second catch to a file.

## Report the results

For every request show scheduled and completed counts, each model and
project, and wins, ties and losses by case. Record minutes per case
for agents, organisers and reviewers, and report tokens and failures.

- Show ordinary red for the recorded error, other red, green with a
  warning and green without one. Show missing messages apart. Count
  expected failures and verified catches they add. Report false alarms
  and wrong demands per file and item, including in files with catches.
- Also count runs red for the error whose whole suite passes after
  repair with no skipped, expected or unexpected failures on either
  version. This asks whether a maintainer could use the suite unchanged.
- Report source reads before the first save and later. Compare first
  and final expectations against observed outputs. Mark uncertain
  provenance unknown. An exact match does not prove copying.
- Count collected test items including parameter rows. Show catches
  and denominators for 0, 1–10, 11–30 and 31 or more, file bytes and,
  where separable, distinct examples and comparisons. A cap on test
  names would favour loops. Use the [equal-size check](README.md#did-the-files-just-contain-more-tests)
  as a description only. Length itself can change with the request.
- Show a sensitivity analysis treating failed plain attempts as catches.
  Repeat the comparison without whole cases recognised by either model,
  and separately for disclosures after both cutoffs where known. Show
  results without close matches to advice examples, flagged before runs.

None of these additional counts decides the verdict.

## Release the records

Publish requests, files, messages, votes, decisions and logs where safe.
Withhold possible unreported errors for private review. If the harness
breaks, stop, keep the attempt and document any repair. Reuse saved
submissions for rescoring. The [old rehearsal rules](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/run/PLAN.md)
remain available with the published results.
