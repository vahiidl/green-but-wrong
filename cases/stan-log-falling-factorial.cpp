// Fix: https://github.com/stan-dev/math/pull/189
// Stan Math affected: 2.9.0 | repaired: 2.10.0
// Wrong value: ln(4) = 1.38629436 instead of ln(24) = 3.17805383
// git clone -q --depth 1 -b v2.9.0 https://github.com/stan-dev/math before && g++ -std=c++17 -Ibefore -isystem before/lib/boost_1.58.0 stan-log-falling-factorial.cpp && ./a.out
// git clone -q --depth 1 -b v2.10.0 https://github.com/stan-dev/math after && g++ -std=c++17 -Iafter -isystem after/lib/boost_1.60.0 stan-log-falling-factorial.cpp && ./a.out

#include <cmath>
#include <iostream>
#include <utility>
#include <stan/math/prim/scal/fun/log_falling_factorial.hpp>

int main() {
    // Three ordered picks from four give 4 * 3 * 2 = 24, hence ln(24).
    for (auto [x, k] : {std::pair{4, 3}, {5, 4}, {20, 1}, {4, 2}, {2, 0}}) {
        unsigned long long product = 1;
        for (int i = 0; i < k; ++i) product *= x - i;
        double expected = std::log(product);
        double got = stan::math::log_falling_factorial(double(x), k);
        // Allow for rounding when two larger log gamma values are subtracted.
        if (!(std::abs(got - expected) <= 1e-13 * std::abs(expected))) {
            std::cerr << x << ", " << k << " gave " << got << ", expected " << expected << '\n';
            return 1;
        }
    }
}
