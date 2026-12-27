# Julia and R candidates

Run one case at a time on a shared machine, for example `./replay julia-quantile-shape`.
Use `./replay again julia-quantile-shape` before installing another case.
Each install replaces the environment folder. See `logs/summary.txt` and
the corresponding `logs/rule-*` and `logs/own-tests-*` files after each run.

These cases need Docker Engine with relative bind mounts (tested on Linux
x86-64 with Docker 28) and git. The Julia 1.4 case also uses GNU sed. The image digest pins the runtime and system
libraries. Docker can reuse the same layers across environments. This avoids
unpacking Julia for every commit and building R and its dependencies locally.
Only setup needs the network. The trials and upstream tests run offline with
read-only mounts. Each pair uses a fix and its first parent.

## Julia

Julia loads the checked-out Statistics.jl project via `--project=.`.
The upstream command runs the complete `test/runtests.jl` in each checkout.
Counts below are rule violations before and after the fix.

- `julia-quantile-shape` — [report](https://github.com/JuliaStats/Statistics.jl/issues/204),
  [fix](https://github.com/JuliaStats/Statistics.jl/pull/205). 156/351 → 0/351.
  For [1, 2] at probability 0.5 with alpha 0 and beta 1, the column returned
  1.5 and the vector 1. Julia 1.11.7. Both suites passed (quantile test set 119 → 120).
- `julia-quantile-width` — [report](https://github.com/JuliaStats/Statistics.jl/issues/144),
  [fix](https://github.com/JuliaStats/Statistics.jl/pull/145). 30/240 → 0/240.
  The first quartile of [-68, 60] was -100 instead of -36. Both suites passed
  on Julia 1.9.4 (117 quantile checks each and 12 new overflow checks after).
  Julia 1.11.7 reproduced the numbers but both suites stopped at an unrelated
  exception type for `middle(Int[])`.
- `julia-range-mean` — [report](https://github.com/JuliaLang/julia/issues/50982),
  [earlier report](https://github.com/JuliaStats/Statistics.jl/issues/120),
  [earlier patch](https://github.com/JuliaStats/Statistics.jl/pull/115),
  [fix](https://github.com/JuliaStats/Statistics.jl/pull/150). 8/20 → 0/20.
  A singleton range at 2^62 returned −2^62. Both suites passed on Julia 1.9.4
  (range test set 18 → 25).
- `julia-integer-mean` — [report](https://github.com/JuliaStats/Statistics.jl/issues/22),
  [fix](https://github.com/JuliaStats/Statistics.jl/pull/25). 75/336 → 0/336.
  Averaging two copies of 2^62 gave −2^62. Julia 1.9.4 reproduced the numbers
  but the old suites expected another exception type for `mean(())`. Julia
  1.4.2 initially loaded its bundled Statistics on both sides (75/336 each,
  both suites failed). Following [upstream CI](https://github.com/JuliaStats/Statistics.jl/blob/97c743d/.travis.yml),
  the replay changes only the project UUID and checks the loaded source path.
  Both suites then passed (mean test set 54 → 64).

## R

The R language file takes a git URL in `toolchain` and expects a package with
a `tests/` folder. R 4.1.3 builds the checked-out source into a binary archive
inside the pinned r-base image. Host `find` and `tar` unpack it into the
environment. The test scripts use the same library as the trials. The check
uses each script's exit status. It does not count individual assertions.
Some matrixStats scripts generate random inputs.

- `r-mad-subset` — [maintainer report and fix](https://github.com/HenrikBengtsson/matrixStats/commit/b72d43881db55ef9b47ee40e223f445169ed577d).
  174/324 → 0/324. On [1, 1, 2], the unscaled median absolute deviation
  for positions 2 and 3 was 0 instead of 0.5. Both `weightedVar_etal.R` runs passed.
- `r-mixed-addition` — [maintainer report and fix](https://github.com/HenrikBengtsson/matrixStats/commit/9f09f2977008ebe4f53fe66fc6b95acf9a709c1d).
  16/20 → 0/20. Reversing the addends in 1.5 + (−2) gave −1 instead of −0.5.
  Both `x_OP_y.R` runs passed.
- `r-frequency-variance` — [report](https://github.com/HenrikBengtsson/matrixStats/issues/72),
  [fix](https://github.com/HenrikBengtsson/matrixStats/commit/b121ae781446037d3d9bc43701c57d96584de1d0).
  672/702 → 0/702. Values [1, 3] with frequencies [1, 2] gave variance
  1.7777777777777777 instead of 1.3333333333333333. Both `weightedVar.R` runs passed.
  R 4.4.3 compiled the two newer cases above but failed here because
  `DOUBLE_XMAX` was undeclared. R 4.1.3 built all four pairs without source changes.
- `r-array-variance` — [report](https://github.com/HenrikBengtsson/matrixStats/issues/185),
  [fix](https://github.com/HenrikBengtsson/matrixStats/commit/fdab1bc6d2957ddd30388a8818b89471bb316f1f).
  78/81 → 0/81. With the row mean supplied, [1, 1, 1, 2] gave variance
  0.375 instead of 0.25. Both `rowVars.R` runs passed.

## Screened out before replay

- [Statistics.jl #96](https://github.com/JuliaStats/Statistics.jl/pull/96) documents an aliasing restriction. It did not change the calculation.
- [Statistics.jl #184](https://github.com/JuliaStats/Statistics.jl/pull/184) concerns rounding below the absolute tolerance on the reported small ranges.
- [matrixStats #170](https://github.com/HenrikBengtsson/matrixStats/issues/170) can select a missing index. [Weighted means with missing values](https://github.com/HenrikBengtsson/matrixStats/commit/c5f1b04) can return NaN. We wanted finite wrong numbers.
- [Weighted median with zero weights](https://github.com/HenrikBengtsson/matrixStats/commit/e48e722) changed the handling of ties too. I did not isolate a finite example.
- [zoo lag](https://github.com/cran/zoo/commit/74d0757830c6a88c66ce271a3c63b88aaeab963a) involved uninitialized memory. I excluded it because the value could vary.

## Worked examples

Each expression ran directly as a probe in the generated program on both
revisions. All eight missed the hand calculation on the parent and agreed
within tolerance on the fix. See each case's `example source` for the arithmetic.

| Case | Parent | Fix | Hand calculation |
|---|---:|---:|---:|
| julia-quantile-shape | 3 | 2.5 | 2.5 |
| julia-quantile-width | −132 | −4 | −4 |
| julia-range-mean | −1 | 9.223372036854776e18 | 2^63 − 1 rounded to Float64 |
| julia-integer-mean | −4.611686018427388e18 | 4.611686018427388e18 | 2^62 |
| r-mad-subset | 3 | 1 | 1 |
| r-mixed-addition | 2 | 2.5 | 2.5 |
| r-frequency-variance | 2 | 1.3333333333333333 | 4/3 |
| r-array-variance | 2.5 | 1.6666666666666665 | 5/3 |
