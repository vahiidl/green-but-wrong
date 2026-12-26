// Tests for boost::histogram::accumulators::weighted_mean.
// Expected values come from the textbook definitions, not from the library:
//   W = sum w, W2 = sum w^2, mean = sum(w x) / W,
//   variance = sum(w (x - mean)^2) / (W - W2 / W)
#include <boost/histogram.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

namespace bh = boost::histogram;
using wm = bh::accumulators::weighted_mean<double>;
using data = std::vector<std::pair<double, double>>; // {weight, x}

static int failures = 0;

static void report(const std::string& name, bool ok) {
  std::printf("%s %s\n", ok ? "PASS" : "FAIL", name.c_str());
  if (!ok) ++failures;
}

static bool close(double a, double b, double tol = 1e-12) {
  return std::abs(a - b) <= tol * std::max({1.0, std::abs(a), std::abs(b)});
}

struct stats { double w, w2, mean, var; };

static stats reference(const data& d) {
  double w = 0, w2 = 0, wx = 0, ss = 0;
  for (auto& p : d) { w += p.first; w2 += p.first * p.first; wx += p.first * p.second; }
  const double mean = wx / w;
  for (auto& p : d) ss += p.first * (p.second - mean) * (p.second - mean);
  return {w, w2, mean, ss / (w - w2 / w)};
}

static wm fill(const data& d) {
  wm a;
  for (auto& p : d) a(bh::weight(p.first), p.second);
  return a;
}

static bool matches(const wm& a, const stats& s, double tol = 1e-12) {
  const bool ok = close(a.sum_of_weights(), s.w, tol) &&
                  close(a.sum_of_weights_squared(), s.w2, tol) &&
                  close(a.value(), s.mean, tol) && close(a.variance(), s.var, tol);
  if (!ok)
    std::printf("  got      W=%.17g W2=%.17g mean=%.17g var=%.17g\n"
                "  expected W=%.17g W2=%.17g mean=%.17g var=%.17g\n",
                a.sum_of_weights(), a.sum_of_weights_squared(), a.value(), a.variance(),
                s.w, s.w2, s.mean, s.var);
  return ok;
}

// Records the serialized values, or writes them back when loading.
struct archive {
  std::vector<double> values;
  std::vector<std::string> names;
  bool loading = false;
  std::size_t i = 0;
  template <class T>
  archive& operator&(const boost::nvp<T>& p) {
    if (loading) p.value() = values.at(i++);
    else { names.push_back(p.name()); values.push_back(p.value()); }
    return *this;
  }
};

