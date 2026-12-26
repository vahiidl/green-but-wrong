Do the facts help? **Not shown.** Does our format help? **Not shown.**

| What the judges saw | Claude Opus 5.6 | GPT-6.3-Astra | Overall accuracy | Mean confidence | Real errors dismissed | False alarms accepted |
|---|---:|---:|---:|---:|---:|---:|
| Test alone | 63/72 | 60/72 | 123/144 (85.4%) | 89.6% | 3/72 | 18/72 |
| Test and facts | 63/72 | 57/72 | 120/144 (83.3%) | 90.8% | 5/72 | 19/72 |
| Test and free explanation | 64/72 | 61/72 | 125/144 (86.8%) | 90.4% | 0/72 | 19/72 |
| Facts alone (separate check) | 19/24 | 19/24 | 38/48 (79.2%) | 85.7% | 4/24 | 6/24 |

The test alone left just 14.6 percentage points for improvement. Adding facts changed accuracy by −2.1 points (95% project bootstrap interval −8.9 to +6.1, sign-flip p = 0.6875). Against the free explanation the difference was −3.5 points (−9.2 to +4.8, p = 0.5).

Without the one recognised warning, the differences were −1.4 and −2.9 points. Neither benefit was shown.

AI judges saw 24 warnings from seven of eight possible projects. The mix of real errors and false alarms differed by project. Always choosing each project's more common verdict in this sample scored 19/24 (79.2%).

We dropped the description of existing tests. Blind guesses from that part alone were right for 18/24 warnings before a rewrite and 20/24 after it.
