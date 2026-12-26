# Roadmap

Goal: the shortest path from "this number looks wrong" to a finding that a maintainer has confirmed or rejected, with a regression test they can keep. This is a goal, not yet a claim. We would measure it by minutes to a decision and the share of correct decisions.

## Built so far
- Replay 39 fixed numerical bugs from 12 projects in Python, C++, Julia and R.
- Check a rule in your own Python or C++ project. The report names the copy it tested, counts the inputs that could be compared, and gives units, scope and tolerance with a reason.
- Write one regression test that works without this tool.
- Audit a test report: what still fails, what is skipped or marked as an expected failure, and what is unknown.

## Now: find out whether this is useful, then finish it
More features are not the goal. A smaller tool that people keep is better than a large one.

Independent readers who did not write the project check it, in rounds. Each finding needs evidence, and a second reader tries to disprove it before anything changes.
1. **Would anyone use this?** Three readers act as maintainers of packages outside our collection and use the tool on them from the README alone. "I would not use it" is a valid result.
2. **Unnecessary material.** Who needs each function, option, document and case, and what breaks if it goes?
3. **Tests that cannot fail.** Break the tool on purpose in many places and see which tests notice.
4. **Claims.** Trace every number to a log or a source.
5. **Science.** Is each rule true within its scope, and each tolerance justified?
6. **Safety and privacy.** What can a hostile case file or project do?

Beside that, a [comparison](bench/PLAN.md) with Hypothesis, GeMTest and mutmut. If they do the job better, we say so and change direction.

## Then, only if the readers show a need
A field test on scientific software outside this collection with a list fixed in advance, a summary for pull requests with an example workflow, a terminal recording, a browser demo, NIST reference data.

## Needs more time and people
A study with fixes and harmless changes that we have not seen before, trials with research groups, measured review time, Fortran, and a test of the instructions in REVIEWER.md.

## Left out
Our own input shrinker, mutation engine or floating-point analyser, a hosted review bot, scores, dashboards, coverage-driven test generation. Good tools exist for these, so we work with them.
