# Julia and R candidates

Run one case at a time on a shared machine, for example `./replay julia-quantile-shape`.
Use `./replay again julia-quantile-shape` before installing another case.
Each install replaces the environment folder. See `logs/summary.txt` and
the corresponding `logs/rule-*` and `logs/own-tests-*` files after each run.

These cases need Docker Engine with relative bind mounts (tested on Linux
x86-64 with Docker 28) and git. The image digest pins the runtime and system
libraries. Docker can reuse the same layers across environments. This avoids
unpacking Julia for every commit and building R and its dependencies locally.
Only setup needs the network. The trials and upstream tests run offline with
read-only mounts. Each pair uses a fix and its first parent.

## Julia

Julia 1.11.7 loads the checked-out Statistics.jl project via `--project=.`.
The upstream command runs the complete `test/runtests.jl` in each checkout.
Counts below are rule violations before and after the fix.

- `julia-quantile-shape` — [report](https://github.com/JuliaStats/Statistics.jl/issues/204),
  [fix](https://github.com/JuliaStats/Statistics.jl/pull/205). 156/351 → 0/351.
  For [1, 2] at probability 0.5 with alpha 0 and beta 1, the column returned
  1.5 and the vector 1. Both suites passed (quantile test set 119 → 120).
