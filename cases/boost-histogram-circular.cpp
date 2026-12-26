// Fix: https://github.com/boostorg/histogram/commit/980e774cee404c9394146107db08200d83d30711
// Boost.Histogram affected: 5f7828d24c5e0e4b8dd7333c7f343122939d5793 | repaired: 980e774cee404c9394146107db08200d83d30711
// Wrong value: 2
// git clone -q --depth 1 --revision=5f7828d24c5e0e4b8dd7333c7f343122939d5793 https://github.com/boostorg/histogram src-5f7828d24/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-5f7828d24/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-5f7828d24/*/include) boost-histogram-circular.cpp && ./a.out
// git clone -q --depth 1 --revision=980e774cee404c9394146107db08200d83d30711 https://github.com/boostorg/histogram src-980e774ce/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-980e774ce/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-980e774ce/*/include) boost-histogram-circular.cpp && ./a.out

#include <boost/histogram/axis/variable.hpp>
#include <iostream>

namespace axis = boost::histogram::axis;
using Circular = axis::variable<double, axis::null_type, axis::option::circular_t>;

int main() {
    // Within one period, circular and ordinary axes must interpolate identically.
    Circular circle{0, 2, 4, 8};
    axis::variable<double> line{0, 2, 4, 8};
    for (double i : {1.5, 0.25, 1.75, 2.25}) {
        // The second midpoint is (2 + 4) / 2 = 3. Quarter steps are also exact.
        double expected = i == 1.5 ? 3 : line.value(i);
        double actual = circle.value(i);
        std::cout << "Edges [0,2,4,8] at " << i << " give " << actual
                  << ", expected " << expected << '\n';
        if (actual != expected) return 1;
    }
}