int main() {
  const data d{{1, 1}, {2, 5}, {0.5, -3}, {3, 2}, {1.5, 8}};
  const data left(d.begin(), d.begin() + 2), right(d.begin() + 2, d.end());

  {
    wm a;
    report("default_is_zero",
           a.sum_of_weights() == 0 && a.sum_of_weights_squared() == 0 && a.value() == 0);
  }
  {
    wm a;
    a(bh::weight(2.5), 7.0);
    report("single_sample",
           a.sum_of_weights() == 2.5 && a.sum_of_weights_squared() == 6.25 && a.value() == 7);
  }
  report("weighted_fill", matches(fill(d), reference(d)));
  {
    wm a;
    data unit;
    for (double x : {4.0, 7.0, 13.0, 16.0}) { a(x); unit.push_back({1, x}); }
    report("unweighted_fill", matches(a, reference(unit)) && close(a.variance(), 30));
  }
  {
    data r(d.rbegin(), d.rend());
    report("order_independent", matches(fill(r), reference(d)));
  }
  {
    data s = d;
    for (auto& p : s) p.first *= 10;
    const wm a = fill(d), b = fill(s);
    report("weight_scale_invariance",
           close(a.value(), b.value()) && close(a.variance(), b.variance()));
  }
  {
    data s = d;
    for (auto& p : s) p.second += 1e9;
    // doubles near 1e9 are about 1.2e-7 apart, so allow for that rounding
    report("large_offset_stability", matches(fill(s), reference(s), 1e-6));
  }
  {
    const wm a(4, 6, 3, 2);
    report("value_constructor", a.sum_of_weights() == 4 && a.sum_of_weights_squared() == 6 &&
                                    a.value() == 3 && close(a.variance(), 2));
  }
  {
    const stats s = reference(d);
    report("value_constructor_round_trip", matches(wm(s.w, s.w2, s.mean, s.var), s));
  }
  {
    wm a = fill(d);
    a *= -3;
    data s = d;
    for (auto& p : s) p.second *= -3;
    report("scaling", matches(a, reference(s)));
  }
  {
    const wm a = fill(d), b = a;
    wm c = a;
    c(1.0);
    report("equality", a == b && !(a != b) && a != c && !(a == c));
  }
  {
    wm a = fill(d);
    a += wm{};
    report("merge_empty_rhs", matches(a, reference(d)));
  }
  {
    wm a;
    a += fill(d);
    report("merge_into_empty", matches(a, reference(d)));
  }
  {
    wm a, b;
    a += b;
    report("merge_two_empty", a == wm{});
  }
  {
    // both parts have mean 2, so there is no between-group contribution
    const data p{{1, 1}, {1, 3}}, q{{2, 0}, {2, 4}};
    data all = p;
    all.insert(all.end(), q.begin(), q.end());
    wm a = fill(p);
    a += fill(q);
    report("merge_equal_means", matches(a, reference(all)));
  }
  {
    wm a = fill(left);
    a += fill(right);
    const stats s = reference(d);
    report("merge_sums_and_mean", close(a.sum_of_weights(), s.w) &&
                                      close(a.sum_of_weights_squared(), s.w2) &&
                                      close(a.value(), s.mean));
    report("merge_different_means_variance", matches(a, s));
  }
  {
    // a zero-weight sample should not affect the result
    wm a;
    a(bh::weight(0.0), 100.0);
    for (auto& p : d) a(bh::weight(p.first), p.second);
    report("zero_weight_first_sample", matches(a, reference(d)));
  }
  {
    wm a = fill(left);
    a(bh::weight(0.0), 100.0);
    for (auto& p : right) a(bh::weight(p.first), p.second);
    report("zero_weight_later_sample", matches(a, reference(d)));
  }
  {
    bh::accumulators::weighted_mean<float> a;
    for (auto& p : d)
      a(bh::weight(static_cast<float>(p.first)), static_cast<float>(p.second));
    const stats s = reference(d);
    report("float_value_type",
           close(a.value(), s.mean, 1e-6) && close(a.variance(), s.var, 1e-6));
  }
  {
    wm a = fill(d), b;
    archive ar;
    a.serialize(ar, 0);
    const std::vector<std::string> names{"sum_of_weights", "sum_of_weights_squared",
                                         "weighted_mean", "sum_of_weighted_deltas_squared"};
    const bool names_ok = ar.names == names;
    ar.loading = true;
    b.serialize(ar, 0);
    report("serialization_round_trip", names_ok && a == b);
  }
  {
    auto h = bh::make_weighted_profile(bh::axis::integer<>(0, 2));
    for (auto& p : d) h(0, bh::weight(p.first), bh::sample(p.second));
    const auto& c = h.at(0);
    const stats s = reference(d);
    report("weighted_profile_fill", close(c.value(), s.mean) && close(c.variance(), s.var) &&
                                        h.at(1).sum_of_weights() == 0);
  }

#ifdef TEST_CONVERSION
  // Opt-in: the converting constructor may not compile.
  {
    const bh::accumulators::weighted_mean<float> f(4, 6, 3, 2);
    const wm a = f;
    report("converting_constructor", a.sum_of_weights() == 4 && a.value() == 3);
  }
#endif

  std::printf("%d test(s) failed\n", failures);
  return failures ? 1 : 0;
}
