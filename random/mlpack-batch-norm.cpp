// Compile with the repaired replay headers. Pass the seed and written.
#include <limits>
#include <random>
#define MLPACK_EXPORT
#define ARMA_DONT_USE_SUPERLU
#define ARMA_DONT_USE_WRAPPER
#include <mlpack/methods/ann/layer/batch_norm.hpp>
#include <mlpack/core/util/log.cpp>
#include <mlpack/core/util/prefixedoutstream.cpp>
#include <mlpack/core/util/singletons.cpp>
double predict(double mean, double shift) {
    mlpack::ann::BatchNorm<> layer(1), restored;
    layer.Reset();
    layer.Parameters()(1) = shift;
    layer.TrainingMean()(0) = mean;
    std::stringstream buffer;
    arma::mat weights, x(1, 1), y;
    { cereal::BinaryOutputArchive save(buffer); save(layer.Parameters(), layer); }
    { cereal::BinaryInputArchive load(buffer); load(weights, restored); }
    restored.Parameters() = weights;
    restored.Reset();
    restored.Deterministic() = true;
    x(0) = mean;
    restored.Forward(x, y);
    return y(0);
}

int main(int argc, char **argv) {
    if (argc != 3 || std::string(argv[2]) != "written") return 2;
    std::mt19937_64 rng(std::stoull(argv[1]));
    using limits = std::numeric_limits<double>;
    double edges[] = {0, -0.0, 1, -1, limits::denorm_min(), -limits::denorm_min(),
                      limits::min(), -limits::min(), limits::max(), limits::lowest()};
    int total = 0;
    for (std::string family : {"integers", "tenths", "reals", "exponents", "edges"}) {
        auto draw = [&]() -> double {
            if (family == "integers") return std::uniform_int_distribution<int>(-20, 20)(rng);
            if (family == "tenths") return std::uniform_int_distribution<int>(-999, 999)(rng) / 10.0;
            if (family == "reals") return std::uniform_real_distribution<double>(-100, 100)(rng);
            if (family == "edges") return edges[std::uniform_int_distribution<int>(0, 9)(rng)];
            int exponent = std::uniform_int_distribution<int>(-1074, 1023)(rng);
            double mantissa = std::uniform_real_distribution<double>(1, 2)(rng);
            return std::ldexp(rng() % 2 ? mantissa : -mantissa, exponent);
        };
        int failed = 0;
        for (int i = 0; i < 2000; ++i) {
            double mean = draw(), shift = draw();
            double got = predict(mean, shift);
            if (!std::isfinite(got) || got != shift) {
                if (!failed) std::cerr << mean << ", " << shift << " gave " << got << '\n';
                ++failed;
            }
        }
        total += failed;
        std::cout << family << ": " << failed << " failures in 2000\n";
    }
    return total != 0;
}
