# Random inputs for cases/julia-integer-mean.case. See METHOD.md. Arguments: seed, then written or corrected.
# Two to four multiples of 2^61 from -2^62 to 2^62. There are only 775 such samples, so each is drawn many times.
using Random, Statistics
const COUNT, RTOL = 100000, 1e-15
const rng = MersenneTwister(parse(Int, ARGS[1]))

draw() = (n = rand(rng, 2:4); ("$n values", (rand(rng, -2:2, n) .* 2^61,)))
pair(sample) = (mean(sample), mean(Float64.(sample)))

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
    println("julia-integer-mean: seed $(ARGS[1]), $pairs pairs, $(isempty(failed) ? 0 : sum(values(failed))) failures, largest relative error $worst, $undefined undefined pairs")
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
