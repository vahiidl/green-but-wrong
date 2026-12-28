# What comes next

## Which testing advice helps?

Can a suggestion help someone write a test that catches a wrong number?
Our [two trials](README.md#does-advice-help-to-find-such-errors) left that open.
Models recognised some errors. In one trial we supplied the comparison,
so a model could score without knowing the right answer.

A stronger trial needs fresh errors kept out of the examples, and the same
task with and without advice. Ask for three different inputs, each with
an expected result and reason. A prediction must reject the old result
and accept the repair. Outside reviewers should check the arithmetic
and what the function promised without seeing which advice was given.
The [worked example](judging/worked/) separates the task, judging rules
and evidence.

In a [simulation of a future trial](judging/power/), 24 cases usually
detected a gain of 25 percentage points under the middle assumptions,
but missed most gains of ten points. Twelve people could pilot the tasks.

In a [comparison using the same predictions](judging/promise/), two AI
readers given written promises left 17 of 144 open. Another pair without
promises left 46 open. All extra catches came from masked pixels.
Votes also changed between sessions without promises.

Can we describe the rules without hinting at the error? Does the same
advice help people and models? How can we check for recognition?

## New cases

We welcome cases from people who know a field. Each needs a public repair,
a right number worked out by hand and [one test file](CONTRIBUTING.md).
We count later additions separately because the searches differed.
If a test fails to run or a rule needs a narrower scope, [tell us](CONTRIBUTING.md#other-help).

We do not plan our own input generator, mutation tool or review bot.
[Hypothesis](https://hypothesis.readthedocs.io/) and
[mutmut](https://github.com/boxed/mutmut) already exist for that.
