// Random inputs for cases/boost-math-gamma.case. See METHOD.md. Arguments: seed, then written or corrected.
// Any positive finite scale and x from zero to a million times the scale.
#define BOOST_MATH_STANDALONE
#include <boost/math/distributions/gamma.hpp>
#include <boost/math/distributions/exponential.hpp>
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
const double RTOL = 1e-12;
const double TOP = std::numeric_limits<double>::max(), TINY = std::numeric_limits<double>::denorm_min();
bool corrected;
std::mt19937_64 rng;
double uniform(double a, double b) { return a + (b - a) * ((rng() >> 11) * 0x1p-53); }
long whole(long a, long b) { return a + long(rng() % (std::uint64_t(b - a) + 1)); }
// Short in half of the draws, up to the high limit in the others.
long length(long low, long high) { return whole(low, rng() % 2 ? low + 4 : high); }

// One positive finite value.
double positive(std::string& family) {
  switch (whole(0, 4)) {
    case 0: family = "small integers"; return whole(1, 10);
    case 1: family = "decimals"; return whole(1, 1000) / 100.0;
    case 2: family = "ordinary"; return std::pow(10, uniform(-3, 3));
    case 3: family = "whole range"; return std::ldexp(uniform(1, 2), whole(-1022, 1023));
    default: family = "boundary"; return std::vector<double>{TINY, 0x1p-1022, 1, TOP}[whole(0, 3)];
  }
}

std::string show(const std::vector<double>& x) {
  std::ostringstream s;
  s.precision(17);
  for (double v : x) s << v << " ";
  return s.str();
}

// One draw and its two numbers, or false to draw again.
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  double scale = positive(family);
  double x = scale * std::vector<double>{0, 1, uniform(0, 1), uniform(0, 40), uniform(0, 800), std::pow(10, uniform(-300, 6))}[whole(0, 5)];
  if (!std::isfinite(x)) return false;
  if (corrected && (scale < 1e-300 || scale > 1e300 || x > 700 * scale || std::exp(-x / scale) / scale < 1e-300)) return false;
  inputs = "scale, x: " + show({scale, x});
  a = pdf(boost::math::gamma_distribution<double>(1, scale), x);
  b = pdf(boost::math::exponential_distribution<double>(1.0 / scale), x);
  return true;
}

int main(int, char** arguments) {
  rng.seed(std::stoull(arguments[1]));
  corrected = arguments[2] == std::string("corrected");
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
  std::cout << "boost-math-gamma: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
