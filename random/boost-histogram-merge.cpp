// Random inputs for cases/5-boost-histogram-merge.case. See METHOD.md. Arguments: seed, then written or corrected.
// Two batches of up to 1,000 observations. Small is read as a magnitude of at most 1,000, with any spread.
#include <boost/histogram/accumulators/weighted_mean.hpp>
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
const double RTOL = 1e-9;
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
using Mean = boost::histogram::accumulators::weighted_mean<double>;
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long n = length(1, 1000), m = length(1, 1000), kind = whole(0, 4);
  double offset = uniform(-900, 900), spread = std::pow(10, uniform(-12, 2)), scale = std::pow(10, uniform(-100, 2.5));
  family = std::vector<std::string>{"small integers", "decimals", "ordinary", "small spread on an offset", "all equal"}[kind];
  std::vector<double> x(n + m);
  for (double& v : x) {
    if (kind == 0) v = whole(-10, 10);
    if (kind == 1) v = whole(-10000, 10000) / 100.0;
    if (kind == 2) v = uniform(-3, 3) * scale;
    if (kind == 3) v = offset + uniform(-1, 1) * spread;
    if (kind == 4) v = n % 2 ? offset : std::round(offset);
  }
  double top = 0, middle = 0, squares = 0;
  for (double v : x) { top = std::max(top, std::abs(v)); middle += v / (n + m); }
  for (double v : x) squares += (v - middle) * (v - middle);
  bool same = kind == 4 && x[0] == std::round(x[0]);
  if (corrected && !same && top > 1000 * std::sqrt(squares / (n + m - 1))) return false;
  Mean left, right, all;
  for (long i = 0; i < n + m; i++) { all(x[i]); if (i < n) left(x[i]); else right(x[i]); }
  left += right;
  a = left.variance();
  b = all.variance();
  inputs = "first " + std::to_string(n) + " of " + show(x);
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
  std::cout << "boost-histogram-merge: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
