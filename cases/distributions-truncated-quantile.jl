# Fix: https://github.com/JuliaStats/Distributions.jl/pull/1727
# Distributions.jl affected: 0.25.95 | repaired: 0.25.96
# Wrong value: Inf instead of 1 for all three means
# docker run --rm -v "$PWD:/work:ro" -w /work julia:1.9.4-bookworm julia --startup-file=no distributions-truncated-quantile.jl 0.25.95
# docker run --rm -v "$PWD:/work:ro" -w /work julia:1.9.4-bookworm julia --startup-file=no distributions-truncated-quantile.jl 0.25.96

using Pkg
Pkg.activate(; temp=true)
Pkg.add(name="Distributions", version=only(ARGS))
using Distributions, Test

@testset "upper endpoint" begin
    # Positive density up to 1 means F(x) < 1 for every x < 1 and F(1) = 1.
    for (m, s) in [(0.1, 0.01), (0.5, 0.01), (0.9, 0.01)]
        d = truncated(Normal(m, s), 0, 1)
        @test quantile(d, 1) == 1
    end
end
