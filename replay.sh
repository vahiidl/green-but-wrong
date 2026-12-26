#!/usr/bin/env bash
# Rebuild pinned environments from nothing, replay every check, save raw logs.
# Needs bash, git, uv and network access. Agent runs are not repeated; the
# tests they wrote are scored again. Use UV_NO_CACHE=1 for a cold download.
set -uo pipefail
cd "$(dirname "$0")"
unset PYTHONPATH VIRTUAL_ENV
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1
envs=.replay/venvs; logs=logs
rm -rf .replay "$logs"; mkdir -p "$envs" "$logs/setup" "$logs/agent"
start=$SECONDS

setup() {
  local py=3.12; [[ $1 == xarray-* ]] && py=3.13
  uv venv -q --python "$py" "$envs/$1" &&
    uv pip install --python "$envs/$1" -r "envs/$1.txt" &&
    uv pip freeze --python "$envs/$1"
}
names=(xarray-buggy xarray-fixed pandas-buggy pandas-fixed sklearn-buggy sklearn-mid sklearn-fixed)
pids=()
for n in "${names[@]}"; do setup "$n" >"$logs/setup/$n.log" 2>&1 & pids+=($!); done
for i in "${!pids[@]}"; do wait "${pids[$i]}" || { echo "setup failed: ${names[$i]}, see $logs/setup"; exit 1; }; done
echo "dependencies installed in $((SECONDS - start)) s"; start=$SECONDS

run() { # run <log name> <env> <pytest arguments>
  local log=$1 env=$2; shift 2
  PYTHONPATH=. timeout 300 "$envs/$env/bin/python" -m pytest -q --tb=short -rfE -p no:cacheprovider \
    --junitxml="$logs/$log.xml" "$@" >"$logs/$log.log" 2>&1
  echo "exit code $?" >>"$logs/$log.log"
}
for s in buggy fixed; do
  "$envs/xarray-$s/bin/python" repro/xarray_11867.py >"$logs/repro-xarray-$s.log" 2>&1 &
  run "own-tests-xarray-$s" "xarray-$s" --pyargs xarray.tests.test_weighted &
  run "rule-xarray-$s" "xarray-$s" -rP checks/test_xarray_weighted_mean.py &
  run "rule-pandas-$s" "pandas-$s" -rP checks/test_pandas_rolling_var.py &
done
for s in buggy mid fixed; do run "rule-sklearn-$s" "sklearn-$s" -rP checks/test_sklearn_weights.py & done
wait
for s in buggy fixed; do
  for t in blind/runs/*/work/test_weighted_mean_agent.py; do
    [[ -e $t ]] || continue
    r=$(basename "$(dirname "$(dirname "$t")")")
    run "agent/$r-$s" "xarray-$s" "$t" &
  done
done
wait
echo "checks finished in $((SECONDS - start)) s"
"$envs/xarray-fixed/bin/python" summarise.py | tee "$logs/summary.txt"
exit "${PIPESTATUS[0]}"
