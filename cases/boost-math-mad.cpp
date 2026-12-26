// Fix: https://github.com/boostorg/math/commit/0852c16a2a23f25e284b796a9f69cf98ff86bea9
// Boost.Math affected: 7ce0570e4475669dffa33b8e147265af72c65fe4 | repaired: 0852c16a2a23f25e284b796a9f69cf98ff86bea9
// Wrong value: 2
// git clone -q --depth 1 --revision=7ce0570e4475669dffa33b8e147265af72c65fe4 https://github.com/boostorg/math src-7ce0570e4 && g++ -std=c++17 -Isrc-7ce0570e4/include boost-math-mad.cpp && ./a.out
// git clone -q --depth 1 --revision=0852c16a2a23f25e284b796a9f69cf98ff86bea9 https://github.com/boostorg/math src-0852c16a2 && g++ -std=c++17 -Isrc-0852c16a2/include boost-math-mad.cpp && ./a.out

#define BOOST_MATH_STANDALONE
#include <boost/math/statistics/univariate_statistics.hpp>
#include <iostream>
#include <vector>

double mad(std::vector<double> sample) {
    return boost::math::statistics::median_absolute_deviation(sample);
}

int main() {
    // Adding a small whole number to small whole numbers leaves their median absolute
    // deviation unchanged.
    // The median of 1 and 3 is 2. Both distances from 2 are 1.
    double spread = mad({1, 3});
    std::cout << "MAD of [1,3] is " << spread << ", expected 1\n";
    if (spread != 1) return 1;

    // Shifts and deviations here are exact small integers or halves.
    for (std::vector<double> sample : {std::vector<double>{0, 1}, {0, 2, 2}, {1, 1}}) {
        double original = mad(sample);
        for (auto& x : sample) x += 4;
        double shifted = mad(sample);
        if (shifted != original) {
            std::cerr << "MAD after adding 4 to";
            for (double x : sample) std::cerr << ' ' << x - 4;
            std::cerr << " is " << shifted << ", expected " << original << '\n';
            return 1;
        }
    }
}
