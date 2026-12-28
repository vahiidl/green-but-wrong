// Fix: https://github.com/boostorg/math/pull/1607
// Boost.Math affected: e52e4c485f32e0845e48c078f0efbfb49d5cee29 | repaired: b8c1f01dde84bc85c2051dc52614a0e1cc035c08
// Wrong value: 0
// git clone -q --depth 1 --revision=e52e4c485f32e0845e48c078f0efbfb49d5cee29 https://github.com/boostorg/math src-e52e4c485 && g++ -std=c++17 -Isrc-e52e4c485/include boost-math-gamma.cpp && ./a.out
// git clone -q --depth 1 --revision=b8c1f01dde84bc85c2051dc52614a0e1cc035c08 https://github.com/boostorg/math src-b8c1f01dd && g++ -std=c++17 -Isrc-b8c1f01dd/include boost-math-gamma.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/exponential.hpp>
#include <boost/math/distributions/gamma.hpp>
#include <cmath>
#include <iomanip>
#include <iostream>

int main() {
    using namespace boost::math;
    // At x >= 0 a shape-one gamma has the density of an exponential with the same mean.
    for (double scale : {0.5, 1.0, 4.0, 1e13}) {
        gamma_distribution<double> law(1, scale);
        exponential_distribution<double> reference(1 / scale);
        for (double x : {0.0, 0.5, 2.0}) {
            // At scale 1/2 the right limit at zero is 2 exp(-2 * 0) = 2.
            double expected = scale == 0.5 && x == 0 ? 2 : pdf(reference, x);
            double actual = pdf(law, x);
            std::cout << std::setprecision(17) << "Scale " << scale << ", x " << x
                      << " gives density " << actual << ", expected " << expected << '\n';
            // Allow relative rounding of the exponent. At scale 1e13 the
            // density at zero is just 1e-13, below an absolute 1e-12.
            if (!(std::abs(actual - expected) <= 1e-12 * expected)) return 1;
        }
    }
}
