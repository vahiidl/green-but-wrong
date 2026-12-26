// Fix: https://github.com/boostorg/math/pull/1607
// Boost.Math affected: e52e4c485f32e0845e48c078f0efbfb49d5cee29 | repaired: b8c1f01dde84bc85c2051dc52614a0e1cc035c08
// Wrong value: 1
// git clone -q --depth 1 --revision=e52e4c485f32e0845e48c078f0efbfb49d5cee29 https://github.com/boostorg/math src-e52e4c485 && g++ -std=c++17 -Isrc-e52e4c485/include boost-math-hypergeometric.cpp && ./a.out
// git clone -q --depth 1 --revision=b8c1f01dde84bc85c2051dc52614a0e1cc035c08 https://github.com/boostorg/math src-b8c1f01dd && g++ -std=c++17 -Isrc-b8c1f01dd/include boost-math-hypergeometric.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/bernoulli.hpp>
#include <boost/math/distributions/hypergeometric.hpp>
#include <cmath>
#include <iomanip>
#include <iostream>

int main() {
    using namespace boost::math;
    // In a population of at least four with successes and failures, one draw
    // has the excess kurtosis of a Bernoulli trial with the same success rate.
    for (unsigned population : {4, 5, 8, 10}) {
        hypergeometric_distribution<double> draw(2, 1, population);
        bernoulli_distribution<double> trial(2.0 / population);
        // With two successes in four, deviations are ±1/2. (1/16)/(1/4)^2 - 3 = -2.
        double expected = population == 4 ? -2 : kurtosis_excess(trial);
        double actual = kurtosis_excess(draw);
        std::cout << std::setprecision(17) << "One draw, 2 successes in " << population
                  << " gives excess kurtosis " << actual << ", expected " << expected << '\n';
        // Fractions such as 1/5 can round differently in the two formulas.
        if (!(std::abs(actual - expected) <= 1e-12 + 1e-12 * std::abs(expected))) return 1;
    }
}
