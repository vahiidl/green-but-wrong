// Fix: https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711
// Boost.Histogram affected: 5f7828d24c5e0e4b8dd7333c7f343122939d5793 | repaired: 980e774cee404c9394146107db08200d83d30711
// Wrong value: 1
// git clone -q --depth 1 --revision=5f7828d24c5e0e4b8dd7333c7f343122939d5793 https://github.com/boostorg/histogram src-5f7828d24/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-5f7828d24/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-5f7828d24/*/include) boost-histogram-circular.cpp && ./a.out
// git clone -q --depth 1 --revision=980e774cee404c9394146107db08200d83d30711 https://github.com/boostorg/histogram src-980e774ce/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-980e774ce/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-980e774ce/*/include) boost-histogram-circular.cpp && ./a.out

#include <boost/histogram/axis/variable.hpp>
#include <iostream>

namespace axis = boost::histogram::axis;
using Circular = axis::variable<double, axis::null_type, axis::option::circular_t>;

int main() {
    // Within one period, circular and ordinary axes must interpolate identically.
    Circular circle{0, 1, 3, 4};
    axis::variable<double> line{0, 1, 3, 4};
    // Halfway through bin 1 gives (1 + 3) / 2 = 2.
    double midpoint = circle.value(1.5);
    std::cout << "Second midpoint: " << midpoint << '\n';
    if (midpoint != 2) return 1;

    // Integer edges and their half steps are exact in binary.
    for (double i : {0.0, 0.5, 1.0, 1.5, 2.5})
        if (circle.value(i) != line.value(i)) return 1;
}
