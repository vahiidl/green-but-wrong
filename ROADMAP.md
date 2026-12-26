# Roadmap

A collection of real wrong numbers that passed their project's tests, ordered by the reason why the tests did not notice.

## Why the direction changed
The first version was a tool for checking rules in your own project. Three AI agents, each in the role of a maintainer of a package outside this collection, tried it from the README alone. None would adopt it as it was: a short test of their own found the same planted errors. All three would use the collection for test ideas. An audit of the science then found four rules that claimed more than the repaired versions keep. So the collection becomes the product, and the program stays as the machinery that proves it.

## Now
1. **Repair the program.** It compared numbers after rounding them to 64 bits and allowed a fixed difference that hid very small errors.
2. **Try every rule on random inputs** within its stated scope on the repaired version, with the seed and the count on record. A rule that fails gets a narrower scope or leaves the collection.
3. **A standalone test for every case**, in the language of its project, that runs without anything of ours.
4. **The reasons.** Two independent readers record why each project's tests stayed green ([method](reasons/METHOD.md)).
5. **Four more cases**, each with a different kind of mistake.
6. **A one-page checklist** for people who review tests written by AI, based on those reasons.
7. **An experiment** on whether our facts help to judge a warning ([plan](judging/PLAN.md)), and a [comparison](bench/PLAN.md) with Hypothesis, GeMTest and mutmut.
8. **Remove** what only served the first idea, then have new readers audit the science and the claims again.

If time allows: a field test on scientific software outside this collection, with the list fixed in advance.

## Needs more time and people
A study with fixes and harmless changes that we have not seen before, trials with research groups, measured review time, Fortran, and a test of the instructions in REVIEWER.md.

## Left out
Our own input shrinker, mutation engine or floating-point analyser, a hosted review bot, scores, dashboards, coverage-driven test generation. Good tools exist for these, so we work with them.
