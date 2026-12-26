Do the facts help? **Not shown.** Does our format help? **Not shown.**

The facts were a rule and a worked answer. The same writer supplied a similar-length free explanation. “Right” means agreement with our reading of the maintainers’ decision.

| What the judges saw | Claude Opus 5.6 right | GPT-6.3-Astra right | Overall accuracy | Mean confidence | Real errors dismissed | False alarms accepted |
|---|---:|---:|---:|---:|---:|---:|
| Test alone | 63/72 | 60/72 | 85.4% | 89.6% | 3/72 | 18/72 |
| Test and facts | 63/72 | 57/72 | 83.3% | 90.8% | 5/72 | 19/72 |
| Test and free explanation | 64/72 | 61/72 | 86.8% | 90.4% | 0/72 | 19/72 |
| Facts alone (separate check) | 19/24 | 19/24 | 79.2% | 85.7% | 4/24 | 6/24 |

Each [planned comparison](PLAN.md) required a gain of at least ten percentage points, a 95% interval above zero and p below 0.05. The test alone left little room to improve.

- Adding facts to the test changed accuracy by −2.1 points (interval −8.9 to +6.1, p = 0.6875).
- For the format to help, facts also had to beat the free explanation. The difference was −3.5 points (−9.2 to +4.8, p = 0.5).

Only w08 was recognised. Removing it for both judges gave differences of −1.4 and −2.9 points.

The 24 warnings came from seven of eight eligible projects, so intervals may be too narrow. The mix of errors and false alarms varied by project. Choosing each project’s majority verdict in this sample scored 19/24.

**The w03 label is uncertain.** The reply addressed p-values but left the critical value unexplained. The plan excludes unclear decisions. Both readers took the closure as a false alarm despite reservations. The owner kept the label because the trial was already complete.

We dropped the description of existing tests. Blind guesses from that part alone scored 18/24 before a rewrite and 20/24 after it. The [independent check](checks/facts.md) found errors in 0 of 48 texts. These AI judgements say nothing about people.
