# Why were the tests green? Method

Written before anyone read the cases for this question.

For each case in `cases/` we look at the project's own tests as they were just before the fix and ask why they did not fail. Two readers do this separately and do not see each other's answers. One is GPT-6.3-Astra, the other Claude Opus 5.6. They get this page and the sources, not our expectation for any case.

## First list of reasons
We expect this list to be wrong in places. If a case does not fit, the list changes, not the case.

| Code | The tests stayed green because |
|---|---|
| wrong-answer | A test covers the faulty result and expects the wrong number |
| shared-source | The expected number comes from the same source as the code, such as a port of the same program or the code's own output |
| wide-tolerance | A test covers the faulty input, but allows a difference larger than the error |
| blind-input | A test covers the function, but only with inputs where right and wrong give the same result |
| total-only | A test checks a sum or summary that is right while its parts are wrong |
| marked | A test shows the error, but is marked as an expected failure, skipped or not run |
| untested | No test calls the function, or the affected option or data type, at all |
| other | Something else. Describe it in one sentence |
| not-clear | The sources do not settle it |

`untested` was not in the first proposal. We added it before reading, because a missing test is the plainest reason and must not be forced into another class. `blind-input` needs a test that runs the affected code path. If the affected option or data type is never used, it is `untested`.

## What a reader records
Case, main reason, second reason if there is one, the link to the test line at the commit before the fix, what that line checks, the input that would have shown the error, and how sure the reader is (high, medium, low). If no test exists, the reader records where they searched. Test files are read at the parent of the fix, not in the current version.

## After that
We publish both answers, the share on which they agree, and every disagreement with how it was settled. Counts describe these cases only. We chose the cases, so the counts say nothing about how common a reason is elsewhere.

# Second pass

**Reading the results.** The definitions below are the original instructions.
“Never tried” describes the selected check. We cannot rule out a different
check elsewhere in the suite that would have exposed the error.
The labels below are our wording. The links give related work.

Written after the first pass. The original answers of [reader A](first-pass/reader-a.md) and [reader B](first-pass/reader-b.md) stay unchanged. They agreed on 32 of 39 main reasons (Cohen's kappa 0.76). The disagreements showed that the list mixed what a test does with why. The second pass therefore asks a factual question first and then groups the answers by mechanism. Both readers work separately again.

**1. What happens if the wrong result meets the old assertion?** Take the closest existing test of the function before the fix and link its assertion. One answer:

| Answer | Meaning |
|---|---|
| accepted | The input that goes wrong is run, the value is compared, and the wrong value passes |
| rejected | The comparison fails, but the failure is expected, excluded or switched off, so the suite stays green |
| never looked at | The input that goes wrong is run, but this value is not compared |
| never tried | No test runs an input that goes wrong |
| unclear | The sources do not settle it |

**2. Labels.** More than one can apply. Each needs the evidence named here, otherwise write `unknown`. A green build alone proves none of them.

| Label | Needs |
|---|---|
| [incorrect oracle](https://arxiv.org/pdf/2610.11835#page=9) | The expected number contradicts an independent answer, and the wrong result passes |
| [common source](https://pmc.ncbi.nlm.nih.gov/articles/PMC4128280/) | Both answers are traced to the same faulty formula, constant or data |
| [oracle anchoring](https://arxiv.org/pdf/2608.17214#page=18) | The test computes its expectation with the faulty code, so both move together |
| [tolerance masking](https://arxiv.org/pdf/2605.17437#page=34) | With the same input and target, a justified tighter limit rejects the wrong result and accepts the right one |
| [coincidental correctness](https://arxiv.org/pdf/1808.09233#page=2) | The faulty code runs, the complete output is right for this input, and another valid input shows the error |
| [weak oracle](https://arxiv.org/pdf/2506.12320#page=9) | A returned part is wrong while the property that is checked holds |
| [missing coverage](https://arxiv.org/pdf/2506.12320#page=9) | The faulty code is never reached. Say whether the function or only a branch, option or type is missing |
| [skipped test](https://docs.pytest.org/en/stable/how-to/skipping.html) | The runner leaves the case out, including exclusion lists and commented-out assertions |
| [rotten green test](https://hal.inria.fr/hal-03281836/document#page=24) | The test passes but never reaches its assertion |
| [expected failure](https://docs.pytest.org/en/stable/how-to/skipping.html) | The check failed on this error and the runner accepted that. The error was detected, so it is counted separately |

**3. The smallest change to the old test that exposes the error.** Write it down exactly, for example another input, another expected number or an added comparison. A third agent runs it on the affected and on the repaired version. Until then the reason counts as not demonstrated.

We report agreement on the question first, then for each label, with all disagreements. Each case counts once in the total, although labels can overlap. The mechanisms are known from the studies linked above. What we add are these cases, the runs and the counts, which describe this sample only.
