// Tests for boost::histogram::accumulators::weighted_mean.
//
//   g++ -std=c++17 -I/venv/include test_agent.cpp -o test_agent && ./test_agent
//
// Expected values follow the documented contract, not the current behaviour, so
// a FAIL points at a defect in the library.
//
// The converting constructor weighted_mean<T>(weighted_mean<U>) is a hard compile
// error in this Boost version (it reads private members of another
// specialization). That cannot be detected with SFINAE, so its test is only built
// with -DTEST_CONVERTING_CONSTRUCTOR.

#include <boost/histogram/accumulators/ostream.hpp>
#include <boost/histogram/accumulators/weighted_mean.hpp>
#include <boost/histogram/weight.hpp>

#include <algorithm>
#include <cmath>
#include <exception>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

using boost::histogram::weight;
using WM = boost::histogram::accumulators::weighted_mean<double>;
using WMF = boost::histogram::accumulators::weighted_mean<float>;

namespace {

int failures = 0;

template <class F>
void test(const char* name, F f) {
  std::string error;
  try {
    f();
  } catch (const std::exception& e) {
    error = e.what();
    if (error.empty()) error = "exception";
  }
  std::cout << (error.empty() ? "PASS " : "FAIL ") << name << std::endl;
  if (!error.empty()) {
    ++failures;
    std::cerr << "  " << error << std::endl; // details go to stderr
  }
}

void check(bool ok, const std::string& what) {
  if (!ok) throw std::runtime_error(what);
}

// Relative tolerance, absolute for |expected| < 1. NaN never compares as near.
void near(double actual, double expected, const std::string& what, double tol = 1e-12) {
  if (std::abs(actual - expected) <= tol * std::max(1.0, std::abs(expected))) return;
  std::ostringstream os;
  os << std::setprecision(17) << what << ": got " << actual << ", expected " << expected;
  throw std::runtime_error(os.str());
}

struct Sample {
  double w, x;
};
using Samples = std::vector<Sample>;

WM fill(const Samples& v) {
  WM a;
  for (const auto& s : v) a(weight(s.w), s.x);
  return a;
}

// Compare with the textbook two-pass computation.
void check_against(const WM& a, const Samples& v, double tol = 1e-12) {
  double w = 0, w2 = 0, wx = 0, d2 = 0;
  for (const auto& s : v) {
    w += s.w;
    w2 += s.w * s.w;
    wx += s.w * s.x;
  }
  const double mean = wx / w;
  for (const auto& s : v) d2 += s.w * (s.x - mean) * (s.x - mean);
  near(a.sum_of_weights(), w, "sum_of_weights", tol);
  near(a.sum_of_weights_squared(), w2, "sum_of_weights_squared", tol);
  near(a.value(), mean, "value", tol);
  near(a.variance(), d2 / (w - w2 / w), "variance", tol);
}

template <class T>
std::string str(const T& t) {
  std::ostringstream os;
  os << t;
  return os.str();
}

// Minimal archives, so that serialize() is testable without Boost.Serialization.
struct Saver {
  std::vector<std::pair<std::string, double>> data;
  template <class T>
  Saver& operator&(const boost::nvp<T>& p) {
    data.emplace_back(p.name(), p.value());
    return *this;
  }
};
struct Loader {
  std::vector<std::pair<std::string, double>> data;
  std::size_t pos = 0;
  template <class T>
  Loader& operator&(const boost::nvp<T>& p) {
    check(pos < data.size() && data[pos].first == p.name(), "archive layout mismatch");
    p.value() = data[pos++].second;
    return *this;
  }
};

const Samples A = {{0.5, 1}, {1.0, 2}, {0.5, 3}};
const Samples B = {{2.0, 10}, {1.5, 14}, {0.25, -3}};

Samples concat(Samples a, const Samples& b) {
  a.insert(a.end(), b.begin(), b.end());
  return a;
}

} // namespace

