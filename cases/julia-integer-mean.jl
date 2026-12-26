# Fix: https://github.com/JuliaStats/Statistics.jl/pull/25
# Statistics.jl affected: 542f57eabb869099880fdb925c83617199d21bc7 | repaired: 97c743d14951d788c9f31abe3dc5074298292ad1
# Wrong value: -4.611686018427388e18
# git clone -q --depth 1 --revision=542f57eabb869099880fdb925c83617199d21bc7 https://github.com/JuliaStats/Statistics.jl src-542f57eab && sed -i 's/10745b16-79ce-11e8-11f9-7d13ad32a3b2/2448a416-1819-4025-9a07-2ca44e53d00c/' src-542f57eab/Project.toml && docker run --rm -v "$PWD:/work:ro" -w /work/src-542f57eab julia:1.4.2-buster julia --startup-file=no --project=. ../julia-integer-mean.jl
# git clone -q --depth 1 --revision=97c743d14951d788c9f31abe3dc5074298292ad1 https://github.com/JuliaStats/Statistics.jl src-97c743d14 && sed -i 's/10745b16-79ce-11e8-11f9-7d13ad32a3b2/2448a416-1819-4025-9a07-2ca44e53d00c/' src-97c743d14/Project.toml && docker run --rm -v "$PWD:/work:ro" -w /work/src-97c743d14 julia:1.4.2-buster julia --startup-file=no --project=. ../julia-integer-mean.jl

using Statistics, Test

@testset "Mean of large integer observations" begin
    # Conversion preserves the mean when all terms and partial sums are exact in Float64.
    # Julia 1.4 preloads Statistics, so verify that we loaded the requested checkout.
    @test pathof(Statistics) == joinpath(pwd(), "src", "Statistics.jl")
    # Two copies sum to 2^63, giving 2^63 / 2 = 2^62.
    @test mean([2^62, 2^62]) == 2^62

    # These sums are exact in Float64. Only division by three can round.
    for sample in ([2^62, 2^61], [2^62, 2^62, 2^61], [-2^62, -2^62, -2^61, 0])
        @test mean(sample) ≈ mean(Float64.(sample)) rtol=1e-15 atol=1e-12
    end
end
