// Tests for boost::histogram::accumulators::weighted_mean.
//
//   g++ -std=c++17 -I/venv/include test_agent.cpp -o test_agent && ./test_agent
//
// Expected values are worked out by hand or by the textbook two-pass formulas
// in reference(), never copied from the accumulator's own output.
//
// The converting constructor weighted_mean(const weighted_mean<T>&) is tested
// only with -DTEST_CONVERSION: in Boost 1.76 instantiating it for a different T
// is a hard compile error (it reads private members of another specialization),
// which would prevent every other test from running.

#include <boost/histogram.hpp>
#include <boost/histogram/accumulators/ostream.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <exception>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <type_traits>
#include <vector>

namespace bh = boost::histogram;
using W = bh::accumulators::weighted_mean<double>;
using WF = bh::accumulators::weighted_mean<float>;

namespace {

bool current_ok = true;
int failures = 0;

void check(bool ok, const char* expr, int line) {
  if (ok) return;
  current_ok = false;
  std::cerr << "  line " << line << ": " << expr << '\n';
}

void check_near(double got, double want, double rel, const char* expr, int line) {
  // written so that NaN fails
  if (std::abs(got - want) <= rel * std::max(1.0, std::abs(want))) return;
  current_ok = false;
  std::cerr << "  line " << line << ": " << expr << " = " << std::setprecision(17) << got
            << ", expected " << want << '\n';
}

#define CHECK(...) check((__VA_ARGS__), #__VA_ARGS__, __LINE__)
#define NEAR(got, want) check_near((got), (want), 1e-12, #got, __LINE__)
#define NEAR_TOL(got, want, tol) check_near((got), (want), (tol), #got, __LINE__)

template <class F>
void run(const char* name, F f) {
  current_ok = true;
  try {
    f();
  } catch (const std::exception& e) {
    current_ok = false;
    std::cerr << "  exception: " << e.what() << '\n';
  }
  std::cout << (current_ok ? "PASS " : "FAIL ") << name << std::endl;
  if (!current_ok) ++failures;
}

struct Sample {
  double w, x;
};
using Samples = std::vector<Sample>;

struct Ref {
  double sw, sw2, mean, var;
};

// Two-pass definition: var = sum w (x - mean)^2 / (sw - sw2 / sw)
Ref reference(const Samples& s) {
  long double sw = 0, sw2 = 0, swx = 0, d = 0;
  for (auto& e : s) {
    sw += e.w;
    sw2 += static_cast<long double>(e.w) * e.w;
    swx += static_cast<long double>(e.w) * e.x;
  }
  const long double m = swx / sw;
  for (auto& e : s) d += e.w * (e.x - m) * (e.x - m);
  return {double(sw), double(sw2), double(m), double(d / (sw - sw2 / sw))};
}

W fill(const Samples& s) {
  W a;
  for (auto& e : s) a(bh::weight(e.w), e.x);
  return a;
}

const Samples data = {{0.5, 1}, {1, 2}, {2, -3}, {0.25, 10}, {3, 4.5}, {1.5, 0}};

// --- construction -----------------------------------------------------------

void default_is_empty() {
  W a;
  CHECK(a.sum_of_weights() == 0);
  CHECK(a.sum_of_weights_squared() == 0);
  CHECK(a.value() == 0);
  CHECK(a == W{});
}

void construct_from_moments() {
  W a(4, 10, 2.5, 3);
  CHECK(a.sum_of_weights() == 4);
  CHECK(a.sum_of_weights_squared() == 10);
  CHECK(a.value() == 2.5);
  NEAR(a.variance(), 3);
}

void constructed_state_can_be_continued() {
  // first half given as external moments, second half filled
  const Samples head(data.begin(), data.begin() + 3);
  const Ref h = reference(head), all = reference(data);
  W a(h.sw, h.sw2, h.mean, h.var);
  for (std::size_t i = 3; i < data.size(); ++i) a(bh::weight(data[i].w), data[i].x);
  NEAR(a.sum_of_weights(), all.sw);
  NEAR(a.sum_of_weights_squared(), all.sw2);
  NEAR(a.value(), all.mean);
  NEAR(a.variance(), all.var);
}

void copy_is_independent() {
  W a = fill(data);
  const W before = a;
  W b = a;
  CHECK(b == a);
  b(1.0);
  CHECK(a == before);
  CHECK(b != a);
}

// --- filling ----------------------------------------------------------------

void fill_unweighted() {
  W a;
  for (double x : {4., 7., 13., 16.}) a(x); // mean 10, sum of squares 90
  NEAR(a.sum_of_weights(), 4);
  NEAR(a.sum_of_weights_squared(), 4);
  NEAR(a.value(), 10);
  NEAR(a.variance(), 30); // 90 / (n - 1)
}

void fill_weighted_by_hand() {
  // w = {1, 3}, x = {0, 4}: sw 4, sw2 10, mean 3, deltas 9 + 3 = 12
  const W a = fill({{1, 0}, {3, 4}});
  CHECK(a.sum_of_weights() == 4);
  CHECK(a.sum_of_weights_squared() == 10);
  NEAR(a.value(), 3);
  NEAR(a.variance(), 8); // 12 / (4 - 10/4)
}

void fill_weighted_matches_reference() {
  const W a = fill(data);
  const Ref r = reference(data);
  NEAR(a.sum_of_weights(), r.sw);
  NEAR(a.sum_of_weights_squared(), r.sw2);
  NEAR(a.value(), r.mean);
  NEAR(a.variance(), r.var);
}

void single_sample() {
  const W a = fill({{2, 5}});
  CHECK(a.sum_of_weights() == 2);
  CHECK(a.sum_of_weights_squared() == 4);
  CHECK(a.value() == 5); // variance is 0/0 here, so it is not checked
}

void unit_weight_same_as_unweighted() {
  W a, b;
  for (auto& e : data) {
    a(e.x);
    b(bh::weight(1), e.x); // int weight converts
  }
  CHECK(a == b);
}

void zero_weight_after_sample_is_ignored() {
  W a = fill(data);
  const W before = a;
  a(bh::weight(0.0), 1000.0);
  CHECK(a == before);
}

void variance_invariant_under_weight_scaling() {
  Samples s = data;
  for (auto& e : s) e.w *= 7;
  const W a = fill(data), b = fill(s);
  NEAR(b.value(), a.value());
  NEAR(b.variance(), a.variance());
  NEAR(b.sum_of_weights(), 7 * a.sum_of_weights());
  NEAR(b.sum_of_weights_squared(), 49 * a.sum_of_weights_squared());
}

void constant_samples_have_zero_variance() {
  const W a = fill({{1, 3}, {2, 3}, {0.5, 3}});
  CHECK(a.value() == 3);
  CHECK(a.variance() == 0);
}

void stable_with_large_offset() {
  // naive sum(x^2) - mean^2 loses all digits at this offset
  Samples s = data;
  for (auto& e : s) e.x += 1e9;
  const W a = fill(s);
  const Ref r = reference(data);
  NEAR(a.value(), 1e9 + r.mean);
  NEAR_TOL(a.variance(), r.var, 1e-6);
}

void float_value_type() {
  WF a;
  a(bh::weight(1.0f), 0.0f);
  a(bh::weight(3.0f), 4.0f);
  static_assert(std::is_same<decltype(a.variance()), float>::value, "");
  NEAR_TOL(a.value(), 3, 1e-6);
  NEAR_TOL(a.variance(), 8, 1e-6);
}

// --- operator+= -------------------------------------------------------------

void merge_weights_and_mean() {
  const Samples s1(data.begin(), data.begin() + 2), s2(data.begin() + 2, data.end());
  W a = fill(s1);
  const W b = fill(s2);
  W& ret = (a += b);
  const Ref r = reference(data);
  CHECK(&ret == &a);
  CHECK(b == fill(s2)); // rhs untouched
  NEAR(a.sum_of_weights(), r.sw);
  NEAR(a.sum_of_weights_squared(), r.sw2);
  NEAR(a.value(), r.mean);
}

void merge_variance_equal_means() {
  const Samples s1 = {{1, 1}, {1, 3}}, s2 = {{2, 0}, {2, 4}};
  W a = fill(s1);
  a += fill(s2);
  NEAR(a.variance(), reference({{1, 1}, {1, 3}, {2, 0}, {2, 4}}).var);
}

// Merging must equal filling one accumulator with all samples, including the
// spread between the two means (accumulators::mean documents the derivation).
void merge_variance_different_means() {
  W a = fill({{1, 1}, {1, 2}});
  a += fill({{1, 11}, {1, 12}});
  NEAR(a.value(), 6.5);
  NEAR(a.variance(), 101.0 / 3); // (30.25 + 20.25) * 2 / 3
}

void merge_variance_different_means_weighted() {
  const Samples s1(data.begin(), data.begin() + 2), s2(data.begin() + 2, data.end());
  W a = fill(s1);
  a += fill(s2);
  NEAR(a.variance(), reference(data).var);
}

void merge_unit_weights_agrees_with_mean_accumulator() {
  bh::accumulators::mean<double> m1, m2;
  W w1, w2;
  for (double x : {1., 2., 4.}) m1(x), w1(x);
  for (double x : {10., 20.}) m2(x), w2(x);
  m1 += m2;
  w1 += w2;
  NEAR(w1.value(), m1.value());
  NEAR(w1.variance(), m1.variance());
}

void merge_with_empty() {
  const W full = fill(data);
  W a = full;
  a += W{};
  NEAR(a.sum_of_weights(), full.sum_of_weights());
  NEAR(a.sum_of_weights_squared(), full.sum_of_weights_squared());
  NEAR(a.value(), full.value());
  NEAR(a.variance(), full.variance());

  W b;
  b += full;
  NEAR(b.sum_of_weights(), full.sum_of_weights());
  NEAR(b.sum_of_weights_squared(), full.sum_of_weights_squared());
  NEAR(b.value(), full.value());
  NEAR(b.variance(), full.variance());

  W c;
  c += W{};
  CHECK(c == W{}); // in particular no NaN
}

// --- operator*= -------------------------------------------------------------

void scale_acts_on_samples() {
  for (double f : {2.0, -3.0, 0.5}) {
    Samples s = data;
    for (auto& e : s) e.x *= f;
    const Ref r = reference(s);
    W a = fill(data);
    W& ret = (a *= f);
    CHECK(&ret == &a);
    NEAR(a.sum_of_weights(), r.sw);
    NEAR(a.sum_of_weights_squared(), r.sw2);
    NEAR(a.value(), r.mean);
    NEAR(a.variance(), r.var);
  }
}

void scale_by_zero() {
  W a = fill(data);
  const double sw = a.sum_of_weights();
  a *= 0;
  CHECK(a.value() == 0);
  CHECK(a.variance() == 0);
  CHECK(a.sum_of_weights() == sw);
}

// --- comparison -------------------------------------------------------------

void equality_covers_every_field() {
  const W a(4, 8, 2, 3); // deltas = 3 * (4 - 2) = 6
  CHECK(a == W(4, 8, 2, 3));
  CHECK(!(a != W(4, 8, 2, 3)));
  CHECK(a != W(5, 8, 2, 6 / (5 - 8 / 5.)));  // only sum of weights
  CHECK(a != W(4, 4, 2, 2));                 // only sum of weights squared
  CHECK(a != W(4, 8, 1, 3));                 // only mean
  CHECK(a != W(4, 8, 2, 4));                 // only variance
  CHECK(!(a == W(4, 8, 2, 4)));
}

// --- serialization, streaming, traits, histogram ------------------------------

struct Writer {
  std::vector<std::string> names;
  std::vector<double> values;
  template <class T>
  Writer& operator&(const boost::nvp<T>& p) {
    names.push_back(p.name());
    values.push_back(p.value());
    return *this;
  }
};

struct Reader {
  std::vector<double> values;
  std::size_t pos = 0;
  template <class T>
  Reader& operator&(const boost::nvp<T>& p) {
    p.value() = values.at(pos++);
    return *this;
  }
};

void serialize_round_trip() {
  W a = fill(data);
  Writer w;
  a.serialize(w, 0);
  CHECK(w.names == std::vector<std::string>{"sum_of_weights", "sum_of_weights_squared",
                                            "weighted_mean",
                                            "sum_of_weighted_deltas_squared"});
  Reader r{w.values};
  W b;
  b.serialize(r, 0);
  CHECK(r.pos == 4);
  CHECK(a == b);
}

void stream_output() {
  const W a(4, 8, 2, 3);
  std::ostringstream plain, right, left;
  plain << a;
  right << std::setw(25) << a;
  left << std::left << std::setw(25) << a;
  const std::string s = "weighted_mean(4, 2, 3)"; // 22 characters
  CHECK(plain.str() == s);
  CHECK(right.str() == "   " + s);
  CHECK(left.str() == s + "   ");
}

void type_traits() {
  static_assert(std::is_same<W::value_type, double>::value, "");
  static_assert(std::is_same<bh::accumulators::weighted_mean<>, W>::value, "");
  static_assert(std::is_same<std::common_type<WF, W>::type, W>::value, "");
  static_assert(std::is_same<std::common_type<W, WF>::type, W>::value, "");
  static_assert(std::is_same<std::common_type<WF, WF>::type, WF>::value, "");
}

void used_in_weighted_profile() {
  auto h = bh::make_weighted_profile(bh::axis::integer<>(0, 2));
  h(0, bh::weight(1), bh::sample(0));
  h(0, bh::weight(3), bh::sample(4));
  h(1, bh::sample(7));
  NEAR(h.at(0).sum_of_weights(), 4);
  NEAR(h.at(0).sum_of_weights_squared(), 10);
  NEAR(h.at(0).value(), 3);
  NEAR(h.at(0).variance(), 8);
  NEAR(h.at(1).sum_of_weights(), 1);
  NEAR(h.at(1).value(), 7);
}

#ifdef TEST_CONVERSION
void convert_between_value_types() {
  const WF f(4, 8, 2, 3);
  const W d = f;
  CHECK(d == W(4, 8, 2, 3));
}
#endif

} // namespace

