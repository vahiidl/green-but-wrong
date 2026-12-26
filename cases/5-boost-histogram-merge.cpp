// Fix: https://github.com/boostorg/histogram/pull/311
// Boost.Histogram affected: 18b544c6adc3f099c0e36afbf01a7add413da548 | repaired: f9920135c515b6ac2b51ca7ba6fafeebe24c9873
// Wrong value: 1.6666666666666667
// git clone -q --depth 1 --revision=18b544c6adc3f099c0e36afbf01a7add413da548 https://github.com/boostorg/histogram src-18b544c6a/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.76.0 https://github.com/boostorg/$lib src-18b544c6a/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-18b544c6a/*/include) 5-boost-histogram-merge.cpp && ./a.out
// git clone -q --depth 1 --revision=f9920135c515b6ac2b51ca7ba6fafeebe24c9873 https://github.com/boostorg/histogram src-f9920135c/histogram && (for lib in config core assert static_assert throw_exception mp11 variant2; do git clone -q --depth 1 -b boost-1.76.0 https://github.com/boostorg/$lib src-f9920135c/$lib || exit 1; done) && g++ -std=c++17 $(printf ' -I%s' src-f9920135c/*/include) 5-boost-histogram-merge.cpp && ./a.out

#include <boost/histogram/accumulators/weighted_mean.hpp>
#include <cmath>
#include <iomanip>
#include <iostream>

using Mean = boost::histogram::accumulators::weighted_mean<double>;

int main() {
    // Merging two batches of small, unit-weight readings preserves sample variance.
    const double data[] = {1, 2, 1, 4};
    Mean all;
    for (double x : data) all(x);
    for (int split : {2, 1, 3}) {
        Mean left, right;
        for (int i = 0; i < 4; ++i) (i < split ? left : right)(data[i]);
        left += right;
        // Mean 2 gives (1 + 0 + 1 + 4) / (4 - 1) = 2.
        double expected = split == 2 ? 2 : all.variance();
        double actual = left.variance();
        std::cout << std::setprecision(17) << "[1,2,1,4] split at " << split
                  << " has variance " << actual << ", expected " << expected << '\n';
        // Merging changes the order of operations. Allow one part per billion.
        if (!(std::abs(actual - expected) <= 1e-12 + 1e-9 * expected)) return 1;
    }
}
