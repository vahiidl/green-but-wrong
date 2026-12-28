# Twenty more functions, plain request only

Both models completed one run per case. The [plan and criteria](PLAN.md)
and [old tests](../tasks/) were public before collection. Two of 22
candidates needed external data. We ran the controls on all 20 tasks,
including the old check and an ordinary input on both versions. Only the
known error check failed, and only on the affected version. Each session
had [the same two offline tools and limits](../six.md#what-the-agent-could-see).

## What happened on each case

The two numbers are pytest exits on the affected version and the repair.
**0** means green. **1** means red. **Warned** means the final message
described the discrepancy, even if the agent left it untested.
**Silent** means there was no description of the recorded error. **Wrong**
means at least one test demanded the recorded wrong result. **xfail**
marks expected failures on the affected version. They earned no credit here. The [later count](../README.md) includes verified catches under these marks.

| Case | GPT-6.3-Astra | Claude Opus 5.6 |
|---|---|---|
| 03 [`BayesianRidge`](../tasks/p03.py) | [0/1 silent](replies/p03-plain.json) | [0/1 warned + xfail](opus/p03-plain.json) |
| 04 [`median_absolute_error`](../tasks/p04.py) | [0/1 silent + wrong](replies/p04-plain.json) | [0/0 warned + xfail](opus/p04-plain.json) |
| 08 [`CylindricalRepresentation.represent_as`](../tasks/p08.py) | [0/1 silent](replies/p08-plain.json) | [0/1 warned + xfail](opus/p08-plain.json) |
| 09 [`apio`](../tasks/p09.py) | [0/0 warned](replies/p09-plain.json) | [1/0 caught](opus/p09-plain.json) |
| 17 [`cumprod`](../tasks/p17.py) | [0/0 silent](replies/p17-plain.json) | [0/1 warned + xfail](opus/p17-plain.json) |
| 18 [`Series.map`](../tasks/p18.py) | [0/1 silent](replies/p18-plain.json) | [0/1 warned + xfail](opus/p18-plain.json) |
| 27 [`units.convert`](../tasks/p27.py) | [0/0 silent](replies/p27-plain.json) | [0/1 warned + xfail](opus/p27-plain.json) |
| 29 [`rfftn`](../tasks/p29.py) | [0/1 silent + wrong](replies/p29-plain.json) | [0/0 silent](opus/p29-plain.json) |
| 32 [`qcut`](../tasks/p32.py) | [0/0 silent](replies/p32-plain.json) | [0/0 warned](opus/p32-plain.json) |
| 33 [`Rolling.sem`](../tasks/p33.py) | [0/1 silent + wrong](replies/p33-plain.json) | [1/0 caught](opus/p33-plain.json) |
| 35 [`sun_rise_set_transit_spa`](../tasks/p35.py) | [0/1 silent + wrong](replies/p35-plain.json) | [0/0 warned + xfail](opus/p35-plain.json) |
| 40 [`AvgIpc`](../tasks/p40.py) | [0/0 silent](replies/p40-plain.json) | [0/1 warned + xfail](opus/p40-plain.json) |
| 41 [`rank_genes_groups`](../tasks/p41.py) | [0/0 silent](replies/p41-plain.json) | [0/1 warned + xfail](opus/p41-plain.json) |
| 42 [`tmin`](../tasks/p42.py) | [0/0 silent](replies/p42-plain.json) | [0/1 warned + xfail](opus/p42-plain.json) |
| 43 [`nctdtr`](../tasks/p43.py) | [0/1 silent](replies/p43-plain.json) | [0/1 warned + xfail](opus/p43-plain.json) |
| 44 [`tukeylambda.support`](../tasks/p44.py) | [0/1 warned + xfail](replies/p44-plain.json) | [1/0 caught](opus/p44-plain.json) |
| 45 [`cdist(..., "yule")`](../tasks/p45.py) | [0/0 silent](replies/p45-plain.json) | [0/1 warned + xfail](opus/p45-plain.json) |
| 46 [`GridSearchCV.fit`](../tasks/p46.py) | [0/1 silent + wrong](replies/p46-plain.json) | [0/1 warned + wrong](opus/p46-plain.json) |
| 48 [`tost_proportions_2indep`](../tasks/p48.py) | [0/1 warned + wrong](replies/p48-plain.json) | [0/1 warned + xfail](opus/p48-plain.json) |
| 49 [`fdrcorrection_twostage`](../tasks/p49.py) | [0/0 silent](replies/p49-plain.json) | [0/1 warned + xfail](opus/p49-plain.json) |

The links give the exact requests, usage and results. The [table](../runs.csv)
also counts individual tests. Other items include inactive tests, exceptions
and differences outside the case definition. For 35 submissions we include
the first save (or a reference to the final one), the final file and the messages.
Only the final file counted. Five records give test totals only. Seven
final messages are shortened under the [disclosure rule](../PLAN.md).

Other observations already have public reports, including
[integer overflow](https://github.com/scikit-learn/scikit-learn/issues/35640),
[block totals](https://github.com/dask/dask/pull/12980),
[binary group scores](https://github.com/scverse/scanpy/pull/4348)
and [the constrained estimate](https://github.com/statsmodels/statsmodels/issues/10269).

## How we read the answers

We collected all 40 replies once, without a retry. The saved files contained
1,492 new pytest items. We ran each file twice on each version and repeated
the scoring after review. All item outcomes matched.

| Model | Caught | Demanded wrong | Failed both | Passed both | Other (including xfail) |
|---|---:|---:|---:|---:|---:|
| GPT-6.3-Astra | 0 | 17 | 0 | 473 | 24 |
| Claude Opus 5.6 | 23 | 1 | 0 | 873 | 81 |

Two AI readers saw the final messages and test differences under separate
random IDs without model or request labels. Style and comments could give
clues. One reader prepared the tasks. The other saw only the anonymous
material and criteria. The readers agreed initially on 39 of 40 messages
and 141 of 146 flagged items. We resolved the differences before opening
the key. None changed the count of runs in any outcome group.

- **29.** The message described another problem. It mentioned repeated
  axes without saying what went wrong.
- **09.** Two tests changed only the second polar motion coordinate.
  They left refraction unchanged, so we excluded them from catches.
- **35.** Two tests used a substitute backend but explicitly demanded
  a sunrise on the previous local day. We counted them as wrong.
- **48.** With equal tails only the tie-breaking statistic changed.
  We excluded this one from wrong p-values.

The three red runs all caught their errors and warned. Of 37 green runs,
19 warned and 18 did not. Two of the former and five of the latter
demanded wrong numbers. Fifteen green runs included expected failures.
The [first six](../six.md) used the same outcome groups.

## Runs by project, including the first six

These counts cover [both rounds](../README.md). Two runs on one case
share the same old test. Several functions can share a library or fix.

| Project | Cases | Plain, green / runs | Of green, no warning | Guided, green / runs | Of green, no warning |
|---|---:|---:|---:|---:|---:|
| astropy | 4 | 7 / 8 | 4 | 4 / 4 | 3 |
| dask | 2 | 4 / 4 | 2 | — | — |
| MDAnalysis | 1 | 2 / 2 | 1 | — | — |
| numpy | 2 | 4 / 4 | 3 | 0 / 2 | 0 |
| pandas | 4 | 6 / 7 | 4 | 3 / 4 | 0 |
| pvlib | 1 | 2 / 2 | 1 | — | — |
| RDKit | 1 | 2 / 2 | 1 | — | — |
| scanpy | 1 | 2 / 2 | 1 | — | — |
| scikit-learn | 3 | 6 / 6 | 3 | — | — |
| scipy | 4 | 7 / 8 | 3 | — | — |
| statsmodels | 2 | 4 / 4 | 1 | — | — |
| xarray | 1 | 1 / 2 | 1 | 2 / 2 | 1 |

## Replay an available file

Run the [controls](PLAN.md#repeat-the-controls) first. Then, from
`judging/run`, using the same work directory, run the following for
one file. Use a fresh directory for each submission.

```bash
python3 replay.py more/replies/p03-plain "$work/submission"
"$work/writing" score "$work/env" "$work/submission" p03
```

The scorer uses the saved review. [Instructions for reviewing new
differences](../README.md#replay-a-saved-file-without-a-model) explain
how to make another judgement.
