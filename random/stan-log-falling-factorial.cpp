// Compile with the repaired replay headers. Pass the seed and written.
#include <cmath>
#include <iostream>
#include <random>
#include <string>
#include <stan/math/prim/scal/fun/log_falling_factorial.hpp>

int main(int argc, char **argv) {
    if (argc != 3 || std::string(argv[2]) != "written") return 2;
    std::mt19937 rng(std::stoul(argv[1]));
    int total = 0;
    for (std::string family : {"uniform", "empty", "all", "single"}) {
        int failed = 0;
        for (int trial = 0; trial < 2500; ++trial) {
            int x = std::uniform_int_distribution<int>(1, 20)(rng);
            int k = std::uniform_int_distribution<int>(0, x)(rng);
            if (family == "empty") k = 0;
            if (family == "all") k = x;
            if (family == "single") k = 1;
            unsigned long long product = 1;
            for (int i = 0; i < k; ++i) product *= x - i;
            double expected = std::log(product);
            double got = stan::math::log_falling_factorial(double(x), k);
            if (!(std::abs(got - expected) <= 1e-13 * std::abs(expected))) {
                if (!failed) std::cerr << x << ", " << k << ": " << got << " vs " << expected << '\n';
                ++failed;
            }
        }
        total += failed;
        std::cout << family << ": " << failed << " failures in 2500\n";
    }
    return total != 0;
}
