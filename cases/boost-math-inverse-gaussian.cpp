// Fix: https://github.com/boostorg/math/commit/faab8e6ce7d7fd47e9321fb773cd554db3c4f09f
// Boost.Math affected: cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5 | repaired: faab8e6ce7d7fd47e9321fb773cd554db3c4f09f
// Wrong value: 12
// git clone -q --depth 1 --revision=cd27c0bbb55d6d9be6b7746dac2a1ab28cb2e9f5 https://github.com/boostorg/math src-cd27c0bbb && g++ -std=c++17 -Isrc-cd27c0bbb/include boost-math-inverse-gaussian.cpp && ./a.out
// git clone -q --depth 1 --revision=faab8e6ce7d7fd47e9321fb773cd554db3c4f09f https://github.com/boostorg/math src-faab8e6ce && g++ -std=c++17 -Isrc-faab8e6ce/include boost-math-inverse-gaussian.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/inverse_gaussian.hpp>
#include <iostream>

using Law = boost::math::inverse_gaussian_distribution<double>;

int main() {
    // Population kurtosis must exceed excess kurtosis by three.
    for (auto law : {Law(1, 1), Law(1, 8), Law(2, 1), Law(4, 1)}) {
        // At unit mean and scale, K(t) = 1 - sqrt(1 - 2t) gives cumulants
        // k2 = 1 and k4 = 15, hence (k4 + 3*k2^2)/k2^2 = 18.
        double expected = law.mean() == 1 && law.scale() == 1 ? 18 : kurtosis_excess(law) + 3;
        double actual = kurtosis(law);
        std::cout << "Mean " << law.mean() << ", scale " << law.scale()
                  << " gives kurtosis " << actual << ", expected " << expected << '\n';
        // Multiplying these powers of two by 15 and adding 3 stays exact.
        if (actual != expected) return 1;
    }
}
