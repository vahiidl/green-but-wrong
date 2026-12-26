# With the rule and a wide enough range, Hypothesis finds these errors

We gave Hypothesis and GeMTest the rules, tolerances and versions of our 23
Python cases. This shows whether they reproduce errors we already knew. It
does not rank tools for finding unknown ones. That our own checker finds all
23 is no result, because we kept only cases that it breaks.

| Tool and inputs | Cases found in every run | Other cases | Violations on repaired versions |
|---|---:|---|---:|
| Hypothesis, choices from the case files | 23 of 23 | | 0 of 480 runs |
| Hypothesis, ranges written by an AI agent | 21 of 23 | 19 and 18 of 20 runs | 20 of 480 runs |
| GeMTest, inputs from the case files | 23 of 23 | | 0 of 72 runs |

Each Hypothesis entry is 20 seeds per case with its default of 100 examples.
The agent that wrote the ranges saw the rule, not the bug or our inputs. It
still recognized eight of the errors and suspected four more. For the other
eleven, ten were found in every run and one in 19 of 20.

**The range decides.** For the pandas rolling variance we changed only the
largest value allowed, on the affected version, with 20 new seeds:

| Largest value | Runs that found the error |
|---:|---:|
| 10 | 0 of 20 |
| 1,000,000 | 6 of 20 |
| 1e150 | 19 of 20 |

The error needs a large value that has just left a window of small ones. A
range of everyday values never shows it. Someone has to think of that input,
or allow for it.

**The 20 violations on repaired versions are one real effect.** For
durations of 0 and 1 second, stored in whole seconds, pandas 3.0.0 gives a
median of 0. The answer 0.5 does not fit that storage. In milliseconds it
gives 0.5. This is not the error with missing values that the case records.
Our rule had not excluded it.

[Commands, changes to the plan and raw results](REPRODUCE.md)
