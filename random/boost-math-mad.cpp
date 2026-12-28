// Random inputs for cases/boost-math-mad.case. See METHOD.md. Arguments: seed, then written or corrected.
// One to 200 finite observations and a shift that every observation takes without rounding.
#define BOOST_MATH_STANDALONE
#include <boost/math/statistics/univariate_statistics.hpp>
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
const double RTOL = 0;
const double TOP = std::numeric_limits<double>::max(), TINY = std::numeric_limits<double>::denorm_min();
bool corrected;
std::mt19937_64 rng;
double uniform(double a, double b) { return a + (b - a) * ((rng() >> 11) * 0x1p-53); }
long whole(long a, long b) { return a + long(rng() % (std::uint64_t(b - a) + 1)); }
// Short in half of the draws, up to the high limit in the others.
long length(long low, long high) { return whole(low, rng() % 2 ? low + 4 : high); }

// n finite values of one family.
std::vector<double> reals(long n, std::string& family) {
  std::vector<double> x(n);
  double scale = std::pow(10, uniform(-3, 3)), offset = (rng() % 2 ? 1 : -1) * std::pow(10, uniform(0, 15));
  long power = whole(-1022, 1023), kind = whole(0, 5);
  bool shared = rng() % 2;
  family = std::vector<std::string>{"small integers", "decimals", "ordinary", "offset", "whole range", "boundary"}[kind];
  for (double& v : x) {
    if (kind == 0) v = whole(-10, 10);
    if (kind == 1) v = whole(-10000, 10000) / 100.0;
    if (kind == 2) v = uniform(-3, 3) * scale;
    if (kind == 3) v = offset + uniform(-3, 3);
    if (kind == 4) v = (rng() % 2 ? 1 : -1) * std::ldexp(uniform(1, 2), shared ? power : whole(-1022, 1023));
    if (kind == 5) v = std::vector<double>{0, 1, -1, TINY, 0x1p-1022, TOP, -TOP}[whole(0, 6)];
  }
  return x;
}

std::string show(const std::vector<double>& x) {
  std::ostringstream s;
  s.precision(17);
  for (double v : x) s << v << " ";
  return s.str();
}

// One draw and its two numbers, or false to draw again.
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long n = length(1, 200);
  auto data = reals(n, family);
  if (rng() % 4 == 0) {
    family = "large integers";
    long top = 1L << whole(4, 53);
    for (double& v : data) v = whole(-top, top);
  }
  double shift = std::vector<double>{double(whole(-10, 10)), whole(-4000, 4000) / 4.0, std::ldexp(1, whole(-20, 60)), -data[0], double(whole(-(1L << 53), 1L << 53))}[whole(0, 4)];
  inputs = "shift " + show({shift}) + "data " + show(data);
  auto moved = data;
  for (double& v : moved) {
    volatile double sum = v + shift, back = sum - v, rest = sum - back;
    if (!std::isfinite(sum) || (v - rest) + (shift - back) != 0) return false;
    v = sum;
  }
  for (long i = 0; i < n && corrected && n % 2 == 0; i++)
    if (std::max(std::abs(data[i]), std::abs(moved[i])) > 0x1p50 || data[i] != std::floor(data[i]) || moved[i] != std::floor(moved[i])) return false;
  family += n % 2 ? ", odd count" : ", even count";
  a = boost::math::statistics::median_absolute_deviation(moved);
  b = boost::math::statistics::median_absolute_deviation(data);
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
  std::cout << "boost-math-mad: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
