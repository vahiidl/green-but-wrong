# What comes next

## Which testing advice helps?

Can a suggestion help someone write a test that catches a wrong number?
Our [two trials](README.md#does-advice-help-to-find-such-errors) left that open.
Models recognised some errors. In the input trial we supplied the comparison
with the repaired version, so the model could score without knowing the right answer.

A stronger trial needs fresh errors kept out of the examples, and the same
task with and without advice. Ask for both an input and the expected number.
Count an answer only if it rejects the old result and accepts the repair.
People outside this project should check the arithmetic and whether the
function promised that result, without seeing which advice was given.
You can [try this with twelve earlier answers](judging/review/).

Our [four-error rehearsal](judging/expected/README.md) exceeded the limits
we set for tests we could not run and reader disagreement. The
[three-input revision](judging/expected-three/README.md) met those limits on
both untouched errors but exceeded them on xclim and xarray variance during development.

It remains open how to check for recognition and whether advice that
helps a model also helps a person.

## New cases

We welcome cases from people who know a field. Each needs a public repair,
a right number worked out by hand and [one test file](CONTRIBUTING.md).
We count later additions separately because the searches differed.
If a test fails to run or a rule needs a narrower scope, [tell us](CONTRIBUTING.md#other-help).

We do not plan our own input generator, mutation tool or review bot.
[Hypothesis](https://hypothesis.readthedocs.io/) and
[mutmut](https://github.com/boxed/mutmut) already exist for that.
