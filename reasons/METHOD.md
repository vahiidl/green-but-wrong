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
