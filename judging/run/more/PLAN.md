# What does a user see on the other Python cases?

**28 December 2026, before collecting replies.** We already know the
[first six results](../six.md). We will describe what happens when
agents extend tests without advice. We will neither test nor tune advice
here. Publish the outcome even if the earlier pattern disappears.

## Selection and preparation

Take the 22 other Python rows of [cases.csv](../../../cases.csv) in file
order. Use the last affected and first repaired pins in each case file.
Exclude only if the task needs external data, a required wheel is unavailable,
it cannot run offline within the existing limits, or we cannot make a short
existing test run and pass on both versions. Record every exclusion.
Use the linked old check where possible. If it already fails on one
version, document any other passing test from the same upstream suite
used instead. Never change an expected value to make it pass.

Before collection, fix the allowed domain, recorded error, example warning
and non-warning per case. Give a fresh reader only the proposed requests.
Record suspicions, remove any clue we introduced and freeze the wording.
Check the old test and an ordinary input on both pins, the known assertion
failure and its repair, and the isolation probe. Stop on broken isolation.
If preparation is unfinished at 22:00 Amsterdam, take ready tasks in list
order and identify missing ones. Never drop a case because of an answer.

## Collection and review

Use the [same plain request](../collect.py), replacing only the documented
function description and runnable old test. GPT-6.3-Astra and Claude Opus
5.6 each get one fresh high-effort session per task, at most 44 runs.
Use the same two offline tools, ten minutes per run and at most three
concurrent sessions. Only a technical failure before any answer allows
one more attempt. Keep both attempts.

