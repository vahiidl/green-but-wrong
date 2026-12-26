# Fix: https://github.com/JuliaStats/Statistics.jl/pull/145
# Statistics.jl affected: bb7063d77a47e3fdc782d33b586d02c12908791e | repaired: 35ca0a0fc9debefc5245ffb86721ebd25feda701
# Wrong value: -32768.0
# git clone -q --depth 1 --revision=bb7063d77a47e3fdc782d33b586d02c12908791e https://github.com/JuliaStats/Statistics.jl src-bb7063d77 && docker run --rm -v "$PWD:/work:ro" -w /work/src-bb7063d77 julia:1.9.4-bookworm julia --startup-file=no --project=. ../julia-quantile-width.jl
# git clone -q --depth 1 --revision=35ca0a0fc9debefc5245ffb86721ebd25feda701 https://github.com/JuliaStats/Statistics.jl src-35ca0a0fc && docker run --rm -v "$PWD:/work:ro" -w /work/src-35ca0a0fc julia:1.9.4-bookworm julia --startup-file=no --project=. ../julia-quantile-width.jl

using Statistics, Test

@testset "Quantiles of narrow signed integers" begin
    # Widening signed observations without changing their values preserves quantiles.
    # The midpoint is (-20000 + 20000) / 2 = 0.
    @test quantile(Int16[-20000, 20000], 0.5) == 0

    # Quarter steps between small integers are exact.
    for bytes in (Int8[-68, 100], Int8[60, -68, 0], Int8[-68, 60, 100])
        for p in (0.25, 0.5, 0.75)
            @test quantile(bytes, p) == quantile(Int64.(bytes), p)
        end
    end
end
