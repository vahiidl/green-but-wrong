// Random inputs for cases/boost-math-binomial.case. See METHOD.md. Arguments: seed, then written or corrected.
// Zero to 2^31 - 1 trials and any probability from 0 to 1. The case allows 1e-12 for rounding at one half.
#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/binomial.hpp>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <vector>

const long COUNT = 10000;
double RTOL = 2e-12;
const double TOP = std::numeric_limits<double>::max(), TINY = std::numeric_limits<double>::denorm_min();
bool corrected;
std::mt19937_64 rng;
double uniform(double a, double b) { return a + (b - a) * ((rng() >> 11) * 0x1p-53); }
long whole(long a, long b) { return a + long(rng() % (std::uint64_t(b - a) + 1)); }
// Short in half of the draws, up to the high limit in the others.
long length(long low, long high) { return whole(low, rng() % 2 ? low + 4 : high); }

std::string show(const std::vector<double>& x) {
  std::ostringstream s;
  s.precision(17);
  for (double v : x) s << v << " ";
  return s.str();
}

// One draw and its two numbers, or false to draw again.
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long kind = whole(0, 3);
  long n = kind == 0 ? whole(0, 20) : kind == 1 ? whole(0, 1000) : long(std::pow(2, uniform(0, 31))) - (rng() % 2);
  double p = std::vector<double>{uniform(0, 1), whole(0, 1000) / 1000.0, 0, 1, 0.5, std::pow(10, -uniform(0, 300)), 1 - std::ldexp(1, -whole(1, 53)), n ? double(whole(0, n)) / n : 0.5}[whole(0, 7)];
  family = kind == 0 ? "up to 20 trials" : kind == 1 ? "up to 1000 trials" : "up to 2^31 trials";
  if (p == 0 || p == 1) family += ", certain outcome";
  inputs = show({double(n), p});
  boost::math::binomial d(n, p);
  a = std::min(cdf(d, median(d)), 0.5);
  b = 0.5;
  return true;
}

int main(int, char** arguments) {
  rng.seed(std::stoull(arguments[1]));
  corrected = arguments[2] == std::string("corrected");
  if (corrected) RTOL = 0;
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
  std::cout << "boost-math-binomial: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
