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
    integer<unsigned> counts(1, 4);
    integer<int> readings(1, 4);
    // Zero lies one bin below the first bin, at index 0 - 1 = -1.
    auto underflow = counts.index(0);
    std::cout << "Index of zero: " << underflow << '\n';
    if (underflow != -1) return 1;

    // Even one index of error changes the bin.
    for (int x : {0, 1, 3, 4, 5})
        if (counts.index(x) != readings.index(x)) return 1;
}
