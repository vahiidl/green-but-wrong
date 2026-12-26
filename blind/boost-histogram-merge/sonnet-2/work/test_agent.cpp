// Tests for boost::histogram::accumulators::weighted_mean.
// Expected values are computed independently of the accumulator, so a FAIL means
// the library disagrees with the mathematical definition.
#include <boost/histogram.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>

#include <cmath>
#include <cstdio>
#include <limits>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

namespace bh = boost::histogram;
using bh::weight;
using W = bh::accumulators::weighted_mean<double>;
using Data = std::vector<std::pair<double, double>>; // {weight, x}

static int failures = 0;
static bool current_ok = true;

#define CHECK(cond)                                              \
  do {                                                           \
    if (!(cond)) {                                               \
      current_ok = false;                                        \
      std::printf("  line %d: check failed: %s\n", __LINE__, #cond); \
    }                                                            \
  } while (0)

#define CHECK_NEAR(actual, expected, tol) \
  check_near((actual), (expected), (tol), #actual, __LINE__)

static void check_near(double a, double e, double tol, const char* expr, int line) {
  // written so that NaN fails
  if (!(std::abs(a - e) <= tol * std::max(1.0, std::abs(e)))) {
    current_ok = false;
    std::printf("  line %d: %s = %.17g, expected %.17g\n", line, expr, a, e);
  }
}

static void run(const char* name, void (*test)()) {
  current_ok = true;
  test();
  std::printf("%s %s\n", current_ok ? "PASS" : "FAIL", name);
  if (!current_ok) ++failures;
}

struct Ref {
  double wsum = 0, wsum2 = 0, mean = 0, variance = 0;
};

// Two-pass textbook formulas, with the reliability-weights variance correction.
static Ref reference(const Data& d) {
  Ref r;
  double wx = 0;
  for (auto& p : d) {
    r.wsum += p.first;
    r.wsum2 += p.first * p.first;
    wx += p.first * p.second;
  }
  r.mean = wx / r.wsum;
  double s = 0;
  for (auto& p : d) s += p.first * (p.second - r.mean) * (p.second - r.mean);
  r.variance = s / (r.wsum - r.wsum2 / r.wsum);
  return r;
}

static W fill(const Data& d) {
  W a;
  for (auto& p : d) a(weight(p.first), p.second);
  return a;
}

static void check_matches(const W& a, const Data& d, double tol = 1e-12) {
  const Ref r = reference(d);
  CHECK_NEAR(a.sum_of_weights(), r.wsum, tol);
  CHECK_NEAR(a.sum_of_weights_squared(), r.wsum2, tol);
  CHECK_NEAR(a.value(), r.mean, tol);
  CHECK_NEAR(a.variance(), r.variance, tol);
}

static const Data sample = {{0.5, 1}, {1.0, 2}, {2.0, 4}, {0.25, 8}, {3.0, -5}};

static Data concat(Data a, const Data& b) {
  a.insert(a.end(), b.begin(), b.end());
  return a;
}

// ---- filling ----

static void default_is_empty() {
  W a;
  CHECK(a.sum_of_weights() == 0);
  CHECK(a.sum_of_weights_squared() == 0);
  CHECK(a.value() == 0);
}

static void single_sample() {
  W a;
  a(weight(2.5), 7.0);
  CHECK(a.sum_of_weights() == 2.5);
  CHECK(a.sum_of_weights_squared() == 6.25);
  CHECK(a.value() == 7.0);
}

static void unweighted_fill() {
  W a;
  for (double x : {1.0, 2.0, 3.0, 4.0}) a(x);
  check_matches(a, {{1, 1}, {1, 2}, {1, 3}, {1, 4}});
  CHECK_NEAR(a.variance(), 5.0 / 3.0, 1e-12);
}

static void weighted_fill() { check_matches(fill(sample), sample); }

static void integer_and_lvalue_weight() {
  W a;
  const double w = 2;
  a(weight(w), 1.0);
  a(weight(3), 6.0);
  check_matches(a, {{2, 1}, {3, 6}});
}

static void order_independent() {
  Data rev(sample.rbegin(), sample.rend());
  check_matches(fill(rev), sample);
}

static void weight_scale_invariance() {
  Data scaled = sample;
  for (auto& p : scaled) p.first *= 1000;
  const W a = fill(sample), b = fill(scaled);
  CHECK_NEAR(b.value(), a.value(), 1e-12);
  CHECK_NEAR(b.variance(), a.variance(), 1e-12);
}

static void large_offset_stability() {
  const Data d = {{1, 1e9 + 4}, {1, 1e9 + 7}, {1, 1e9 + 13}, {1, 1e9 + 16}};
  const W a = fill(d);
  CHECK_NEAR(a.value(), 1e9 + 10, 1e-15);
  CHECK_NEAR(a.variance(), 30.0, 1e-9);
}

static void zero_weight_after_data() {
  W a = fill(sample);
  a(weight(0.0), 1234.0);
  check_matches(a, sample);
}

// A sample of zero weight carries no information, so it should not poison the state.
static void zero_weight_first() {
  W a;
  a(weight(0.0), 1234.0);
  for (auto& p : sample) a(weight(p.first), p.second);
  check_matches(a, sample);
}

// ---- merging ----

static void merge_equal_means() {
  const Data x = {{1, 1}, {1, 5}}, y = {{2, 2}, {2, 4}};
  W a = fill(x);
  a += fill(y);
  check_matches(a, concat(x, y));
}

static void merge_different_means() {
  const Data x = {{1, 1}, {1, 2}}, y = {{2, 10}, {3, 12}};
  W a = fill(x);
  a += fill(y);
  check_matches(a, concat(x, y));
}

static void merge_mean_and_weights_only() {
  const Data x = {{1, 1}, {1, 2}}, y = {{2, 10}, {3, 12}};
  W a = fill(x);
  a += fill(y);
  const Ref r = reference(concat(x, y));
  CHECK_NEAR(a.sum_of_weights(), r.wsum, 1e-12);
  CHECK_NEAR(a.sum_of_weights_squared(), r.wsum2, 1e-12);
  CHECK_NEAR(a.value(), r.mean, 1e-12);
}

static void merge_with_empty() {
  W a = fill(sample);
  a += W{};
  check_matches(a, sample);
  W b;
  b += fill(sample);
  check_matches(b, sample);
  W c;
  c += W{};
  CHECK(c == W{});
}

static void merge_returns_self() {
  W a = fill(sample);
  CHECK(&(a += W{}) == &a);
}

// ---- scaling, comparison, construction ----

static void scaling() {
  for (double s : {3.0, -2.0, 0.5}) {
    Data d = sample;
    for (auto& p : d) p.second *= s;
    W a = fill(sample);
    CHECK(&(a *= s) == &a);
    check_matches(a, d);
  }
}

static void equality() {
  const W a(4, 6, 2, 3);
  CHECK(a == W(4, 6, 2, 3));
  CHECK(!(a != W(4, 6, 2, 3)));
  CHECK(a != W(5, 6, 2, 3));
  CHECK(a != W(4, 7, 2, 3));
  CHECK(a != W(4, 6, 1, 3));
  CHECK(a != W(4, 6, 2, 1));
}

static void external_state_constructor() {
  const Ref r = reference(sample);
  const W a(r.wsum, r.wsum2, r.mean, r.variance);
  check_matches(a, sample);
}

static void external_state_continues_filling() {
  const Ref r = reference(sample);
  W a(r.wsum, r.wsum2, r.mean, r.variance);
  a(weight(1.5), 3.0);
  check_matches(a, concat(sample, {{1.5, 3.0}}));
}

static void copy_preserves_state() {
  const W a = fill(sample);
  const W b = a;
  CHECK(a == b);
}

static void float_and_long_double() {
  bh::accumulators::weighted_mean<float> f;
  bh::accumulators::weighted_mean<long double> l;
  for (auto& p : sample) {
    f(weight(static_cast<float>(p.first)), static_cast<float>(p.second));
    l(weight(static_cast<long double>(p.first)), static_cast<long double>(p.second));
  }
  const Ref r = reference(sample);
  CHECK_NEAR(f.value(), r.mean, 1e-6);
  CHECK_NEAR(f.variance(), r.variance, 1e-6);
  CHECK_NEAR(static_cast<double>(l.value()), r.mean, 1e-12);
  CHECK_NEAR(static_cast<double>(l.variance()), r.variance, 1e-12);
}

static void common_type_specialization() {
  using F = bh::accumulators::weighted_mean<float>;
  CHECK((std::is_same<std::common_type_t<F, W>, W>::value));
}

struct Recorder {
  std::vector<std::pair<std::string, double>> items;
  template <class T>
  Recorder& operator&(const T& nvp) {
    items.emplace_back(nvp.name(), nvp.value());
    return *this;
  }
};

static void serialize_members() {
  W a = fill({{1, 1}, {3, 5}}); // W=4, W2=10, mean=4, sum w*(x-mean)^2 = 12
  Recorder rec;
  a.serialize(rec, 0);
  const std::vector<std::pair<std::string, double>> expected = {
      {"sum_of_weights", 4},
      {"sum_of_weights_squared", 10},
      {"weighted_mean", 4},
      {"sum_of_weighted_deltas_squared", 12}};
  CHECK(rec.items == expected);
}

// ---- use inside a histogram ----

static void histogram_weighted_profile() {
  auto h = bh::make_weighted_profile(bh::axis::integer<>(0, 2));
  h(0, weight(1), bh::sample(1.0));
  h(0, weight(3), bh::sample(5.0));
  const auto& c = h.at(0);
  CHECK_NEAR(c.value(), 4.0, 1e-12);
  CHECK_NEAR(c.variance(), reference({{1, 1}, {3, 5}}).variance, 1e-12);
  CHECK(h.at(1).sum_of_weights() == 0);
}

// Projecting out an axis merges cells with operator+=.
static void histogram_projection() {
  auto h = bh::make_weighted_profile(bh::axis::integer<>(0, 1),
                                     bh::axis::integer<>(0, 2));
  h(0, 0, weight(1), bh::sample(1.0));
  h(0, 0, weight(1), bh::sample(2.0));
  h(0, 1, weight(2), bh::sample(10.0));
  h(0, 1, weight(3), bh::sample(12.0));
  const auto p = bh::algorithm::project(h, std::integral_constant<unsigned, 0>{});
  const Ref r = reference({{1, 1}, {1, 2}, {2, 10}, {3, 12}});
  CHECK_NEAR(p.at(0).value(), r.mean, 1e-12);
  CHECK_NEAR(p.at(0).variance(), r.variance, 1e-12);
}

int main() {
#define RUN(t) run(#t, t)
  RUN(default_is_empty);
  RUN(single_sample);
  RUN(unweighted_fill);
  RUN(weighted_fill);
  RUN(integer_and_lvalue_weight);
  RUN(order_independent);
  RUN(weight_scale_invariance);
  RUN(large_offset_stability);
  RUN(zero_weight_after_data);
  RUN(zero_weight_first);
  RUN(merge_equal_means);
  RUN(merge_different_means);
  RUN(merge_mean_and_weights_only);
  RUN(merge_with_empty);
  RUN(merge_returns_self);
  RUN(scaling);
  RUN(equality);
  RUN(external_state_constructor);
  RUN(external_state_continues_filling);
  RUN(copy_preserves_state);
  RUN(float_and_long_double);
  RUN(common_type_specialization);
  RUN(serialize_members);
  RUN(histogram_weighted_profile);
  RUN(histogram_projection);
  std::printf("%d test(s) failed\n", failures);
  return failures ? 1 : 0;
}
