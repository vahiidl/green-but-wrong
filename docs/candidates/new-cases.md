# Replays from the life sciences study

## Distributions.jl 1727

[Report](https://github.com/JuliaStats/Distributions.jl/issues/1726) ·
[Fix](https://github.com/JuliaStats/Distributions.jl/pull/1727) ·
[MIT](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/LICENSE.md#L1)

Julia 1.9.4, Distributions 0.25.95 and 0.25.96. Run
`./replay distributions-truncated-quantile` or the two commands in
`cases/distributions-truncated-quantile.jl`. All three standalone inputs
gave infinity before and 1 after. The reported normal has positive density
all the way to 1, so no smaller value can include all the probability.

**Accepted.** The [old assertion](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/test/truncate.jl#L94)
compared the integer and Float32 calls. The old driver used bounds 3 and 5.
With the reported distribution both calls gave positive infinity and the
assertion passed. Replacing just the second call with `maximum(d)` failed
on 0.25.95 and passed on 0.25.96.

To repeat the 321 passing checks, use the v0.25.95 checkout and a Julia
environment with Distributions 0.25.95, JSON 0.21.4, ForwardDiff 0.10.39,
FiniteDifferences 0.12.35 and StatsFuns 1.4.0. For the single assertion
run the second command with each release in turn, keeping the old test file.

```sh
julia --project=@trial -e 'using Test, Random; Random.seed!(345679); include("test/testutils.jl"); @testset "truncate" begin include("test/truncate.jl") end' Normal
julia --project=@trial -e 'using Distributions, Test; d=truncated(Normal(0.1,0.01),0,1); line=readlines("test/truncate.jl")[94]; include_string(Main,line); include_string(Main,replace(line,"quantile(d, Float32(1.0))"=>"maximum(d)"))'
```

The fix clips values outside the interval. It can leave a quantile just
inside it. With means 0.1 to 0.9 and deviations 0.01 to 0.2, 1,493 of
10,000 missed 1 by more than 1e-12 on 0.25.96. For example, mean 0.8
and deviation 0.03 gave 0.9999999819348062. With both limits at least
nine deviations away the normal CDF rounds to 1 at the upper end and
the omitted lower tail is too small to affect that sum. Both corrected
runs had zero failures in 10,000 with no allowance.

```sh
cd .replay/envs/distributions-after
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261226 written
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261226 corrected
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261227 corrected
```
