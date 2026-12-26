# Roadmap

Goal: the shortest path from "this number looks wrong" to a finding that a maintainer has confirmed or rejected, with a regression test they can keep. This is a goal, not yet a claim. We would measure it by minutes to a decision and the share of correct decisions.

## First release
- Replay 39 fixed numerical bugs from 12 projects in Python, C++, Julia and R.
- Check a rule in your own Python or C++ project. The report names the copy it tested, counts the inputs that could be compared, and gives units, scope and tolerance with a reason.
- Write one regression test that works without this tool.
- Audit a test report: what still fails, what is skipped or marked as an expected failure, and what is unknown.

## Next
1. **Current releases.** Apply the rules to other functions in current releases. A second reader tries to disprove every lead before anyone hears about it.
2. **A small comparison.** Hypothesis, GeMTest and mutmut get the same rule, inputs and time. The plan is committed before the first run, and we report where they win.
3. **Automated checks.** A short Markdown summary for a pull request and an example GitHub workflow. No bot and no service.
4. **NIST reference data** as independent answers, linked or downloaded, not included.
5. **A web page** that shows how a mean goes wrong for a chosen number type and count.

## Needs more time and people
A study with fixes and harmless changes that we have not seen before, trials with research groups, measured review time, Fortran, and a test of the instructions in REVIEWER.md.

## Left out
Our own input shrinker, mutation engine or floating-point analyser, a hosted review bot, scores, dashboards, coverage-driven test generation. Good tools exist for these, so we work with them.
