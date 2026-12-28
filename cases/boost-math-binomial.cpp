// Fix: https://github.com/boostorg/math/pull/1607
// Boost.Math affected: e52e4c485f32e0845e48c078f0efbfb49d5cee29 | repaired: b8c1f01dde84bc85c2051dc52614a0e1cc035c08
// Wrong value: 0
// git clone -q --depth 1 --revision=e52e4c485f32e0845e48c078f0efbfb49d5cee29 https://github.com/boostorg/math src-e52e4c485 && g++ -std=c++17 -Isrc-e52e4c485/include boost-math-binomial.cpp && ./a.out
// git clone -q --depth 1 --revision=b8c1f01dde84bc85c2051dc52614a0e1cc035c08 https://github.com/boostorg/math src-b8c1f01dd && g++ -std=c++17 -Isrc-b8c1f01dd/include boost-math-binomial.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/binomial.hpp>
#include <iostream>

using boost::math::binomial;

int main() {
    // At least half the probability must lie on each side of the median, including it.
    // For three trials at p=1/4, P(0) = 27/64 and P(0 or 1) = 54/64.
    double middle = median(binomial(3, 0.25));
    std::cout << "n=3, p=0.25 gives median " << middle << ", expected 1\n";
    if (middle != 1) return 1;

    for (auto law : {binomial(10, 0.75), binomial(4, 0.75), binomial(1, 0.5), binomial(1, 0.5000000000005)}) {
        double m = median(law);
        double lower = cdf(law, m);
        double upper = m == 0 ? 1 : cdf(complement(law, m - 1));
        // For one trial just above p = 0.5, zero misses by only 5e-13.
        // These tails resolve the difference without a rounding allowance.
        if (!(lower >= 0.5 && upper >= 0.5)) {
            std::cerr << "n=" << law.trials() << ", p=" << law.success_fraction()
                      << ", median " << m << " gives tails " << lower << " and " << upper
                      << ", expected both >= 0.5\n";
            return 1;
        }
    }
}
