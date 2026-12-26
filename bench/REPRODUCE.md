# Reproducing the comparison

Use the repository root, Linux x86-64, Python 3, uv 0.13.12 and the Blood
0.0.23 build prerequisites from the README. We used the checker
and the 23 Python cases as they were in commit 68b9d12.
The following Bash commands use a new scratch directory under an existing
writable directory. Set SCRATCH to that parent. The driver resumes existing
CSVs, so work on a fresh copy. The last two commands write under $W/bench.

```bash
set -eu
export W=$(mktemp -d "$SCRATCH/comparison.XXXXXX")
mkdir -p "$W"/{bench,fair,source,tmp}
cp bench/*.py "$W/bench/"
git archive 68b9d12 cases | tar -x -C "$W"
git archive 68b9d12 scicheck | tar -x -C "$W/source"
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV HEAVY
export TMPDIR="$W/tmp" PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
export HYPOTHESIS_STORAGE_DIRECTORY="$W/hyp" MPLCONFIGDIR="$W/mpl"
export MKL_NUM_THREADS=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMBA_NUM_THREADS=2
(cd "$W/source/scicheck" && timeout 500 blood run scicheck.builder.main -- "$W/scicheck")
while read -r name; do
    awk -v key="$name" '/^## / {on=($2==key); next} on && NF {print}' bench/versions.txt > "$W/pins"
    py=$(awk 'NR==1 {print $2}' "$W/pins")
    tail -n +2 "$W/pins" > "$W/packages"
    timeout 60 uv venv --python "$py" "$W/$name"
    timeout 300 uv pip install --python "$W/$name" -r "$W/packages"
    timeout 20 uv pip freeze --python "$W/$name" > "$W/$name/after"
done < <(awk '/^## / {print $2}' bench/versions.txt)
timeout 30000 python3 "$W/bench/run.py" scicheck gemtest same100 natural100
timeout 2400 python3 "$W/bench/run.py" gemtest8
```

[Versions](versions.txt) list all 26 original environments and 20 GeMTest
replacements. We installed the case pins first, then Hypothesis, GeMTest
and mutmut with the initial freeze as constraints. GeMTest requires pytest
below 9. After the first 14 runnable cases passed on repair, we replaced
pytest 9.2.0 with 8.4.2 in copies for the other nine. We verified all other
existing packages stayed unchanged. Mutmut was installed but never evaluated.

For one case, keep only its file in `$W/cases` and build only the
environments named in its `run:` lines before the last two commands. Build
the matching `fair/` environments from the version list too, if there are any.

[bounds.py](bounds.py) prints the rows of [bounds.csv](bounds.csv) for one
bound. Its header has the command. We added it after a reviewer asked how
much the ranges matter. The reviewer saw 15 of 20 for the widest range with
the full driver and the same seeds. The two scripts draw in a different
order.

## Changes to the plan

- We dropped the runs with a budget of 30 seconds. The machine was shared
  and rarely free. The decision rule for that budget was never tested.
- We dropped mutmut, because it answers another question.
- The transform with a repeated axis now draws both lengths independently.
  An earlier instruction of ours had set one of them to 1.
- Nine GeMTest cases needed an older pytest.
- The ranges and the results were first committed in a private working copy,
  the ranges before their first run. This history shows them together.

## Reading the evidence

- [Runs](runs.csv) has 48 case-version pairs, including both broken median
  error releases and both repaired Bayesian ridge releases. We require a hit
  on both broken releases for that seed. [Replacement runs](fair.csv) replace
  only the 60 unavailable GeMTest rows. GeMTest evaluates the source and
  reference as two branches of the same function on its exhaustive input grid.
- [Grouped failures](grouped.csv) resolves all 20 raw error rows. Every
  statsmodels 0.13 equivalence report grouped a numerical assertion with
  division by zero for separate inputs. We read the reports and recalculated
  each shrunk numerical pair. These count as hits. Reproduction leaves the
  grouped tracebacks in $W/*.log. No health check fired.
- Hypothesis uses seeds 0–19, default health checks, no database or deadline.
  Input and size describe the reported counterexample after shrinking. The last
  input column keeps the initial mismatch. For grouped exceptions use grouped.csv
  for the shrunk values. Sizes count scalar choices, including units or dtype,
  excluding constants and derived lengths. We counted checker sizes by hand.
- Each process starts fresh. Load is the one-minute average at launch.
  Shared measurements include startup and imports and should not be ranked.
  After 360 same-choice trials we introduced shared machine slots and resumed
  an interrupted Dask trial. Later we ran short trials directly with OpenBLAS
  and OMP increased from one to two threads and NUMBA set to two. The switch
  followed seed 0 of broken rolling SEM and the first 40 replacement trials.
  All natural runs used the latter settings. No queue wait counts in seconds.
- [Lines](lines.csv) excludes comments and blanks. Grid counts recorded
  executable keys. Omitting zero tolerances, default size-one lines and one
  probe-only setup reduces 237 to 220 versus 225 for same choices. Facts are
  rule, scope, units, tolerance reason and example source. Shared Python
  helpers count once. Natural replaces the same-choice strategies and
  decorators with the NATURAL entries, composites, shared rendering functions
  and 13 adapter lines. The checker of that commit could write a
  standalone test. We removed that later and the measured runs did not use it.
  The same-choice arm met the planned 21-case and line-count thresholds on
  recorded files. The line comparison changes if defaults are omitted. Only
  one rule failed on repairs, below the trigger of more than two.

## What the strategy writer knew

Before any run we accepted the extra facts a rule author would know.
The brief included units, tolerance and reasons, input names and types,
and xarray group names. Units named all three refraction choices. The writer
recognized xarray-weighted-mean, pandas-rolling-variance,
sklearn-bayesian-ridge, sklearn-median-error, pandas-rolling-sem,
sklearn-grid-score, sklearn-ridge-scale and statsmodels-fdr-order.
They suspected pandas-duration-median, pandas-quantile-bins,
scipy-integer-minimum and astropy-linear-clip. We froze the supplied file
before correcting our mistaken instruction to default n to one for
numpy-repeated-axis. Both free lengths draw independently from 1 to 64.
Import natural.py through the driver. Its separate author self-check
expects the original private brief.
