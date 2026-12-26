// Fix: https://github.com/boostorg/math/pull/1607
// Boost.Math affected: e52e4c485f32e0845e48c078f0efbfb49d5cee29 | repaired: b8c1f01dde84bc85c2051dc52614a0e1cc035c08
// Wrong value: 0
// git clone -q --depth 1 --revision=e52e4c485f32e0845e48c078f0efbfb49d5cee29 https://github.com/boostorg/math src-e52e4c485 && g++ -std=c++17 -Isrc-e52e4c485/include boost-math-gamma.cpp && ./a.out
// git clone -q --depth 1 --revision=b8c1f01dde84bc85c2051dc52614a0e1cc035c08 https://github.com/boostorg/math src-b8c1f01dd && g++ -std=c++17 -Isrc-b8c1f01dd/include boost-math-gamma.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/exponential.hpp>
#include <boost/math/distributions/gamma.hpp>
#include <cmath>
#include <iostream>

int main() {
    using namespace boost::math;
    // A shape-one gamma has the density of an exponential with the same mean.
    // At scale 1/2 the right limit at zero is 2 exp(-2 * 0) = 2.
    double at_zero = pdf(gamma_distribution<double>(1, 0.5), 0.0);
    std::cout << "Density at zero: " << at_zero << '\n';
    if (at_zero != 2) return 1;

    for (double scale : {0.5, 1.0, 4.0}) {
        gamma_distribution<double> law(1, scale);
        exponential_distribution<double> reference(1 / scale);
        for (double x : {0.0, 0.5, 2.0}) {
            double expected = pdf(reference, x);
            // The two exponential evaluations can round differently.
            if (!(std::abs(pdf(law, x) - expected) <= 1e-12 + 1e-12 * expected)) return 1;
        }
    }
}