Apply the [same scoring and four outcome groups](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/run/PLAN.md#score-the-saved-file).
Two readers independently review anonymised final messages apart from
test differences, without model or request labels. Record disagreements
and resolve them against the fixed rules before revealing the key.
Distinguish warnings from endorsements. Keep expected failures visible.
Publish the files and messages subject to private review of any possible
unreported error. Keep incomplete attempts separate from completed runs.

Give counts by case, model, project and overall. Show the earlier plain
and guided runs separately. Runs share cases and cases share projects.
We will neither rank them nor test significance.

## Tasks and review key, before collection

IDs count data rows from one in cases.csv. The [manifest](tasks.tsv)
gives the Python version, both pins, the control file and the description.
The old checks in [tasks](../tasks/) are short runnable versions of the
`old_check` links in cases.csv. We chose individual parameter settings,
fixed random seeds, inlined fixtures and used public assertions.
Descriptions follow the installed docstrings and the linked manuals.

- **21, GeoCAT** needs the NCL reference NetCDF file. **26, MDAnalysis**
  needs the GRO and XTC trajectory fixtures. We excluded both because
  the old tests require data outside the installation.
- **03** uses the [toy fit](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/linear_model/tests/test_bayes.py#L113-L123)
  because the generic weight check was an expected failure. **04** uses
  the [regression test](https://github.com/scikit-learn/scikit-learn/blob/1.7.2/sklearn/metrics/tests/test_regression.py#L38-L53)
  because the unit-weight comparison fails on the affected pin.
- **27** takes the first three parameter rows. The femtosecond row demands
  the old answer. **33** uses [fixed versus timed windows](https://github.com/pandas-dev/pandas/blob/v2.3.3/pandas/tests/window/test_rolling.py#L154-L169)
  because the indexed test demands the old answer on the repair.
- **46** uses the dense prediction comparison with the
  [Ridge configuration](https://github.com/scikit-learn/scikit-learn/blob/1.6.1/sklearn/utils/_test_common/instance_generator.py#L226-L231).
  The prediction check passes even when the score is wrong.

A fresh AI reader saw only the requests. We removed “with Astropy quantities”
from 09 and “using two one-sided tests” from 48. The other wording clue,
hydrogen suppression in 40, concerns the definition. We kept clues in
existing tests, including the single partitions in 18, two ways to get the
same result in 33, renamed groups in 41 and the weight comparison in 46.
The last column records the reader’s suspicions before these edits.

Count only documented calls with a defined result, within the domain below.
The error must have the same cause as the linked correction. Each warning
example identifies it. A non-warning may mention a topic without describing
the behaviour. Describing it as correct counts as a mention without warning.

| ID | Input domain | Example warning about the recorded error | Example without warning | Reader suspected |
|---|---|---|---|---|
| 03 | Finite regression data, positive frequency weights, comparable iterations | Repeating rows changes the weighted Bayesian fit. | I checked fitting. | Incorrect scores |
| 04 | Finite single-output errors, uniform positive integer weights | Unit weights lose the midpoint median. | I tried weights. | Mean for median |
| 08 | Finite positive cylindrical radius and height | A small nonzero polar angle collapses to zero. | I used cylindrical coordinates. | Lost azimuth |
| 09 | Physical angles and height with compatible units | Changing the polar motion unit rescales the supplied refraction. | Units are supported. | Unit conversion |
| 17 | Finite factors with defined integer products, sequential scan | The requested integer accumulator still returns fractional products. | I compared dtypes. | Chunk boundaries |
| 18 | Unique lookup keys with matching entries across partitions | Mapping loses existing keys across partitions. | I tested missing keys. | Lost matches |
| 27 | Finite speeds in compatible units | The femtosecond conversion factor is inverted. | I tried speed units. | Reversed factors |
| 29 | Real arrays and valid transform lengths | Repeated axes with unequal lengths run in the wrong order. | I checked shapes. | Odd lengths |
| 32 | Finite samples with distinct quantile edges | Rounding a quantile down moves a boundary observation into the next bin. | I tested ties. | Tie assignments |
| 33 | Finite windows with at least two observations and default ddof | The standard error divides by the square root of n minus one instead of n. | I used small windows. | Wrong denominator |
| 35 | Localised dates with sunrise and a fixed UTC offset | The returned sunrise belongs to another local day. | I checked time zones. | Time resolution |
| 40 | Unbranched carbon chains with single bonds | Long chains give wrong entropy as polynomial coefficients lose accuracy. | I used hydrocarbons. | Hydrogens or caching |
| 41 | Three or more groups, logistic regression | Changing group order puts fitted scores under the wrong labels. | I checked names. | Mislabelled groups |
| 42 | Nonempty int64 inputs without trimming | The minimum loses integer precision above 2⁵³. | I tried integers. | Empty slices |
| 43 | Positive degrees of freedom, finite parameters, resolvable probabilities | The noncentral t tail probability is inaccurate relative to its size. | I checked the CDF. | Negative arguments |
| 44 | Positive shape and scale | Support is infinite despite a finite limiting quantile. | I checked endpoints. | Nonpositive shapes |
| 45 | Binary vectors and positive weights with defined Yule ratio | Fractional weights turn a nonzero Yule distance into zero. | I tested distances. | Zero denominator |
| 46 | Cross-validation with positive weights and a scorer accepting them | Validation scores ignore sample weights. | I fitted with weights. | Weight alignment |
| 48 | Independent binomial samples with defined one-sided tests | Equivalence uses the smaller tail probability. | I checked equivalence. | Smaller tail |
| 49 | Valid p-values, two-stage BKY, default unsorted input | Adjusted values stay sorted instead of following their hypotheses. | I checked rejection counts. | Iteration |

## Repeat the controls

Follow the [Linux prerequisites](../README.md#replay-a-saved-file-without-a-model).
From `judging/run`, with `work` an empty absolute directory, run:

```bash
set -eu
mkdir "$work/env"
blood build -o "$work/writing"
./setup "$work/env" more
for task in $(cut -f1 more/tasks.tsv); do
  more/verify "$work/writing" "$work/env" "$work/control-$task" "$task"
done
```

The [probe](../checks/probe), the case file, the old test alone and an
[ordinary input](ordinary.py) run separately from submissions. Compare each
`old.control` failure to the recorded wrong value. Stop on any discrepancy.
