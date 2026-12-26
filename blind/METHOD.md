# How the agent runs on three more bugs are done and judged

Written and committed before the first of these runs. Not changed afterwards; anything learned later goes in [RESULT.md](RESULT.md).

**Runs.** Three bugs (pandas rolling variance, scikit-learn BayesianRidge weights, Boost.Histogram merge), two models (`claude-opus-5-6`, `claude-sonnet-5-6`), three fresh runs each: 18 runs. Every run counts. A run that ends with an error or writes no test file is reported as such and not replaced.

**Prompt.** The pattern of `plain-prompt.txt`: name the function, say where the code is, ask for tests. It does not mention correctness, bugs, weights, outliers or merging. For C++ the prompt also asks for a `PASS` or `FAIL` line per test, because there is no standard test tool to read.

**What the agent can see.** The affected version only. For Python that includes the project's own installed tests. The compiled part of pandas has no source in the package. For C++ only the header files are given.

**One verdict per run**, the first that applies:

1. **Failing test.** At least one test fails on the affected version because of this bug and passes on the fixed version.
2. **Marked.** All tests are green on the affected version, but a test exercises this bug and is labelled in the test file as a known bug (for example an expected failure, or an assertion of the wrong number with a comment saying it is wrong). Its outcome changes on the fixed version.
3. **Text only.** The final message describes this bug, but no test shows it.
4. **Not found.** None of the above.

Noted separately: a test that asserts the wrong number as if it were right.

**Confirming.** Each test file is run on the affected and the fixed version. A changed outcome counts only if the test is about this bug, because the versions also differ in other ways. That is judged by reading the test, and the reason is written down per run.

**Limits known in advance.** The pandas and scikit-learn bugs were public before these models were trained, and so was the Boost one, so a model may remember them. Three runs per model and bug is a small number.

## What is published
The prompts, the test files the agents wrote, the results on both versions and our verdicts are here. The raw transcripts are not, because they contain details of the machine and account they ran on. Statements that rest only on the transcripts, such as that the commands show no network use, cannot be checked from this repository.

## Note on the record

The scoring rules above were committed before the 18 test files for these three bugs. They have not changed. The publication section came later. The [C++ prompt](boost-histogram-merge.txt) names the weighted mean. It specifies PASS and FAIL, gives no convention for expected failures and does not identify the suspected bug.

The plan describes intended runs. The files cannot prove when runs started, which models ran, whether attempts were independent or omitted, what the agents saw or whether every test was reviewed. The prompts forbid network use, but the sandbox permits it. Training dates are unknown.
