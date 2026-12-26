// Tests for boost::histogram::accumulators::weighted_mean.
//
//   g++ -std=c++17 -I/venv/include test_agent.cpp -o test_agent && ./test_agent
//
// Expected values are hand-computed or come from a direct two-pass evaluation
// of the definition, never from the accumulator itself.
//
// Converting between value types (weighted_mean<float> -> <double>) is a hard
// compile error in Boost 1.76, so that test would prevent the whole file from
// building. Enable it with -DTEST_CONVERSION.

#include <boost/histogram.hpp>
#include <boost/histogram/accumulators/ostream.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>

#include <algorithm>
#include <cmath>
#include <exception>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

namespace bh = boost::histogram;
using bh::weight;
using W = bh::accumulators::weighted_mean<double>;
using WF = bh::accumulators::weighted_mean<float>;

static bool ok;       // state of the current test
static int failures;  // number of failed tests

#define CHECK(cond)                                                            \
  do {                                                                         \
    if (!(cond)) {                                                             \
      ok = false;                                                              \
      std::cerr << "  line " << __LINE__ << ": " #cond "\n";                   \
    }                                                                          \
  } while (0)

static void near_(double got, double want, double rel, int line, const char* what) {
  // written so that NaN fails
  if (!(std::abs(got - want) <= rel * std::max(1.0, std::abs(want)))) {
    ok = false;
    std::cerr << "  line " << line << ": " << what << " = " << std::setprecision(12)
              << got << ", expected " << want << "\n";
  }
}
#define NEAR(got, want) near_(got, want, 1e-12, __LINE__, #got)
#define NEAR_TOL(got, want, tol) near_(got, want, tol, __LINE__, #got)

template <class F>
void test(const char* name, F f) {
  ok = true;
  try {
    f();
  } catch (const std::exception& e) {
    ok = false;
    std::cerr << "  exception: " << e.what() << "\n";
  }
  std::cout << (ok ? "PASS " : "FAIL ") << name << std::endl;
  if (!ok) ++failures;
}

using Data = std::vector<std::pair<double, double>>; // (weight, x)

static W fill(const Data& d) {
  W a;
  for (auto& p : d) a(weight(p.first), p.second);
  return a;
}

struct Ref {
  double w = 0, w2 = 0, mean = 0, var = 0;
};

// Two-pass evaluation of the definition.
static Ref reference(const Data& d) {
  long double w = 0, w2 = 0, wx = 0, s = 0;
  for (auto& p : d) {
    w += p.first;
    w2 += (long double)p.first * p.first;
    wx += (long double)p.first * p.second;
  }
  const long double m = wx / w;
  for (auto& p : d) s += p.first * (p.second - m) * (p.second - m);
  return {double(w), double(w2), double(m), double(s / (w - w2 / w))};
}

static Data concat(Data a, const Data& b) {
  a.insert(a.end(), b.begin(), b.end());
  return a;
}

static const Data A{{1, 1}, {2, 2}, {0.5, 4}};
static const Data B{{3, 10}, {1, 12}, {0.25, -3}};

// Minimal archives, to avoid depending on Boost.Serialization.
struct Saver {
  std::map<std::string, double> data;
  template <class T>
  Saver& operator&(const boost::nvp<T>& p) {
    data[p.name()] = p.value();
    return *this;
  }
};
struct Loader {
  std::map<std::string, double> data;
  template <class T>
  Loader& operator&(const boost::nvp<T>& p) {
    p.value() = data.at(p.name());
    return *this;
  }
};

