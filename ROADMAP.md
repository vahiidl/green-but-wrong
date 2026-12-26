# What comes next

The first version was a program for checking rules in your own project. Three
AI agents tried it in the role of a maintainer. None would have adopted it,
because a short test of their own found the same errors. All three wanted the
collection. So the collection is the product now. The program repeats its
cases, and can still check a rule of your own.

In this order:

1. **Repair what gets in the way of real users.** A test that does not run, a
   rule that does not hold, a sentence that is unclear. Problems from people go before
   everything else here.
2. **Cases from people who know a field.** One needs a repaired error, a right number
   worked out by hand and one test file. The [guide](CONTRIBUTING.md) is meant for one evening.
   Fortran is missing altogether. We count such cases apart from the first 39,
   because each was chosen for a different reason.
3. **Advice that is shown to help.** Our two trials did not show that ours does.
   The next one asks for the input and the expected number, and counts an answer
   only if that number rejects the wrong version and accepts the repaired one.
   It needs errors that models have not seen, and people as well as models.

We do not plan our own input generator, mutation tool or review bot.
[Hypothesis](https://hypothesis.readthedocs.io/) and
[mutmut](https://github.com/boxed/mutmut) are good at that.
