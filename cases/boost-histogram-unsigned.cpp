// Fix: https://github.com/boostorg/histogram/pull/447
// Boost.Histogram affected: f9017f94684583eeef80eb230768c932a8a6e76c | repaired: 865fe36e5f11b0d76103f0dd563114f32f295719
// Wrong value: 3
// git clone -q --depth 1 --revision=f9017f94684583eeef80eb230768c932a8a6e76c https://github.com/boostorg/histogram src-f9017f946/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-f9017f946/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-f9017f946/*/include) boost-histogram-unsigned.cpp && ./a.out
// git clone -q --depth 1 --revision=865fe36e5f11b0d76103f0dd563114f32f295719 https://github.com/boostorg/histogram src-865fe36e5/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.92.0 https://github.com/boostorg/$lib src-865fe36e5/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-865fe36e5/*/include) boost-histogram-unsigned.cpp && ./a.out

#include <boost/histogram/axis/integer.hpp>
#include <iostream>

using boost::histogram::axis::integer;

int main() {
    // Nonnegative readings must land in the same signed and unsigned bins.
    integer<unsigned> counts(2, 5);
    integer<int> readings(2, 5);
    for (int x : {1, 0, 2, 4, 5}) {
        // One lies just below the first edge, at underflow index 0 - 1 = -1.
        auto expected = x == 1 ? -1 : readings.index(x);
        auto actual = counts.index(x);
        std::cout << "Axis [2,5) maps " << x << " to " << actual
                  << ", expected " << expected << '\n';
        // Even one index of error changes the bin.
        if (actual != expected) return 1;
    }
}
