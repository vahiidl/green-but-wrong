// Random inputs for cases/boost-histogram-circular.case. See METHOD.md. Arguments: seed, then written or corrected.
// One to 50 bins with increasing finite edges and positions from zero up to and including the number of bins.
#include <boost/histogram/axis/variable.hpp>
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

const long COUNT = 100000;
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
namespace axis = boost::histogram::axis;
using Circular = axis::variable<double, axis::null_type, axis::option::circular_t>;
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long n = length(1, 50);
  auto edges = reals(n + 1, family);
  std::sort(edges.begin(), edges.end());
  if (std::adjacent_find(edges.begin(), edges.end()) != edges.end()) return false;
  double i = std::vector<double>{double(whole(0, n)), uniform(0, n), whole(0, 2 * n) / 2.0, double(n)}[whole(0, 3)];
  if (corrected && (i == n || edges[0] < -1e300 || edges[n] > 1e300)) return false;
  family += i == n ? ", at the last edge" : "";
  a = Circular(edges).value(i);
  b = axis::variable<double>(edges).value(i);
  inputs = "position " + show({i}) + "edges " + show(edges);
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
  std::cout << "boost-histogram-circular: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
