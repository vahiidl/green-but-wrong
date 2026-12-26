# Fix: https://github.com/JuliaStats/Statistics.jl/pull/205
# Statistics.jl affected: ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d | repaired: e14c8f8ec37f33fc4413a25915cb443899748ae3
# Wrong value: 3.0
# git clone -q --depth 1 --revision=ad4a0cd12d0abd0a8aed8469a2e71c63ace1773d https://github.com/JuliaStats/Statistics.jl src-ad4a0cd12 && docker run --rm -v "$PWD:/work:ro" -w /work/src-ad4a0cd12 julia:1.11.7-bookworm julia --startup-file=no --project=. ../julia-quantile-shape.jl
# git clone -q --depth 1 --revision=e14c8f8ec37f33fc4413a25915cb443899748ae3 https://github.com/JuliaStats/Statistics.jl src-e14c8f8ec && docker run --rm -v "$PWD:/work:ro" -w /work/src-e14c8f8ec julia:1.11.7-bookworm julia --startup-file=no --project=. ../julia-quantile-shape.jl

using Statistics, Test

@testset "Quantiles of a single column" begin
    # Reshaping a vector into a column must preserve its interpolation settings.
    quant(x, p) = only(quantile!(x, [p]; alpha=0, beta=1))

    # Rank (5 + 1 - 0 - 1) / 2 = 2.5 lies halfway between 2 and 3.
    @test quant(reshape(collect(1:5), :, 1), 0.5) == 2.5

    # Quarter steps between these integer values are exact in binary.
    for (sample, p) in [([1, 4], 0.75), ([2, 1, 4], 0.5), ([4, 1, 2, 1], 0.25)]
        column = reshape(copy(sample), :, 1)
        @test quant(column, p) == quant(sample, p)
    end
end
