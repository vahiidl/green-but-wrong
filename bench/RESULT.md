# Given the rule, use Hypothesis

Supply the rule, input range and tolerance. Hypothesis is free and found all
23 known errors with either strategy. Our checker's 23 of 23 is true by
construction, so it is not a score. We tested 20 seeds, up to 100 examples each.

| Inputs | 20/20 seeds | 19/20 | 18/20 | False alarms on repairs |
|---|---:|---:|---:|---:|
| Recorded choices | 23 | 0 | 0 | 0/480 |
| Natural ranges | 21 | 1 | 1 | 20/480 |

Natural ranges missed SciPy noncentral t once and pandas rolling variance
twice. Rolling failures followed a large value leaving a much smaller window.
The runs cannot explain the misses. On the eleven unfamiliar cases, recorded
choices found all eleven every time. Natural ranges found ten every time
and one 19/20.

All 20 alarms came from **one overly strict rule**. In repaired pandas the
grouped median of [0, 1] seconds was 0 instead of 0.5, even without missing
data. Millisecond storage gave 0.5. Check whether the output can represent
the midpoint. GeMTest found all 23. It and our checker each gave zero false
alarms in 72 runs on repairs.

## Changes to the plan

Before testing we allowed rule metadata and corrected a free FFT length.
Nine GeMTest cases needed compatible pytest. We dropped mutmut when we
stopped offering the checker and claim nothing about it. After the 100-example
runs, two budget trials each waited five minutes. The machine was never free.
We omitted both and dropped the 1,920-trial study. The 30-second decision
rule remains untested.

[Commands, qualifications and raw results](REPRODUCE.md)
