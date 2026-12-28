# Random inputs for cases/julia-range-mean.case. See METHOD.md. Arguments: seed, then written or corrected.
# One to four consecutive Int64 values anywhere in the type.
using Random, Statistics
const COUNT, RTOL = 100000, 1e-15
const rng = MersenneTwister(parse(Int, ARGS[1]))

function draw()
    n = rand(rng, 1:4)
    family = rand(rng, ["near zero", "any power of two", "whole range", "near the limits"])
    low, high = typemin(Int), typemax(Int) - (n - 1)
    start = family == "near zero" ? rand(rng, -5:5) :
        family == "any power of two" ? rand(rng, [-1, 1]) * 2^rand(rng, 0:62) + rand(rng, -3:3) :
        family == "whole range" ? rand(rng, low:high) : rand(rng, [low + rand(rng, 0:5), high - rand(rng, 0:5)])
    return family, (start, n)
end
pair(start, n) = (mean(start:(start + (n - 1))), mean(collect(start:(start + (n - 1)))))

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
    println("julia-range-mean: seed $(ARGS[1]), $pairs pairs, $(isempty(failed) ? 0 : sum(values(failed))) failures, largest relative error $worst, $undefined undefined pairs")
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
