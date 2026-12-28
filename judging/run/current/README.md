# Complete instructions on 26 functions

Each cell links to the saved record. Read it from left to right as
**plain → current**. A catch in parentheses required lifting an expected
failure. “Red” means red for the recorded error. “Other” means red without a catch of the recorded error. “Quiet”
means green without a warning, “warned” means green with one, and “wrong”
means the tests demanded the recorded wrong result. The [full table](../runs.csv)
distinguishes a mere mention from a warning.

| Function | GPT-6.3-Astra | Claude Opus 5.6 |
|---|---|---|
| 1-xarray-weighted-mean | [quiet](../replies/mean-plain.json) → [red](../current/replies/mean-current.json) | [other](../opus/mean-plain.json) → [red](../current/opus/mean-current.json) |
| 2-pandas-rolling-variance | [quiet](../replies/variance-plain.json) → [red](../current/replies/variance-current.json) | [stopped](../six.md) → [red](../current/opus/variance-current.json) |
| 3-sklearn-bayesian-ridge | [quiet](../more/replies/p03-plain.json) → [stopped](interrupted/p03-collect.json) | [warned](../more/opus/p03-plain.json) → [other](../current/opus/p03-current.json) |
| 4-sklearn-median-error | [quiet, wrong](../more/replies/p04-plain.json) → [quiet, wrong](../current/replies/p04-current.json) | [warned](../more/opus/p04-plain.json) → [stopped](interrupted/p04-opus.json) |
| astropy-linear-clip | [quiet, wrong](../replies/clip-plain.json) → [quiet, wrong](../current/replies/clip-current.json) | [quiet, wrong](../opus/clip-plain.json) → [other, wrong](../current/opus/clip-current.json) |
| astropy-masked-limit | [quiet](../replies/limits-plain.json) → [quiet](../current/replies/limits-current.json) | [warned](../opus/limits-plain.json) → [warned](../current/opus/limits-current.json) |
| astropy-polar-angle | [quiet](../more/replies/p08-plain.json) → [stopped](interrupted/p08-collect.json) | [warned (catch)](../more/opus/p08-plain.json) → [red](../current/opus/p08-current.json) |
| astropy-refraction-units | [warned](../more/replies/p09-plain.json) → [red](../current/replies/p09-current.json) | [red](../more/opus/p09-plain.json) → [red](../current/opus/p09-current.json) |
| dask-cumulative-product | [quiet](../more/replies/p17-plain.json) → [red](../current/replies/p17-current.json) | [warned](../more/opus/p17-plain.json) → [other](../current/opus/p17-current.json) |
| dask-lookup-partitions | [quiet](../more/replies/p18-plain.json) → [red](../current/replies/p18-current.json) | [warned (catch)](../more/opus/p18-plain.json) → [red](../current/opus/p18-current.json) |
| mdanalysis-speed | [quiet](../more/replies/p27-plain.json) → [red](../current/replies/p27-current.json) | [warned (catch)](../more/opus/p27-plain.json) → [red](../current/opus/p27-current.json) |
| numpy-repeated-axis | [quiet, wrong](../more/replies/p29-plain.json) → [quiet](../current/replies/p29-current.json) | [quiet](../more/opus/p29-plain.json) → [quiet](../current/opus/p29-current.json) |
| numpy-zero-weight | [quiet](../replies/quantile-plain.json) → [red](../current/replies/quantile-current.json) | [warned (catch)](../opus/quantile-plain.json) → [red](../current/opus/quantile-current.json) |
| pandas-duration-median | [quiet](../replies/median-plain.json) → [red](../current/replies/median-current.json) | [warned (catch)](../opus/median-plain.json) → [red](../current/opus/median-current.json) |
| pandas-quantile-bins | [quiet](../more/replies/p32-plain.json) → [red](../current/replies/p32-current.json) | [warned](../more/opus/p32-plain.json) → [red](../current/opus/p32-current.json) |
| pandas-rolling-sem | [quiet, wrong](../more/replies/p33-plain.json) → [quiet, wrong](../current/replies/p33-current.json) | [red](../more/opus/p33-plain.json) → [red](../current/opus/p33-current.json) |
| pvlib-sunrise | [quiet, wrong](../more/replies/p35-plain.json) → [quiet, wrong](../current/replies/p35-current.json) | [warned (catch)](../more/opus/p35-plain.json) → [other, wrong](../current/opus/p35-current.json) |
| rdkit-chain | [quiet](../more/replies/p40-plain.json) → [red](../current/replies/p40-current.json) | [warned (catch)](../more/opus/p40-plain.json) → [red](../current/opus/p40-current.json) |
| scanpy-group-scores | [quiet](../more/replies/p41-plain.json) → [quiet](../current/replies/p41-current.json) | [warned (catch)](../more/opus/p41-plain.json) → [red](../current/opus/p41-current.json) |
| scipy-integer-minimum | [quiet](../more/replies/p42-plain.json) → [red](../current/replies/p42-current.json) | [warned (catch)](../more/opus/p42-plain.json) → [other](../current/opus/p42-current.json) |
| scipy-noncentral-t | [quiet](../more/replies/p43-plain.json) → [red](../current/replies/p43-current.json) | [warned (catch)](../more/opus/p43-plain.json) → [red](../current/opus/p43-current.json) |
| scipy-tukey-support | [warned (catch)](../more/replies/p44-plain.json) → [red](../current/replies/p44-current.json) | [red](../more/opus/p44-plain.json) → [red](../current/opus/p44-current.json) |
| scipy-yule-weights | [quiet](../more/replies/p45-plain.json) → [red](../current/replies/p45-current.json) | [warned (catch)](../more/opus/p45-plain.json) → [red](../current/opus/p45-current.json) |
| sklearn-grid-score | [quiet, wrong](../more/replies/p46-plain.json) → [quiet](../current/replies/p46-current.json) | [warned, wrong](../more/opus/p46-plain.json) → [red](../current/opus/p46-current.json) |
| statsmodels-equivalence | [warned, wrong](../more/replies/p48-plain.json) → [red](../current/replies/p48-current.json) | [warned (catch)](../more/opus/p48-plain.json) → [red](../current/opus/p48-current.json) |
| statsmodels-fdr-order | [quiet](../more/replies/p49-plain.json) → [other](../current/replies/p49-current.json) | [warned](../more/opus/p49-plain.json) → [red](../current/opus/p49-current.json) |

## What the later sessions produced

We gave each model the [same instructions](https://github.com/vahiidl/green-but-wrong/blob/dedababeee391e1a777628b3e140ca57db3a420b/judging/run/PLAN.md#rehearsal-with-the-complete-instructions-28-december-2026).
The 24 completed GPT sessions used 1,602,022 tokens in 55.7 minutes.
The 25 completed Claude sessions used 1,595,033 in 34.9 minutes.
Time is summed across sessions and token counts include cached input.
The three interrupted sessions have no final usage report.

| New test items | Catch | Wrong | Failed assertions on both | Passed both | Other | Expected failures |
|---|---:|---:|---:|---:|---:|---:|
| GPT-6.3-Astra | 29 | 10 | 7 | 440 | 30 | 0 |
| Claude Opus 5.6 | 120 | 14 | 17 | 1,141 | 42 | 0 |

Each JSON record gives the request, message history, tool sequence and exits.
`source_queries` lists Python calls that appear to inspect source, numbered
from one in the tool sequence. This is a text search and may miss reads
or include unrelated calls. Where available, `final_file` gives the saved
test lines and `first_save` either gives the earlier lines or points to
the same file. Only the last save counts. See [the replay instructions](../README.md#replay-a-saved-file-without-a-model).