int main() {
  // --- types and construction
  test("types", [] {
    static_assert(std::is_same<WM::value_type, double>::value, "");
    static_assert(std::is_same<WM::const_reference, const double&>::value, "");
    static_assert(std::is_same<std::common_type_t<WM, WMF>, WM>::value, "");
    static_assert(std::is_same<std::common_type_t<WMF, WMF>, WMF>::value, "");
  });
  test("default_constructed_is_zero", [] {
    WM a;
    check(a.sum_of_weights() == 0, "sum_of_weights");
    check(a.sum_of_weights_squared() == 0, "sum_of_weights_squared");
    check(a.value() == 0, "value");
    check(a == WM{}, "equality");
  });
  test("construct_from_values", [] {
    const WM a(4, 6, 2.5, 3);
    near(a.sum_of_weights(), 4, "sum_of_weights");
    near(a.sum_of_weights_squared(), 6, "sum_of_weights_squared");
    near(a.value(), 2.5, "value");
    near(a.variance(), 3, "variance");
  });
  test("constructed_accumulator_can_continue_filling", [] {
    const WM a = fill(A);
    WM b(a.sum_of_weights(), a.sum_of_weights_squared(), a.value(), a.variance());
    for (const auto& s : B) b(weight(s.w), s.x);
    check_against(b, concat(A, B));
  });
  test("copy_is_independent", [] {
    const WM a = fill(A);
    WM b = a;
    check(a == b, "copy equal");
    b(1);
    check(a != b, "copy changed");
    check(a == fill(A), "original unchanged");
  });

  // --- filling
  test("unweighted_samples", [] {
    WM a;
    for (double x : {4., 7., 13., 16.}) a(x);
    near(a.sum_of_weights(), 4, "sum_of_weights");
    near(a.sum_of_weights_squared(), 4, "sum_of_weights_squared");
    near(a.value(), 10, "value");
    near(a.variance(), 30, "variance"); // 90 / (4 - 1)
  });
  test("weighted_samples_known_values", [] {
    const WM a = fill(A);
    near(a.sum_of_weights(), 2, "sum_of_weights");
    near(a.sum_of_weights_squared(), 1.5, "sum_of_weights_squared");
    near(a.value(), 2, "value");
    near(a.variance(), 0.8, "variance"); // 1 / (2 - 1.5 / 2)
  });
  test("weighted_samples_match_two_pass_computation", [] {
    Samples v;
    for (int i = 0; i < 1000; ++i)
      v.push_back({0.1 + (i * 37 % 101) / 10.0, std::sin(i) * 50 + 3});
    check_against(fill(v), v, 1e-10);
  });
  test("single_sample", [] {
    const WM a = fill({{2, 5}});
    near(a.sum_of_weights(), 2, "sum_of_weights");
    near(a.sum_of_weights_squared(), 4, "sum_of_weights_squared");
    near(a.value(), 5, "value");
  });
  test("identical_samples_have_zero_variance", [] {
    const WM a = fill({{1, 3}, {2, 3}, {0.5, 3}});
    near(a.value(), 3, "value");
    near(a.variance(), 0, "variance");
  });
  test("unit_weight_equals_no_weight", [] {
    WM a, b;
    for (double x : {1., 5., -2.}) {
      a(x);
      b(weight(1), x); // integer weight converts
    }
    check(a == b, "equal");
  });
  test("lvalue_weight", [] {
    WM a;
    const double w = 0.5;
    int n = 2;
    a(weight(w), 1);
    a(weight(n), 4);
    check(a == fill({{0.5, 1}, {2, 4}}), "equal");
  });
  test("common_weight_factor_keeps_mean_and_variance", [] {
    Samples v = B;
    for (auto& s : v) s.w *= 1000;
    const WM a = fill(B), b = fill(v);
    near(b.value(), a.value(), "value");
    near(b.variance(), a.variance(), "variance");
  });
  test("negative_weight", [] {
    const Samples v = {{2, 1}, {-1, 4}};
    const WM a = fill(v);
    near(a.value(), -2, "value");
    near(a.variance(), 4.5, "variance");
    check_against(a, v);
  });
  test("zero_weight_after_other_samples_is_ignored", [] {
    WM a = fill(A);
    a(weight(0), 1e6);
    check(a == fill(A), "unchanged");
  });
  // Only results with sum_of_weights() == 0 are documented as undefined; here the
  // final sum of weights is 2.
  test("zero_weight_as_first_sample_is_ignored", [] {
    check_against(fill({{0, 5}, {0.5, 1}, {1, 2}, {0.5, 3}}), A);
  });
  test("stable_with_large_offset", [] {
    WM a;
    for (double x : {4., 7., 13., 16.}) a(1e9 + x);
    near(a.value(), 1e9 + 10, "value", 1e-15);
    near(a.variance(), 30, "variance", 1e-6);
  });
  test("float_value_type", [] {
    WMF a;
    for (const auto& s : A) a(weight(s.w), static_cast<float>(s.x));
    near(a.value(), 2, "value", 1e-6);
    near(a.variance(), 0.8, "variance", 1e-6);
  });

  // --- merging: must be the same as filling one accumulator with all samples
  test("add_sums_weights_and_mean", [] {
    WM a = fill(A);
    const WM b = fill(B);
    check(&(a += b) == &a, "returns *this");
    const WM all = fill(concat(A, B));
    near(a.sum_of_weights(), all.sum_of_weights(), "sum_of_weights");
    near(a.sum_of_weights_squared(), all.sum_of_weights_squared(), "sum of squares");
    near(a.value(), all.value(), "value");
    check(b == fill(B), "rhs unchanged");
  });
  test("add_variance_equal_means", [] {
    const Samples c = {{1, 0}, {1, 4}}; // mean 2, like A
    WM a = fill(A);
    a += fill(c);
    check_against(a, concat(A, c));
  });
  test("add_variance_different_means", [] {
    WM a = fill(A);
    a += fill(B);
    check_against(a, concat(A, B));
  });
  test("add_variance_of_single_samples", [] {
    WM a = fill({{1, 0}});
    a += fill({{1, 2}});
    near(a.value(), 1, "value");
    near(a.variance(), 2, "variance");
  });
  test("add_empty_to_filled", [] {
    WM a = fill(A);
    a += WM{};
    check(a == fill(A), "unchanged");
  });
  test("add_filled_to_empty", [] {
    WM a;
    a += fill(A);
    check(a == fill(A), "equal to rhs");
  });
  test("add_empty_to_empty", [] {
    WM a;
    a += WM{};
    check(a == WM{}, "still empty");
  });
  test("add_to_self", [] {
    WM a = fill(A);
    a += a;
    check_against(a, concat(A, A));
  });

  // --- scaling
  test("scale_acts_on_samples", [] {
    for (double f : {3., -2., 0.5, 0.}) {
      WM a = fill(B);
      check(&(a *= f) == &a, "returns *this");
      Samples v = B;
      for (auto& s : v) s.x *= f;
      check_against(a, v);
    }
  });

  // --- comparison
  test("equality_compares_every_field", [] {
    const WM a(4, 6, 2, 3);
    check(a == WM(4, 6, 2, 3) && !(a != WM(4, 6, 2, 3)), "equal");
    // variance 0 isolates the first three fields
    const WM z(4, 6, 2, 0);
    for (const WM& b : {WM(5, 6, 2, 0), WM(4, 7, 2, 0), WM(4, 6, 1, 0), WM(4, 6, 2, 1)})
      check(z != b && !(z == b), "different: " + str(b));
  });

  // --- serialization and streaming
  test("serialize_round_trip", [] {
    WM a = fill(B);
    Saver s;
    a.serialize(s, 0);
    check(s.data.size() == 4, "number of fields");
    check(s.data[0].first == "sum_of_weights", "name 0");
    check(s.data[1].first == "sum_of_weights_squared", "name 1");
    check(s.data[2].first == "weighted_mean", "name 2");
    check(s.data[3].first == "sum_of_weighted_deltas_squared", "name 3");
    Loader l{s.data};
    WM b;
    b.serialize(l, 0);
    check(a == b, "equal after loading");
  });
  test("ostream", [] {
    const WM a = fill(A);
    const std::string s = "weighted_mean(2, 2, 0.8)";
    check(str(a) == s, "plain: " + str(a));
    std::ostringstream l, r;
    l << std::left << std::setw(28) << a << '|';
    r << std::right << std::setw(28) << a << '|';
    check(l.str() == s + "    |", "left: " + l.str());
    check(r.str() == "    " + s + "|", "right: " + r.str());
  });

#ifdef TEST_CONVERTING_CONSTRUCTOR
  test("converting_constructor", [] {
    const WMF f(4, 6, 2, 3);
    const WM d = f;
    check(d == WM(4, 6, 2, 3), "equal");
  });
#endif

  return failures ? 1 : 0;
}
