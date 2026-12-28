# Random inputs for cases/julia-quantile-width.case. See METHOD.md. Arguments: seed, then written or corrected.
# One to 200 values from -128 to 127, stored as Int8, Int16 or Int32 against Int64. Corrected: any value of the type.
using Random, Statistics
const COUNT, RTOL = 100000, 0
const corrected = ARGS[2] == "corrected"
const rng = MersenneTwister(parse(Int, ARGS[1]))

function draw()
    kind = rand(rng, [Int8, Int16, Int32])
    choices = rand(rng, [-128:127, [-128, -127, 0, 126, 127], -3:3])
    corrected && (choices = rand(rng, [typemin(kind):typemax(kind), [typemin(kind), typemin(kind) + kind(1), kind(0), typemax(kind) - kind(1), typemax(kind)], -128:127]))
    return "$kind", (kind.(rand(rng, choices, rand(rng, 1:rand(rng, [4, 200])))), rand(rng, [0.25, 0.5, 0.75]))
end
pair(sample, p) = (quantile(sample, p), quantile(Int64.(sample), p))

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
    println("julia-quantile-width: seed $(ARGS[1]), $pairs pairs, $(isempty(failed) ? 0 : sum(values(failed))) failures, largest relative error $worst, $undefined undefined pairs")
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
