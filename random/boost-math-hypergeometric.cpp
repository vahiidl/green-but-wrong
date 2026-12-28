// Random inputs for cases/boost-math-hypergeometric.case. See METHOD.md. Arguments: seed, then written or corrected.
// Populations from four to 2^64 - 1 with at least one success and one failure. A share of 0.2113 has almost no excess.
#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/hypergeometric.hpp>
#include <boost/math/distributions/bernoulli.hpp>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <vector>

const long COUNT = 100000;
double RTOL = 1e-12;
const double TOP = std::numeric_limits<double>::max(), TINY = std::numeric_limits<double>::denorm_min();
bool corrected;
std::mt19937_64 rng;
double uniform(double a, double b) { return a + (b - a) * ((rng() >> 11) * 0x1p-53); }
long whole(long a, long b) { return a + long(rng() % (std::uint64_t(b - a) + 1)); }
// Short in half of the draws, up to the high limit in the others.
long length(long low, long high) { return whole(low, rng() % 2 ? low + 4 : high); }

// One draw and its two numbers, or false to draw again.
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long kind = whole(0, 3);
  std::uint64_t population = kind == 0 ? whole(4, 20) : kind == 1 ? whole(4, 1000) : kind == 2 ? std::uint64_t(std::pow(2, uniform(2, 32))) : std::uint64_t(std::pow(2, uniform(32, 63.9)));
  if (kind == 3 && rng() % 10 == 0) population = UINT64_MAX;
  std::uint64_t successes = std::vector<std::uint64_t>{1, population - 1, 1 + rng() % (population - 1), population / 2, std::uint64_t(population * 0.21132486540518712)}[whole(0, 4)];
  if (successes == 0 || (corrected && population > 1000)) return false;
  family = std::vector<std::string>{"up to 20", "up to 1000", "up to 2^32", "up to 2^64"}[kind];
  inputs = std::to_string(successes) + " successes in " + std::to_string(population);
  a = kurtosis_excess(boost::math::hypergeometric_distribution<double>(successes, 1, population));
  b = kurtosis_excess(boost::math::bernoulli_distribution<double>(double(successes) / population));
  return true;
}

int main(int, char** arguments) {
  rng.seed(std::stoull(arguments[1]));
  corrected = arguments[2] == std::string("corrected");
  if (corrected) RTOL = 1e-9;
  std::map<std::string, std::pair<long, long>> families;
  std::vector<std::string> first;
  std::string shortest;
  long pairs = 0, failures = 0, undefined = 0;
  double worst = 0;
  for (long i = 0; i < 200 * COUNT && pairs < COUNT; i++) {
    std::string family, inputs, error;
    double a = 0, b = 0;
    try { if (!draw(family, inputs, a, b)) continue; } catch (const std::exception& e) { error = e.what(); }
    if (error.empty() && ((a != a && b != b) || (a == b && std::isinf(a)))) { undefined++; continue; }
    double gap = !error.empty() || !std::isfinite(a) || !std::isfinite(b) ? INFINITY : a == b ? 0 : std::abs(a - b) / std::abs(b);
    bool good = error.empty() && std::isfinite(a) && std::isfinite(b) && std::abs(a - b) <= RTOL * std::abs(b);
    pairs++;
    families[family].first++;
    if (gap > worst) worst = gap;
    if (good) continue;
    failures++;
    families[family].second++;
    std::ostringstream line;
    line.precision(17);
    if (error.empty()) line << a << " against " << b; else line << "error: " << error.substr(0, 160);
    line << " for " << inputs;
    if (first.size() < 3) first.push_back(line.str().substr(0, 300));
    if (shortest.empty() || line.str().size() < shortest.size()) shortest = line.str();
  }
  std::cout << "boost-math-hypergeometric: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
