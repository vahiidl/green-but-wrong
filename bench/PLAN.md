# Plan: does scicheck add anything next to Hypothesis, GeMTest and mutmut?

Written and committed before any run. Later changes go in a section "Changes to the plan", with the reason and what was already known at that time.

## What this cannot show
Our rules and input lists were written by people and agents who knew the bugs. scicheck breaks all 23 Python cases because we kept only cases where it does. It can therefore tie on finding bugs but never win. We compare what the other tools do with the same rule, what a person has to write, and what they get back. It says nothing about finding unknown bugs.

## Cases
All 23 Python cases, each on its recorded broken and fixed version. No case is dropped because of its result. If a tool cannot express or run a case, that counts as a result with the reason.

## Part 1: same rule, four ways
| Arm | Inputs |
|---|---|
| scicheck | The recorded grid |
| Hypothesis, same choices | The choices and list lengths from the case file, as `sampled_from` and `lists` |
| Hypothesis, natural range | Strategies written from the rule, scope, setup and expressions only. The writer does not see the choices, sizes, examples, bug or fix, and may not look them up. Committed before the first run |
| GeMTest | The same relation, with the recorded grid as source inputs, because GeMTest does not choose inputs from a rule by itself |

- The comparison of the two numbers is the same everywhere: allowed gap 1e-12 plus `rtol` times the reference, two NaNs or equal infinities match.
- Hypothesis runs with 20 fixed seeds, no example database and no deadline. First with the default of 100 examples, then with as many examples as fit in 30 seconds. Its health checks stay on in the first setting. If one fires, we report it.
- scicheck and GeMTest are deterministic: 3 runs each for time.
- Same machine, same Python environment for the project, one run at a time per measurement. Record load. Times include starting the tool and importing the project. Report medians, and do not rank tools by differences under one second.

Measures for each case and arm:
1. Broken version: share of runs that report a violation. Seconds until the result.
2. Fixed version: share of runs that report a violation. Each one is examined and labelled: a real remaining problem, a rule that is too strict outside our grid, or an input outside the stated scope. This also tests our rules.
3. The first input reported, and how many values it has.
4. Lines a person writes, without blank lines and comments. For scicheck, count the lines `check` needs and the lines of facts (units, scope, reasons, sources) separately. Replay keys do not count.
5. What is left afterwards: a test that runs without the tool or not.

## Part 2: mutmut
mutmut answers a different question: which small changes to the code does the project's test suite miss? It cannot report an existing wrong number. We therefore do not score it in part 1.

Cases: the first five in alphabetical order among those where the project's own tests were green with the bug in the recorded replay and the faulty function is Python code. For each, on the broken version, run mutmut on the module with the faulty function and the project's own tests for it, at most 30 minutes including set-up. Record: did it run, surviving changes in the faulty function, surviving changes on the lines the later fix touched, and the total a reader would have to look through.

## What the results will mean, decided now
- **Hypothesis with the natural range breaks at least 18 of 23 broken cases in at least 19 of 20 runs within 30 seconds:** our Python input search has no advantage worth promoting. The README tells Python users to use Hypothesis, and we offer the rules in a form they can use there.
- **It breaks 12 or fewer:** a small list of hand-picked inputs has a use of its own. We say for which kinds of bug, and do not claim more.
- **In between:** report by kind of bug and recommend each tool where it did better.
- **Hypothesis with the same choices needs no more lines than scicheck and breaks at least 21 of 23:** the own rule format needs another reason to exist in Python, such as other languages, recorded facts or the check of the tested copy. If audit 1 finds no user for those either, we remove `check` for Python.
- **More than 2 rules fail on fixed versions inside their stated scope:** the rules need repair before any launch.
- mutmut: if a surviving change sits on the lines of the fix in at least 3 of 5 cases, we recommend it as the first step for judging a test suite.

## Files
`bench/` holds this plan, the test files for the other tools (Python, as evidence), raw results for each run in a CSV file, versions of everything used, and `bench/RESULT.md`. Failures to run stay in the results.
