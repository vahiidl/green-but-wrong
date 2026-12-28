// Prepend the case's setup lines and compile with -DRULE=N, alphabetically from 1.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>

std::mt19937_64 g(8149);
double u(double a, double b) { return std::uniform_real_distribution<double>(a,b)(g); }
using Pair = std::pair<double,double>;
Pair draw() {
#if RULE == 1
    std::vector<double> x;
    int n = 1+g()%100;
    double scale = std::pow(10.,u(-300,300));
    for (int j=0; j<=n; ++j) x.push_back(scale*u(-1,1));
    std::sort(x.begin(),x.end());
    double i = g()%2 ? u(0,n) : std::nextafter(double(g()%n+1),0.);
    return {Circular(x).value(i), axis::variable<double>(x).value(i)};
#elif RULE == 2
    std::vector<double> a(1+g()%1000), b(1+g()%1000);
    double s = std::pow(10.,u(-97,-1));
    double m = g()%2 ? 0 : 490;
    for (auto& x : a) x = (m+u(-2,0))*s;
    for (auto& x : b) x = (m+u(0,2))*s;
    auto ref = together(a,b).variance();
    if ((m+2)*s > 1000*std::sqrt(ref)) return draw();
    return {merged(a,b).variance(),ref};
#elif RULE == 3
    int a = g()%2147483644, b = a+1+g()%(2147483647-a);
    int x = g()%2 ? int(g()%2147483648ULL) : (g()%2 ? b : a-1);
    if (x<0) x=0;
    return {double(integer<unsigned>(a,b).index(x)),double(integer<int>(a,b).index(x))};
#elif RULE == 4
    int n = g()%1000000;
    double p = g()%2 ? u(0,1) : double(g()%3)/2;
    return {std::min(mass(binomial(n,p)),.5),.5};
#elif RULE == 5
    double s = std::pow(10.,u(-300,300));
    double x = s*(g()%5 ? u(0,std::min(700.,std::log(1e300/s))) : 0);
    return {pdf(gamma_distribution<double>(1,s),x),pdf(exponential_distribution<double>(1/s),x)};
#elif RULE == 6
    int n = 4+g()%997, k = 1+g()%(n-1);
    if (g()%2) k = std::round(n*(.5+(g()%2 ? 1 : -1)*std::sqrt(3.)/6));
    return {kurtosis_excess(hypergeometric_distribution<double>(k,1,n)),
            kurtosis_excess(bernoulli_distribution<double>(double(k)/n))};
#elif RULE == 7
    double a = std::pow(10.,u(-60,60)), b = std::pow(10.,u(-60,60));
    return {kurtosis(IG(a,b)),kurtosis_excess(IG(a,b))+3};
#elif RULE == 8
    std::vector<double> a(1+g()%100);
    double s = a.size()%2 ? std::ldexp(1.,int(g()%1900)-950) : 1;
    double shift = s*(double(g()%(1ULL<<49))-(1LL<<48));
    for (auto& x : a) x = s*(double(g()%(1ULL<<50))-(1LL<<49));
    return {mad(a,shift),mad(a,0)};
#endif
}
int main(int argc, char** argv) {
    using namespace std::chrono;
    auto end = steady_clock::now()+seconds(std::atoi(argv[1]));
    double tol = std::atof(argv[2]), worst=0;
    long long n=0, bad=0, errors=0;
    while (n<10000 || steady_clock::now()<end) {
        try {
            auto [a,b] = draw();
            if (!std::isfinite(a) || !std::isfinite(b)) { ++errors; continue; }
            ++n;
            double gap = std::abs(a-b);
            bad += gap>tol*std::abs(b);
            worst = std::max(worst,tol && b ? gap/std::abs(b) : gap);
        } catch (const std::exception& e) {
            if (!errors++) std::cerr << e.what() << '\n';
        }
    }
    std::cout << RULE << " " << n << " " << bad << " " << errors << " " << worst << '\n';
    return bad != 0 || errors != 0;
}
