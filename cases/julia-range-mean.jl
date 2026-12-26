# Fix: https://github.com/JuliaStats/Statistics.jl/pull/150
# Statistics.jl affected: a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9 | repaired: b8ea3d20eae974a28c09b90d775d45bd49632dd0
# Wrong value: 2.305843009213694e18
# git clone -q --depth 1 --revision=a88ae4f3bb1a2c9ae71d2dc79e8ff7548eb45cc9 https://github.com/JuliaStats/Statistics.jl src-a88ae4f3b && docker run --rm -v "$PWD:/work:ro" -w /work/src-a88ae4f3b julia:1.9.4-bookworm julia --startup-file=no --project=. ../julia-range-mean.jl
# git clone -q --depth 1 --revision=b8ea3d20eae974a28c09b90d775d45bd49632dd0 https://github.com/JuliaStats/Statistics.jl src-b8ea3d20e && docker run --rm -v "$PWD:/work:ro" -w /work/src-b8ea3d20e julia:1.9.4-bookworm julia --startup-file=no --project=. ../julia-range-mean.jl

using Statistics, Test

@testset "Mean of an integer range" begin
    # Listing a short, nonempty unit-step Int64 range must preserve its mean.
    center = -3 * 2^61
    # The offsets cancel, so ((c - 1) + c + (c + 1)) / 3 = c.
    @test mean((center - 1):(center + 1)) == center

    # Near 2^62 the Float64 spacing exceeds one. Allow a few rounding steps.
    for start in (0, 2^62, typemin(Int64))
        sample = start:(start + 3)
        @test mean(sample) ≈ mean(collect(sample)) rtol=1e-15 atol=1e-12
    end
end
