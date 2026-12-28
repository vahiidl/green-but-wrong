using Statistics, Random
@assert pathof(Statistics) == joinpath(pwd(), "src", "Statistics.jl")
Random.seed!(8149)
function draw(rule)
    n = rand(1:100)
    if rule == "julia-integer-mean"
        x = rand(-2:2, rand(2:4)) .* (1<<61)
        return mean(x), mean(Float64.(x))
    elseif rule == "julia-range-mean"
        k = rand(0:3)
        a = rand([typemin(Int64)+rand(0:2048), typemax(Int64)-k-rand(0:2048), rand(Int64)])
        x = a:(a+k)
        return mean(x), mean(collect(x))
    elseif rule == "julia-quantile-shape"
        x = randn(n) .* 10.0^rand(-300:300)
        p = rand([0.,rand(),1.,1/n])
        q(a) = only(quantile!(a, [p]; alpha=0, beta=1))
        return q(reshape(copy(x), :, 1)), q(x)
    else
        x = rand(rand([Int8,Int16,Int32]),n)
        p = rand([.25,.5,.75])
        return quantile(x,p), quantile(Int64.(x),p)
    end
end
function run_trials(rule,seconds)
    deadline = time()+seconds
    worst = 0.
    count = bad = 0
    tol = occursin("mean",rule) ? 1e-15 : 0.
    while count < 2000 || time()<deadline
        a,b = draw(rule)
        @assert isfinite(a) && isfinite(b)
        count += 1
        bad += abs(a-b)>tol*abs(b)
        worst = max(worst, tol==0 || b==0 ? abs(a-b) : abs((a-b)/b))
    end
    println((rule,count,bad,worst))
    bad == 0 || exit(1)
end
run_trials(ARGS[1],parse(Int,ARGS[2]))
