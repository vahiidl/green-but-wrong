# Random inputs for cases/julia-quantile-shape.case. See METHOD.md. Arguments: seed, then written or corrected.
# One to 200 finite values as Float64, Float32, Int64 or Int8, any probability from 0 to 1.
using Random, Statistics
const COUNT, RTOL = 100000, 0
const rng = MersenneTwister(parse(Int, ARGS[1]))

# The family name and n finite Float64 values.
function reals(n)
    family = rand(rng, ["small integers", "decimals", "ordinary", "offset", "whole range", "boundary"])
    scale, offset, power = 10.0^(6rand(rng) - 3), rand(rng, [-1, 1]) * 10.0^(15rand(rng)), rand(rng, -1022:1023)
    shared = rand(rng, Bool)
    x = map(1:n) do _
        family == "small integers" ? Float64(rand(rng, -10:10)) :
        family == "decimals" ? rand(rng, -10000:10000) / 100 :
        family == "ordinary" ? randn(rng) * scale :
        family == "offset" ? offset + randn(rng) :
        family == "whole range" ? rand(rng, [-1, 1]) * ldexp(1 + rand(rng), shared ? power : rand(rng, -1022:1023)) :
        rand(rng, [0.0, 1.0, -1.0, 5e-324, 2.0^-1022, floatmax(Float64), -floatmax(Float64)])
    end
    return family, x
end

function draw()
    n = rand(rng, 1:rand(rng, [4, 200]))
    family, x = reals(n)
    kind = rand(rng, [Float64, Float32, Int64, Int8])
    sample = kind == Float64 ? x : kind == Float32 ? Float32.(clamp.(x, -3e38, 3e38)) : rand(rng, kind, n)
    kind <: Integer && (family = "whole type")
    return "$kind $family", (sample, rand(rng, [0.0, 1.0, 0.5, 0.25, rand(rng), rand(rng, 0:100) / 100]))
end
q(x, p) = only(quantile!(x, [p]; alpha=0, beta=1))
pair(sample, p) = (q(reshape(copy(sample), :, 1), p), q(copy(sample), p))

function main()
    drawn, failed, failures = Dict{String,Int}(), Dict{String,Int}(), String[]
    pairs, undefined, worst = 0, 0, 0.0
    for _ in 1:20COUNT
        pairs == COUNT && break
        family, inputs = draw()
        a, b, good, gap = 0.0, 0.0, false, Inf
        try
            a, b = pair(inputs...)
            if isequal(a, b) && !isfinite(a)
                undefined += 1
                continue
            end
            good = isfinite(a) && isfinite(b) && abs(a - b) <= RTOL * abs(b)
            gap = a == b ? 0.0 : isfinite(a) && isfinite(b) ? Float64(abs(a - b) / abs(b)) : Inf
        catch error
            a, b = first_line(error), "no error"
        end
        pairs += 1
        drawn[family] = get(drawn, family, 0) + 1
        worst = max(worst, gap)
        good && continue
        failed[family] = get(failed, family, 0) + 1
        push!(failures, string(a, " against ", b, " for ", inputs))
    end
    println("julia-quantile-shape: seed $(ARGS[1]), $pairs pairs, $(isempty(failed) ? 0 : sum(values(failed))) failures, largest relative error $worst, $undefined undefined pairs")
    for family in sort(collect(keys(drawn)))
        println("  $family: $(get(failed, family, 0)) of $(drawn[family]) failed")
    end
    foreach(line -> println("  failure: ", line[1:min(end, 300)]), failures[1:min(end, 3)])
    isempty(failures) || println("  shortest failure: ", failures[argmin(length.(failures))])
    pairs == COUNT || exit(2)
    isempty(failures) || exit(1)
end
first_line(error) = String(split(sprint(showerror, error), "\n")[1])
main()
