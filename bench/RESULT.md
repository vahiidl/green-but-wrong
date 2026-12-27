# With a wide enough range, Hypothesis breaks all 23 original rules

We gave Hypothesis and GeMTest the original Python rules, tolerances and
versions, before [some scopes and tolerances changed](../random/RESULT.md).
We later [withdrew RidgeCV](../docs/candidates/after-v1.md#ridgecv-correction).
The tools broke our rule there, but the result followed the documentation.
The counts below include that case. We selected rules our own checker
already broke, so this comparison cannot rank tools for finding unknown errors.

| Tool and inputs | Rules broken in every run | Other cases | Violations on repaired versions |
|---|---:|---|---:|
| Hypothesis, choices from the case files | 23 of 23 | | 0 of 480 runs |
| Hypothesis, ranges written by an AI agent | 21 of 23 | 19 and 18 of 20 runs | 20 of 480 runs |
| GeMTest, inputs from the case files | 23 of 23 | | 0 of 72 runs |

Hypothesis used 20 seeds per case and version with its default of 100 examples.
There were [24 repaired case-version pairs](REPRODUCE.md), since we tried
two repaired Bayesian ridge releases. That gives 480 runs per Hypothesis
row and 72 for GeMTest with three runs per pair.
The agent that wrote the ranges saw the rule, not the bug or our inputs. It
still recognized eight of the errors and suspected four more. For the other
eleven, ten were found in every run and one in 19 of 20.

**The range decides.** For the pandas rolling variance we changed only the
maximum absolute value, on the affected version, with 20 new seeds:

| Maximum absolute value | Runs that found the error |
|---:|---:|
| 10 | 0 of 20 |
| 1,000,000 | 6 of 20 |
| 1e150 | 19 of 20 |

**The 20 violations on repaired versions are one real effect.** For
durations of 0 and 1 second, stored in whole seconds, pandas 3.0.0 gives a
median of 0. The answer 0.5 does not fit that storage. Stored in
milliseconds it gives 500 ms. This is not the error with missing values that the case records.
Our rule had not excluded it.

[Original plan](PLAN.md) · [Commands, changes to the plan and raw results](REPRODUCE.md)
