// Random inputs for cases/boost-histogram-unsigned.case. See METHOD.md. Arguments: seed, then written or corrected.
// Three pairs of integer types, one to 2^31 - 2 bins, any limits and values both types hold.
#include <boost/histogram/axis/integer.hpp>
#include <type_traits>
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
std::mt19937_64 rng;
double uniform(double a, double b) { return a + (b - a) * ((rng() >> 11) * 0x1p-53); }
long whole(long a, long b) { return a + long(rng() % (std::uint64_t(b - a) + 1)); }
// Short in half of the draws, up to the high limit in the others.
long length(long low, long high) { return whole(low, rng() % 2 ? low + 4 : high); }

// One draw and its two numbers, or false to draw again.
using boost::histogram::axis::integer;
template <class Signed>
void both(long start, long bins, long x, double& a, double& b) {
  using Unsigned = std::make_unsigned_t<Signed>;
  a = integer<Unsigned>(Unsigned(start), Unsigned(start + bins)).index(Unsigned(x));
  b = integer<Signed>(Signed(start), Signed(start + bins)).index(Signed(x));
}
bool draw(std::string& family, std::string& inputs, double& a, double& b) {
  long kind = whole(0, 2);
  long top = std::vector<long>{INT32_MAX, INT16_MAX, INT64_MAX}[kind];
  family = std::vector<std::string>{"32-bit", "16-bit", "64-bit"}[kind];
  long most = std::min(top, long(INT32_MAX) - 1), bins = rng() % 3 ? length(1, 1000) : whole(1, most);
  long start = std::vector<long>{0, whole(0, 5), whole(0, top - bins), top - bins}[whole(0, 3)];
  if (start > top - bins) return false;
  long x = std::vector<long>{whole(0, top), 0, top, start, start + bins, start + bins - 1, start - 1, whole(start, start + bins)}[whole(0, 7)];
  if (x < 0) return false;
  if (kind == 0) both<int>(start, bins, x, a, b);
  if (kind == 1) both<short>(start, bins, x, a, b);
  if (kind == 2) both<long>(start, bins, x, a, b);
  inputs = "start " + std::to_string(start) + ", bins " + std::to_string(bins) + ", value " + std::to_string(x);
  return true;
}

int main(int, char** arguments) {
  rng.seed(std::stoull(arguments[1]));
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
  std::cout << "boost-histogram-unsigned: seed " << arguments[1] << ", " << pairs << " pairs, " << failures << " failures, largest relative error " << worst << ", " << undefined << " undefined pairs\n";
  for (auto& f : families) std::cout << "  " << f.first << ": " << f.second.second << " of " << f.second.first << " failed\n";
  for (auto& line : first) std::cout << "  failure: " << line << "\n";
  if (!shortest.empty()) std::cout << "  shortest failure: " << shortest.substr(0, 600) << "\n";
  if (pairs != COUNT) return 2;
  return failures != 0;
}