int main() {
  test("default_constructed_is_empty", [] {
    W a;
    CHECK(a.sum_of_weights() == 0);
    CHECK(a.sum_of_weights_squared() == 0);
    CHECK(a.value() == 0);
    CHECK(a == W{});
  });

  test("construct_from_state", [] {
    const W a(4, 6, 2.5, 3);
    NEAR(a.sum_of_weights(), 4);
    NEAR(a.sum_of_weights_squared(), 6);
    NEAR(a.value(), 2.5);
    NEAR(a.variance(), 3);
  });

  test("constructed_state_can_be_filled_further", [] {
    const Ref r = reference(A);
    W a(r.w, r.w2, r.mean, r.var);
    for (auto& p : B) a(weight(p.first), p.second);
    const Ref all = reference(concat(A, B));
    NEAR(a.sum_of_weights(), all.w);
    NEAR(a.sum_of_weights_squared(), all.w2);
    NEAR(a.value(), all.mean);
    NEAR(a.variance(), all.var);
  });

  test("single_sample", [] {
    W a;
    a(weight(3), 7);
    NEAR(a.sum_of_weights(), 3);
    NEAR(a.sum_of_weights_squared(), 9);
    NEAR(a.value(), 7);
  });

  test("unweighted_fill_is_ordinary_mean_and_sample_variance", [] {
    W a, b;
    for (double x : {2., 4., 4., 4., 5., 5., 7., 9.}) {
      a(x);
      b(weight(1), x);
    }
    NEAR(a.sum_of_weights(), 8);
    NEAR(a.sum_of_weights_squared(), 8);
    NEAR(a.value(), 5);
    NEAR(a.variance(), 32. / 7);
    CHECK(a == b);
  });

  test("weighted_fill_known_values", [] {
    // sums of w and w^2: 4 and 7.5; mean (0.5+2+7.5)/4 = 2.5
    // sum w d^2 = 1.125+0.25+0.625 = 2; variance = 2/(4-7.5/4) = 16/17
    const W a = fill({{0.5, 1}, {1, 2}, {2.5, 3}});
    NEAR(a.sum_of_weights(), 4);
    NEAR(a.sum_of_weights_squared(), 7.5);
    NEAR(a.value(), 2.5);
    NEAR(a.variance(), 16. / 17);
  });

  test("weighted_fill_matches_two_pass_reference", [] {
    Data d;
    unsigned s = 12345; // small deterministic LCG
    auto next = [&s] { return (s = s * 1103515245u + 12345u) / 4294967296.0; };
    for (int i = 0; i < 1000; ++i) {
      const double w = 0.1 + 5 * next();
      d.emplace_back(w, 20 * next() - 10);
    }
    const W a = fill(d);
    const Ref r = reference(d);
    NEAR_TOL(a.sum_of_weights(), r.w, 1e-11);
    NEAR_TOL(a.sum_of_weights_squared(), r.w2, 1e-11);
    NEAR_TOL(a.value(), r.mean, 1e-11);
    NEAR_TOL(a.variance(), r.var, 1e-11);
  });

  test("fill_order_does_not_matter", [] {
    Data d = concat(A, B);
    const W a = fill(d);
    std::reverse(d.begin(), d.end());
    const W b = fill(d);
    NEAR(a.value(), b.value());
    NEAR(a.variance(), b.variance());
  });

  test("identical_samples_have_zero_variance", [] {
    const W a = fill({{1, 3}, {2, 3}, {7, 3}});
    CHECK(a.value() == 3);
    CHECK(a.variance() == 0);
  });

  test("common_weight_factor_leaves_mean_and_variance", [] {
    Data d = B;
    for (auto& p : d) p.first *= 10;
    NEAR(fill(d).value(), fill(B).value());
    NEAR(fill(d).variance(), fill(B).variance());
  });

  test("numerically_stable_for_large_offset", [] {
    const double o = 1e9;
    const W a = fill({{1, o + 4}, {1, o + 7}, {1, o + 13}, {1, o + 16}});
    CHECK(std::abs(a.value() - (o + 10)) < 1e-6);
    NEAR_TOL(a.variance(), 30, 1e-6);
  });

  test("weight_of_other_arithmetic_type", [] {
    W a, b;
    const int n = 2;
    a(weight(n), 1);
    a(weight(3.0f), 5);
    b(weight(2.0), 1);
    b(weight(3.0), 5);
    CHECK(a == b);
  });

  test("zero_weight_after_other_samples_is_noop", [] {
    W a = fill(A);
    a(weight(0), 1000);
    CHECK(a == fill(A));
  });

  // The result is documented as undefined only while sum_of_weights() == 0,
  // so it must be usable again once a sample with nonzero weight arrives.
  test("zero_weight_before_other_samples_is_noop", [] {
    W a;
    a(weight(0), 1000);
    for (auto& p : A) a(weight(p.first), p.second);
    const Ref r = reference(A);
    NEAR(a.sum_of_weights(), r.w);
    NEAR(a.value(), r.mean);
    NEAR(a.variance(), r.var);
  });

  test("add_sums_weights_and_combines_mean", [] {
    W a = fill(A);
    a += fill(B);
    const Ref r = reference(concat(A, B));
    NEAR(a.sum_of_weights(), r.w);
    NEAR(a.sum_of_weights_squared(), r.w2);
    NEAR(a.value(), r.mean);
  });

  test("add_variance_equal_means", [] {
    const Data x{{1, 1}, {1, 3}}, y{{2, 0}, {2, 4}};
    W a = fill(x);
    a += fill(y);
    NEAR(a.variance(), reference(concat(x, y)).var);
  });

  // Merging must equal filling one accumulator with all samples, which requires
  // the spread between the two means to enter the variance.
  test("add_variance_different_means", [] {
    W a = fill(A);
    a += fill(B);
    NEAR(a.variance(), reference(concat(A, B)).var);
  });

  test("add_variance_two_single_samples", [] {
    W a, b;
    a(0);
    b(2);
    a += b;
    NEAR(a.value(), 1);
    NEAR(a.variance(), 2); // sample variance of {0, 2}
  });

  test("add_empty", [] {
    const Ref r = reference(A);
    W a = fill(A);
    a += W{};
    NEAR(a.sum_of_weights(), r.w);
    NEAR(a.value(), r.mean);
    NEAR(a.variance(), r.var);

    W b;
    b += fill(A);
    NEAR(b.sum_of_weights(), r.w);
    NEAR(b.sum_of_weights_squared(), r.w2);
    NEAR(b.value(), r.mean);
    NEAR(b.variance(), r.var);

    W c;
    c += W{};
    CHECK(c == W{}); // in particular no 0/0
  });

  test("add_self", [] {
    W a = fill(A);
    a += a;
    const Ref r = reference(concat(A, A));
    NEAR(a.sum_of_weights(), r.w);
    NEAR(a.sum_of_weights_squared(), r.w2);
    NEAR(a.value(), r.mean);
    NEAR(a.variance(), r.var);
  });

  test("add_leaves_rhs_and_returns_self", [] {
    W a = fill(A);
    const W b = fill(B);
    CHECK(&(a += b) == &a);
    CHECK(b == fill(B));
  });

  test("scale_acts_on_samples", [] {
    for (double s : {2.0, -3.0, 0.5, 0.0}) {
      W a = fill(B);
      CHECK(&(a *= s) == &a);
      Data d = B;
      for (auto& p : d) p.second *= s;
      const Ref r = reference(d);
      NEAR(a.sum_of_weights(), r.w);
      NEAR(a.sum_of_weights_squared(), r.w2);
      NEAR(a.value(), r.mean);
      NEAR(a.variance(), r.var);
    }
  });

  test("equality_compares_every_field", [] {
    const W a(4, 6, 2, 3);
    CHECK(a == W(4, 6, 2, 3));
    CHECK(!(a != W(4, 6, 2, 3)));
    // Chosen so that only the named field differs; the constructor derives the
    // fourth field as variance * (wsum - wsum2 / wsum).
    const W zero_var(4, 6, 2, 0);
    CHECK(zero_var != W(5, 6, 2, 0)); // sum of weights
    CHECK(zero_var != W(4, 7, 2, 0)); // sum of weights squared
    CHECK(zero_var != W(4, 6, 1, 0)); // mean
    CHECK(zero_var != a);             // deltas
    CHECK(!(zero_var == a));
  });

  test("copy_is_independent", [] {
    const W a = fill(A);
    W b = a;
    CHECK(a == b);
    b(weight(2), 9);
    CHECK(a != b);
    CHECK(a == fill(A));
    b = a;
    CHECK(a == b);
  });

  test("float_value_type", [] {
    WF a;
    a(weight(0.5f), 1);
    a(weight(1.0f), 2);
    a(weight(2.5f), 3);
    NEAR_TOL(a.value(), 2.5, 1e-6);
    NEAR_TOL(a.variance(), 16. / 17, 1e-6);
  });

  test("type_traits", [] {
    CHECK((std::is_same<W::value_type, double>::value));
    CHECK((std::is_same<W::const_reference, const double&>::value));
    CHECK((std::is_same<std::common_type_t<WF, W>, W>::value));
    CHECK((std::is_same<std::common_type_t<WF, WF>, WF>::value));
  });

  test("serialize_round_trip", [] {
    W a = fill(A);
    Saver s;
    a.serialize(s, 0);
    CHECK(s.data.size() == 4);
    CHECK(s.data.at("sum_of_weights") == a.sum_of_weights());
    CHECK(s.data.at("sum_of_weights_squared") == a.sum_of_weights_squared());
    CHECK(s.data.at("weighted_mean") == a.value());
    CHECK(s.data.count("sum_of_weighted_deltas_squared") == 1);
    W b;
    Loader l{s.data};
    b.serialize(l, 0);
    CHECK(a == b);
  });

  test("stream_output", [] {
    const W a = fill({{1, 1}, {1, 3}}); // W=2, mean=2, variance=2
    const std::string want = "weighted_mean(2, 2, 2)";
    std::ostringstream plain, right, left;
    plain << a;
    right << std::setw(25) << a;
    left << std::left << std::setw(25) << a;
    CHECK(plain.str() == want);
    CHECK(right.str() == "   " + want);
    CHECK(left.str() == want + "   ");
  });

  test("used_by_weighted_profile", [] {
    auto h = bh::make_weighted_profile(bh::axis::integer<>(0, 2));
    for (auto& p : A) h(0, weight(p.first), bh::sample(p.second));
    for (auto& p : B) h(1, weight(p.first), bh::sample(p.second));
    CHECK(h.at(0) == fill(A));
    CHECK(h.at(1) == fill(B));
  });

#ifdef TEST_CONVERSION
  test("implicit_conversion_from_other_value_type", [] {
    WF f;
    f(weight(1), 1);
    f(weight(1), 3);
    const W d = f;
    CHECK(d.sum_of_weights() == 2);
    CHECK(d.sum_of_weights_squared() == 2);
    CHECK(d.value() == 2);
    CHECK(d.variance() == 2);
  });
#endif

  return failures ? 1 : 0;
}