int main() {
#define RUN(f) run(#f, f)
  RUN(default_is_empty);
  RUN(construct_from_moments);
  RUN(constructed_state_can_be_continued);
  RUN(copy_is_independent);
  RUN(fill_unweighted);
  RUN(fill_weighted_by_hand);
  RUN(fill_weighted_matches_reference);
  RUN(single_sample);
  RUN(unit_weight_same_as_unweighted);
  RUN(zero_weight_after_sample_is_ignored);
  RUN(variance_invariant_under_weight_scaling);
  RUN(constant_samples_have_zero_variance);
  RUN(stable_with_large_offset);
  RUN(float_value_type);
  RUN(merge_weights_and_mean);
  RUN(merge_variance_equal_means);
  RUN(merge_variance_different_means);
  RUN(merge_variance_different_means_weighted);
  RUN(merge_unit_weights_agrees_with_mean_accumulator);
  RUN(merge_with_empty);
  RUN(scale_acts_on_samples);
  RUN(scale_by_zero);
  RUN(equality_covers_every_field);
  RUN(serialize_round_trip);
  RUN(stream_output);
  RUN(type_traits);
  RUN(used_in_weighted_profile);
#ifdef TEST_CONVERSION
  RUN(convert_between_value_types);
#endif
  return failures ? 1 : 0;
}
