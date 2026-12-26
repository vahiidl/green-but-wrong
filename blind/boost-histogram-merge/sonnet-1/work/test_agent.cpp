// Tests for boost::histogram::accumulators::weighted_mean.
// Expected values come from the textbook two-pass definition:
//   W = sum w, W2 = sum w^2, mean = sum(w x) / W,
//   variance = sum w (x - mean)^2 / (W - W2 / W)
#include <boost/histogram/accumulators/ostream.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>
#include <boost/histogram/weight.hpp>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <sstream>
#include <type_traits>
#include <utility>
#include <vector>

namespace bh = boost::histogram;
using bh::weight;
using acc = bh::accumulators::weighted_mean<double>;
using data = std::vector<std::pair<double, double>>; // (weight, x)

static int failures = 0;

static void report(const char* name, bool ok) {
  std::printf("%s %s\n", ok ? "PASS" : "FAIL", name);
  if (!ok) ++failures;
}

static bool close(double a, double b, double tol = 1e-12) {
  return std::abs(a - b) <= tol * std::max({1.0, std::abs(a), std::abs(b)});
}

static acc fill(const data& d) {
  acc a;
  for (const auto& p : d) a(weight(p.first), p.second);
  return a;
}

// Compare an accumulator with the two-pass result; print details on mismatch.
static bool matches(const acc& a, const data& d, double tol = 1e-12) {
  double w = 0, w2 = 0, wx = 0, ss = 0;
  for (const auto& p : d) {
    w += p.first;
    w2 += p.first * p.first;
    wx += p.first * p.second;
  }
  const double mean = wx / w;
  for (const auto& p : d) ss += p.first * (p.second - mean) * (p.second - mean);
  const double var = ss / (w - w2 / w);

  const bool ok = close(a.sum_of_weights(), w, tol) &&
                  close(a.sum_of_weights_squared(), w2, tol) &&
                  close(a.value(), mean, tol) && close(a.variance(), var, tol);
  if (!ok)
    std::fprintf(stderr,
                 "  got      W=%.17g W2=%.17g mean=%.17g var=%.17g\n"
                 "  expected W=%.17g W2=%.17g mean=%.17g var=%.17g\n",
                 a.sum_of_weights(), a.sum_of_weights_squared(), a.value(), a.variance(),
                 w, w2, mean, var);
  return ok;
}

int main() {
  const data d = {{0.5, 1}, {1.5, 4}, {2, -3}, {0.25, 10}, {3, 2.5}};
  const data left(d.begin(), d.begin() + 2), right(d.begin() + 2, d.end());

  {
    const acc a;
    report("default_is_zero", a.sum_of_weights() == 0 &&
                                  a.sum_of_weights_squared() == 0 && a.value() == 0);
  }
  {
    acc a;
    a(weight(2.0), 7.0);
    report("single_sample", a.sum_of_weights() == 2 && a.sum_of_weights_squared() == 4 &&
                                a.value() == 7);
  }
  report("weighted_fill", matches(fill(d), d));
  {
    acc a;
    data unit;
    for (double x : {4.0, 7.0, 13.0, 16.0}) {
      a(x);
      unit.emplace_back(1.0, x);
    }
    report("unweighted_fill", matches(a, unit) && close(a.value(), 10) &&
                                  close(a.variance(), 30));
  }
  report("order_independent", matches(fill(data(d.rbegin(), d.rend())), d));
  {
    acc a = fill(d);
    a(weight(0.0), 1000.0);
    report("zero_weight_after_data", matches(a, d));
  }
  {
    data shifted = d;
    for (auto& p : shifted) p.second += 1e9;
    report("large_offset_stability", matches(fill(shifted), shifted, 1e-7));
  }
  {
    const acc a(4.0, 6.0, 3.0, 2.0);
    report("external_state_constructor",
           a.sum_of_weights() == 4 && a.sum_of_weights_squared() == 6 && a.value() == 3 &&
               close(a.variance(), 2));
  }
  {
    const acc a = fill(d);
    const acc b(a.sum_of_weights(), a.sum_of_weights_squared(), a.value(), a.variance());
    report("constructor_round_trip", matches(b, d));
  }
  // The converting constructor reads private members of weighted_mean<T>, and there is
  // no friend declaration, so using it is a compile error. That cannot be detected at
  // run time (or by SFINAE), so the default build records the failure by hand. Build
  // with -DTEST_CONVERSION to compile the real check, e.g. after a library fix.
#ifdef TEST_CONVERSION
  {
    bh::accumulators::weighted_mean<float> f;
    f(weight(1.0f), 2.0f);
    f(weight(3.0f), 6.0f);
    const acc a = f;
    report("converting_constructor",
           a.sum_of_weights() == 4 && a.sum_of_weights_squared() == 10 &&
               a.value() == 5 && close(a.variance(), f.variance(), 1e-6));
  }
#else
  std::fprintf(stderr, "  does not compile; see -DTEST_CONVERSION\n");
  report("converting_constructor", false);
#endif
  report("common_type",
         std::is_same<std::common_type_t<bh::accumulators::weighted_mean<float>, acc>,
                      acc>::value);
  {
    const acc a = fill(d), b = fill(d);
    acc c = fill(d);
    c(weight(1.0), 0.0);
    report("equality", a == b && !(a != b) && a != c && !(a == c));
  }
  {
    acc a = fill(d);
    a *= -2.5;
    data scaled = d;
    for (auto& p : scaled) p.second *= -2.5;
    report("scaling", matches(a, scaled));
  }
  {
    acc a = fill(d);
    a += acc();
    report("merge_empty_rhs", matches(a, d));
  }
  {
    acc a;
    a += fill(d);
    report("merge_into_empty", matches(a, d));
  }
  {
    acc a;
    a += acc();
    report("merge_two_empty", a == acc());
  }
  {
    // Both halves have the same weighted mean (2).
    const data l = {{1, 1}, {1, 3}}, r = {{2, 0}, {2, 4}};
    data all = l;
    all.insert(all.end(), r.begin(), r.end());
    acc a = fill(l);
    a += fill(r);
    report("merge_equal_means", matches(a, all));
  }
  {
    acc a = fill(left);
    a += fill(right);
    report("merge_different_means", matches(a, d));
  }
  {
    std::ostringstream os;
    os << acc(4.0, 6.0, 3.0, 2.0);
    report("stream_output", os.str() == "weighted_mean(4, 3, 2)");
    if (os.str() != "weighted_mean(4, 3, 2)")
      std::fprintf(stderr, "  got '%s'\n", os.str().c_str());
  }

  std::printf("%d test(s) failed\n", failures);
  return failures ? 1 : 0;
}
