# Run from the replay environment with the seed and written or corrected.
push!(DEPOT_PATH, joinpath(pwd(), "depot"))
using Distributions, Random
rng = MersenneTwister(parse(Int, ARGS[1]))
corrected = ARGS[2] == "corrected"
total = 0
for family in ("edges", "decimals", "uniform", "log scale")
    failures = 0
    count = 0
    while count < 2500
        m, s = if family == "edges"
            rand(rng, (0.1, 0.9)), rand(rng, (0.01, 0.2))
        elseif family == "decimals"
            rand(rng, 1:9)/10, rand(rng, 1:20)/100
        else
            0.1 + 0.8rand(rng), family == "uniform" ? 0.01 + 0.19rand(rng) : 0.01 * 20^rand(rng)
        end
        corrected && min(m, 1 - m) < 9s && continue
        count += 1
        q = quantile(truncated(Normal(m, s), 0, 1), 1)
        if !(abs(q - 1) <= (corrected ? 0 : 1e-12))
            failures == 0 && println((m, s, q))
            failures += 1
        end
    end
    println("$family: $failures failures in 2500")
    global total += failures
end
total == 0 || exit(1)
