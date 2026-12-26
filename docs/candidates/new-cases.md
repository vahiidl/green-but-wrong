# Replayed candidates

## MDAnalysis speed

[Report](https://github.com/MDAnalysis/mdanalysis/issues/5051) · [Fix](https://github.com/MDAnalysis/mdanalysis/pull/5053) · [LGPL 2.1 or later](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/package/MDAnalysis/units.py#L8)

The factor was already inverted in 0.16.0 (10 April 2017), under the name
`Angstrom/fs`. That is the first published release found with it. 0.15.0 did
not know the unit. [One change](https://github.com/MDAnalysis/mdanalysis/commit/1f082ec7641172bf40ff160e32e449aef7adb2ab),
first released in 2.1.0 (8 March 2022), added the short name `A/fs` and the
speed test that expects 0.001. It did not introduce the factor. 2.10.0
(17 October 2025) repaired it. The unit module of 0.15.0 and 0.16.0 was run
alone, and 2.0.0, 2.1.0, 2.9.0 and 2.10.0 were installed and run. The study
suggested building the repaired revision. The replay uses 2.9.0 and 2.10.0,
the releases next to the fix.

At 1 Å/fs a particle travels 1000 Å in a picosecond. Version 2.9.0 gave
0.001 Å/ps. Version 2.10.0 gave 1000 Å/ps. Converting each result back
gave 1 Å/fs. The round trip hides the error because the reverse conversion
uses the reciprocal of the same factor. The speeds per millisecond and per
microsecond were inverted too and also came back, the first to within one
floating-point step.

**Accepted.** The [old input and expected value](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/testsuite/MDAnalysisTests/utils/test_units.py#L139-L144)
go to an [approximate equality check](https://github.com/MDAnalysis/mdanalysis/blob/51b8271d254ec5ce43e0daf8c33952147f2b2d3c/testsuite/MDAnalysisTests/utils/test_units.py#L77-L81).
All seven speed cases passed on 2.9.0. The old femtosecond row alone passed
on 2.9.0 and failed on 2.10.0. Changing just its expected value from 1e-3 to
1e3 reversed those verdicts. Selecting that row isolates it from the old
millisecond and microsecond expectations, which also changed in the fix.

Run the standalone commands in the test header with only that file present.
They failed before and passed after. The random run had 0 failures in
10,000 pairs on 2.10.0, with exact equality. All numerical claims reproduced.

```sh
./replay mdanalysis-speed
old=.replay/envs/mdanalysis-buggy
cp "$old"/lib/python*/site-packages/MDAnalysisTests/utils/test_units.py test_units.py
sed '139s/1e-3/1e3/' test_units.py > test_changed.py
for e in buggy fixed; do
    p=.replay/envs/mdanalysis-$e/bin/python
    "$p" -c 'from MDAnalysis import units; x=units.convert(1,"A/fs","A/ps"); print(x,units.convert(x,"A/ps","A/fs"))'
    "$p" -m pytest -q test_units.py::TestConversion::test_speed -k fs
    "$p" -m pytest -q test_changed.py::TestConversion::test_speed -k fs
done
.replay/envs/mdanalysis-fixed/bin/python random/mdanalysis-speed.py 20261226 written
```

## pvlib sunrise

[Report](https://github.com/pvlib/pvlib-python/issues/2238) · [Fix](https://github.com/pvlib/pvlib-python/pull/2820) · [BSD 3-Clause](https://github.com/pvlib/pvlib-python/blob/8cc4e838298734b46067e40f00bc24ddb653e5ec/LICENSE)

The study cited 0.11.1. The adjacent stable releases around the fix are
0.15.2 and 0.16.0. The rule checks only the local day. At 40° N, 80° W
there is a sunrise every day. At 19:00 UTC−05, adding five hours advances
the UTC date. It cannot change which local sunrise was requested.
The [fix](https://github.com/pvlib/pvlib-python/blob/cba326c859b1448731d520da999123769fc5ed78/pvlib/solarposition.py#L451-L464)
takes the local date first.

For 1 January 2000, 18:00 and 19:00 local, the study's rounded readings
reproduced. Version 0.15.2 gave 1 January 07:41:51 and 2 January 07:41:58.
Version 0.16.0 gave 1 January 07:41:51 twice. These are observations.
Only the date is an independent answer.

**Accepted.** The [old assertion](https://github.com/pvlib/pvlib-python/blob/8cc4e838298734b46067e40f00bc24ddb653e5ec/tests/test_solarposition.py#L895-L908)
compared results for microsecond and nanosecond inputs. Both test zones
passed on both releases. On 1 January 2019 in US/Eastern, both formats
gave the next day's sunrise for the last five hours on 0.15.2. One extra
assertion comparing sunrise dates with input dates failed for US/Eastern
only on 0.15.2. Both zones passed on 0.16.0.

Run the standalone commands in the header with just the test file present.
They failed before and passed after. The grid broke for 12 of 24 inputs
before and none after. The repaired random run had 0 failures for each
of 5,000 microsecond and 5,000 nanosecond inputs.

```sh
./replay pvlib-sunrise
git clone --branch v0.15.2 --depth 1 https://github.com/pvlib/pvlib-python.git pv-src
mkdir tests
cp pv-src/tests/{__init__,conftest,test_solarposition}.py tests/
sed '908a\    assert (rst_ns.sunrise.dt.date == index_ns.date).all()' tests/test_solarposition.py > tests/test_changed.py
for e in buggy fixed; do
    for t in solarposition changed; do
        .replay/envs/pvlib-$e/bin/python -m pytest -q tests/test_$t.py::test_rise_set_transit_spa_microsecond_index
    done
done
.replay/envs/pvlib-fixed/bin/python random/pvlib-sunrise.py 20261226 written
```

## GeoCAT-comp vapour pressure slope

[Report](https://github.com/NCAR/geocat-comp/issues/879) · [Fix](https://github.com/NCAR/geocat-comp/pull/880) · [Apache 2.0](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/LICENSE)

Use the parent 59122e9 and fix f862408. The repaired release was missing
from PyPI when checked. Both commands in the standalone file pin full commits.

[FAO 56 equation 11](https://www.fao.org/4/x0490e/x0490e0g.gif) gives
pressure as a function of temperature in °C. Differentiating its exponent
gives 17.27 × 237.3 / (T + 237.3)². This checks the slope without taking
the disputed coefficient from either implementation.
[Equation 13](https://www.fao.org/4/x0490e/x0490e0i.gif) rounds the product
4098.171 to 4098. The relative difference is 0.00417%. Allow 0.005%.
The old 4096 misses by 0.053%. At 68 °F the derivative is 0.144746228
kPa/°C. Equation 13 gives 0.144740188 and the old formula gives 0.144669549.

### Stored array

The [old fixture](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L606-L618)
documents output from an [NCL script](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/ncl_tests/test_satvpr_slope_fao56.ncl).
[NCL source](https://github.com/NCAR/ncl/blob/06f54867f64067d5e0815feb5aa747b3ffee4422/ni/src/examples/gsun/crop.ncl#L455-L463)
uses 4096. The [release note](https://github.com/NCAR/geocat-comp/blob/f86240808af0210273358f1aca0b0ff4f7091fd7/docs/release-notes.rst#L34-L36)
says “inherited from NCL”. The version used to generate the file is unknown.

**Accepted.** The [old NumPy assertion](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L620-L623)
compares 1 through 100 °F with the stored file. The first 32 entries are
missing. At 68 °F the file gives 0.144669592. Multiplying the stored
expectation by 4098/4096 changes only the coefficient and preserves the
missing entries. This edit tests the fixture separately from the derivative rule.

On the parent all 68 finite results matched the file. The largest absolute
gap was 1.14e-7. On the fix none matched. The smallest gap was 2.25e-5.
The unmodified array test passed before and failed after. Scaling the
expectation as above reversed both verdicts.

### Single value

The [old scalar assertion](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L625-L628)
expects 0.142793 at 67.55 °F (19.75 °C). Equation 13 gives 0.142792678,
which rounds to that value. A tolerance of 0.000001 kPa/°C allows one unit
in the last decimal place, with zero relative allowance.

**Accepted.** At the old absolute allowance of 0.005 both 0.142722989
before and 0.142792678 after passed. Tightening only the tolerance as
above gave a failure before and a pass after.

### Commands

Both old tests come from the parent. Run the standalone header commands
with only the standalone file present. They failed before and passed after.
The audited array and scalar values reproduced. The random run had 0
failures in 10,000 pairs on the fix.

```sh
./replay geocat-vapor-slope
git clone --no-checkout https://github.com/NCAR/geocat-comp.git geo-src
git -C geo-src archive 59122e919e1f02db0ee7be24e06f3e506cfe8624 test/test_meteorology.py test/data/satvpr_slope_fao56_output.nc | tar -x
sed -e '622s|, ncl_gt,|, ncl_gt * (4098 / 4096),|' -e '628s/atol=0.005/atol=1e-6, rtol=0/' test/test_meteorology.py > test/test_adjusted.py
for e in buggy fixed; do
    for t in meteorology adjusted; do
        .replay/envs/geocat-$e/bin/python -m pytest -q test/test_$t.py::Test_saturation_vapor_pressure_slope -k 'numpy_input or float_input'
    done
done
.replay/envs/geocat-fixed/bin/python random/geocat-vapor-slope.py 20261226 written
```

## Distributions.jl 1727

[Report](https://github.com/JuliaStats/Distributions.jl/issues/1726) ·
[Fix](https://github.com/JuliaStats/Distributions.jl/pull/1727) ·
[MIT](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/LICENSE.md#L1)

Julia 1.9.4, Distributions 0.25.95 and 0.25.96. Run
`./replay distributions-truncated-quantile` or the two commands in
`cases/distributions-truncated-quantile.jl`. All three standalone inputs
gave infinity before and 1 after. The reported normal has positive density
all the way to 1, so no smaller value can include all the probability.

**Accepted.** The [old assertion](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/test/truncate.jl#L94)
compared the integer and Float32 calls. The old driver used bounds 3 and 5.
For its own [NormalCanon(-1.0, 2.5) fixture](https://github.com/JuliaStats/Distributions.jl/blob/fd58ce19ba18e15cd0c766893c2928e91ad61ad6/test/ref/continuous_test.ref.json#L4081)
both calls gave positive infinity on 0.25.95. The test passed. Change
only the second call on line 94 to `maximum(d)` and run the Normal
selection below. Infinity versus 5 was the sole failure in 321 checks.
All 321 passed on 0.25.96.

With the reported distribution both calls gave positive infinity and the
assertion passed. Replacing just the second call with `maximum(d)` failed
on 0.25.95 and passed on 0.25.96.

To repeat the 321 passing checks, use the v0.25.95 checkout and a Julia
environment with Distributions 0.25.95, JSON 0.21.4, ForwardDiff 0.10.39,
FiniteDifferences 0.12.35 and StatsFuns 1.4.0. For the single assertion
run the second command with each release in turn, keeping the old test file.

```sh
julia --project=@trial -e 'using Test, Random; Random.seed!(345679); include("test/testutils.jl"); @testset "truncate" begin include("test/truncate.jl") end' Normal
julia --project=@trial -e 'using Distributions, Test; d=truncated(Normal(0.1,0.01),0,1); line=readlines("test/truncate.jl")[94]; include_string(Main,line); include_string(Main,replace(line,"quantile(d, Float32(1.0))"=>"maximum(d)"))'
```

The first release where we reproduced this was
[0.1.3](https://github.com/JuliaStats/Distributions.jl/tree/164c8437034bead41829f4b2ebc6f010876505ed).
On Julia 0.3.1, `TruncatedNormal(Normal(0.1,0.01),0,1)` gave infinity
for both probability types. [0.1.2](https://github.com/JuliaStats/Distributions.jl/tree/9c2eb72f9ff8e29df90379a07da95f8a9b3afac7)
had no such constructor. We used Stats 0.2.0, StatsBase 0.4.0 and
Reexport 0.0.3, exported Base.Cholesky and linked the bundled Rmath
as libRmath. Julia warned that OpenBLAS could not load. The scalar
quantile calls ran.

The fix clips values outside the interval. It can leave a quantile just
inside it. With means 0.1 to 0.9 and deviations 0.01 to 0.2, 1,493 of
10,000 missed 1 by more than 1e-12 on 0.25.96. For example, mean 0.8
and deviation 0.03 gave 0.9999999819348062. With both limits at least
nine deviations away the normal CDF rounds to 1 at the upper end and
the omitted lower tail is too small to affect that sum. Both corrected
runs had zero failures in 10,000 with no allowance.

```sh
cd .replay/envs/distributions-after
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261226 written
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261226 corrected
julia --project=. ../../../random/distributions-truncated-quantile.jl 20261227 corrected
```

## Scanpy 2589

[Report and fix](https://github.com/scverse/scanpy/pull/2589) ·
[BSD-3-Clause](https://github.com/scverse/scanpy/blob/ed3b277b2f498e3cab04c9416aaddf97eec8c3e2/LICENSE#L1-L18)

Scanpy fitted the scores correctly. When asked for C, B, A it put A's
scores and top features under C's name and C's under A's. This also
happened with ordinary `method="logreg"` settings. In the old synthetic
fixture, reversing the request changed group 0's top feature from 1
(score 0.60568) to 0 (0.66803), the result for group 2. On 1.9.4 group
0 kept feature 1 and its score in both orders.

The review first reproduced the swap in [1.0](https://pypi.org/project/scanpy/1.0/)
(29 March 2018), with newer dependencies. Version 0.4.4 rejected logistic
regression. [1.9.4](https://pypi.org/project/scanpy/1.9.4/) (24 August 2023)
fixed the swap.

Run `./replay scanpy-group-scores` with Python 3.11. The adjacent releases
1.9.3 and 1.9.4 use scikit-learn 1.3.0 here. The study's counts 2, 4, 8
gave −1.38629454 then +1.38629454 for C minus A. The target is ln(8/2).
The old release missed 40 of 81 comparisons. The new one missed none.
The two commands in `cases/scanpy-group-scores.py` use the same release
cutoff as the dependency lists.

**Never tried.** The [old test](https://github.com/scverse/scanpy/blob/ed3b277b2f498e3cab04c9416aaddf97eec8c3e2/scanpy/tests/test_rank_genes_groups_logreg.py#L21-L26)
renamed the groups in place and checked feature names. It never requested
a different order or inspected the numeric scores. All three tests passed
on both releases with the old file. On line 24 add
`groups=['Two','One','Zero']` and reverse both expected tuples on lines
25 and 26. The logistic regression test then got top features 1, 3, 0
instead of 0, 3, 1 on 1.9.3 and passed on 1.9.4.

Run in an empty directory with the corresponding replay Python on PATH.
The old fixture generates synthetic blobs locally.

```sh
curl -fsSLo test_rank.py https://raw.githubusercontent.com/scverse/scanpy/ed3b277b2f498e3cab04c9416aaddf97eec8c3e2/scanpy/tests/test_rank_genes_groups_logreg.py
python -m pytest -q test_rank.py
# Apply the three edits above.
python -m pytest -q 'test_rank.py::test_rank_genes_groups_with_renamed_categories[logreg]'
```

From the repository root, run
`.replay/envs/scanpy-1.9.4/bin/python random/scanpy-group-scores.py 20261226 written`.
There were zero failures in 10,000 fits with shuffled rows. Tied counts
gave exactly zero. The largest absolute gap was 0.000012.

## performance 804

[Report](https://github.com/easystats/performance/issues/803) ·
[Fix](https://github.com/easystats/performance/pull/804) ·
[GPL-3](https://github.com/cran/performance/blob/538ce30636a5b2377510782fdff9d364448ca449/DESCRIPTION#L70)

Run `./replay performance-nagelkerke`. The two commands in
`cases/performance-nagelkerke.R` also work with R 4.1.3 and MASS 7.3-56.
Both runs use insight 1.2.0, datawizard 1.0.2 and bayestestR 0.15.3.
The first CRAN release, [0.1.0](https://github.com/cran/performance/tree/dc746110d07773e1ae852fbc32a76a136a01cf86),
and 0.13.0 both returned 0.9. Version 0.14.0 returned 0. To check the
first release use the same standalone command with argument `0.1.0`.

The study's ordinal example reproduced. Each observed predictor has a
third of its rows in each category. The best common distribution already
attains the maximum in each group. Both log likelihoods should be
−6 ln(3), giving zero improvement. Restoring six omitted rows in the
baseline alone doubles its deviance and gives (1 − 1/9)/(1 − 1/81) = 0.9.
The report's unseeded multinomial decimals were not tested.

**Never tried.** The [old ordinal test](https://github.com/easystats/performance/blob/e937846d83dab997191da9c7c6fdc7b38a028f92/tests/testthat/test-r2_nagelkerke.R#L9-L18)
used complete data. All three expectations passed on both releases.
Change only the data argument on line 15 to
`rbind(housing, transform(housing, Infl = NA))`. The new rows must drop
out of both fits. On 0.13.0 the old expectation of 0.1084083 then failed
at about 0.909. It passed on 0.14.0. Assigning the extra rows to a local
variable named housing instead did not expose the error. The old update
could still find the original data by name.

Use the 0.13.0 file with each installed release, then repeat after the edit.

```sh
Rscript --vanilla -e 'library(testthat); library(performance); test_file("test-r2_nagelkerke.R", package="performance", reporter="summary", stop_on_failure=TRUE)'
```

The test file gave the same verdicts with R 4.1.3, testthat 3.0.1 and
withr 2.4.1, and with R 4.5.0, testthat 3.2.3 and withr 3.0.2. Running
the file with plain `source` missed the package's testthat edition and
produced an unrelated attribute mismatch in the first test.

Ordinary data with one missing value is enough. In the `survey` data of
MASS, one student has no writing hand span. The model of exercise on hand
span used 236 rows and the 0.13.0 baseline 237, without a warning. The
score was 0.01638 in 0.13.0 and 0.00766 in 0.14.0. Run this in each
installed release.

```sh
Rscript --vanilla -e 'options(warn=2); s <- MASS::survey; s$Exer <- ordered(s$Exer, levels=c("None","Some","Freq")); print(performance::r2_nagelkerke(MASS::polr(Exer ~ Wr.Hnd, s)))'
```

Initially each observed group had one to ten triples. On 0.14.0, 18 of
1,000 fits missed exact zero by 2.5e-16. The first failures had nine
retained triples. The exact check now stops at eight triples in total
to avoid rounding differences in larger sums. Each corrected run gave
zero failures in 1,000. Run from the repository root with R 4.1.3.

```sh
export R_LIBS=.replay/envs/performance-0.14.0/library
Rscript --vanilla random/performance-nagelkerke.R 20261226 written
Rscript --vanilla random/performance-nagelkerke.R 20261226 corrected
Rscript --vanilla random/performance-nagelkerke.R 20261227 corrected
```

## Stan Math 189

[Report](https://github.com/stan-dev/math/issues/161) ·
[Fix](https://github.com/stan-dev/math/pull/189) ·
[BSD-3-Clause](https://github.com/stan-dev/math/blob/81dfdb6df64ebfeb730c9a057f567de33e32adf7/licenses/stan-math-library-license.txt#L1-L10)

Run `./replay stan-log-falling-factorial` or the two commands in
`cases/stan-log-falling-factorial.cpp`. Stan Math 2.9.0 with Boost 1.58
gave 1.38629436 and 2.10.0 with Boost 1.60 gave 3.17805383. The old
formula divided 4! by 3! instead of (4 − 3)!. Three descending factors
give 4 × 3 × 2 = 24. The study's example and control reproduced. For
two picks from four both denominators are 2!. This was the only passing
pair among the 20 replay inputs on 2.9.0.

[Stan 2.0.0](https://github.com/stan-dev/stan/blob/e67c42e32599fdd92d29f5fa9855d5bff7368632/src/stan/math/functions/log_falling_factorial.hpp#L11-L13)
(16 October 2013) was the earliest release where we saw ln(4). The
header was absent in 1.3.0. The [2.0.0 manual, p. 253](https://github.com/stan-dev/stan/blob/e67c42e32599fdd92d29f5fa9855d5bff7368632/src/docs/stan-reference/functions.tex#L701-L711)
defined the falling factorial as x!/n!, so ln(4!/3!) agreed with the
manual through [2.4.0, p. 249](https://github.com/stan-dev/stan/blob/3ba4dcc0f03d02034a02445792b9bdbcd6010019/src/docs/stan-reference/functions.tex#L917-L927).

The [Stan 2.5.0 manual, pp. 307–308](https://github.com/stan-dev/stan/blob/3e1208fb8d2b5a4b12d46b8614bb7001ac4b0c1a/src/docs/stan-reference/functions.tex#L1351-L1375)
changed the denominator to Γ(x−n+1). The [code](https://github.com/stan-dev/stan/blob/3e1208fb8d2b5a4b12d46b8614bb7001ac4b0c1a/src/stan/math/functions/log_falling_factorial.hpp#L41-L43)
still used Γ(n+1). This was the first disagreement we found with the
published definition. We count the error from Stan 2.5.0
([20 October 2014](https://github.com/stan-dev/stan/blob/3e1208fb8d2b5a4b12d46b8614bb7001ac4b0c1a/RELEASE-NOTES.txt#L4)).

The [2.9.0 manual, p. 343](https://github.com/stan-dev/stan/blob/b89288eb4763bfdda382a609d02a900a25c64064/src/docs/stan-reference/functions.tex#L1289-L1313)
kept that definition. Stan [exposed the function to model authors](https://github.com/stan-dev/stan/blob/b89288eb4763bfdda382a609d02a900a25c64064/src/stan/lang/function_signatures.h#L432).
In the review run, a compiled Stan 2.9.0 model printed
1.3862943611198908, or ln(4), in its transformed data block.

For older releases use the standalone program with Boost 1.58. In Stan
2.0.0 through 2.6.1 use `-Isrc` and change the header directory to
`stan/math/functions`. In 2.6.2 and 2.6.3 use `-Isrc` and keep
`stan/math/prim/scal/fun`. From [Stan Math 2.7.0](https://github.com/stan-dev/math/blob/b63d08546d2cda87383428bcb0d9ca23d23758c8/RELEASE-NOTES.txt#L1-L9),
the first independent release, use the Math checkout root as the
include directory. Both 2.7.0 and 2.8.0 gave ln(4).

**Accepted.** Both [old tests](https://github.com/stan-dev/math/blob/81dfdb6df64ebfeb730c9a057f567de33e32adf7/test/unit/math/prim/scal/fun/log_falling_factorial_test.cpp#L5-L18)
passed on 2.9.0. The first required ln(4) on line 8. The second checked
only NaN. Changing 4.0 to 24.0 inside the logarithm failed before
and passed after when run alone. The whole file still failed after
that edit on 2.10.0. Line 9 asks for four picks from three and the
repaired version throws at a gamma pole. Dropping that out-of-scope
line as well gave one failure before and two passes after.

With the two standalone checkouts and Google Test 1.18, use GCC 16.2
and C++17. The build logs keep warnings and exit status, omitting
compiler excerpts of third-party headers.

```sh
old=before/test/unit/math/prim/scal/fun/log_falling_factorial_test.cpp
sed '8s/log(4.0)/log(24.0)/' "$old" > changed.cpp
sed -n '1,8p;11p' changed.cpp > one.cpp
sed '9d' changed.cpp > corrected.cpp
for v in before after; do
    for test in "$old" changed.cpp one.cpp corrected.cpp; do
        g++ -std=c++17 -I"$v" -isystem "$v"/lib/boost_* "$test" -lgtest_main -lgtest -pthread -o check && ./check
    done
done
```

All 10,000 random pairs passed on 2.10.0. A separate enumeration of
all 230 allowed pairs gave 218 failures on 2.9.0 and none on 2.10.0.

```sh
g++ -std=c++17 -I.replay/envs/stan-2.10.0/include random/stan-log-falling-factorial.cpp -o draw
./draw 20261226 written
```

## mlpack 2999

[Report](https://github.com/mlpack/mlpack/issues/2561) ·
[Fix](https://github.com/mlpack/mlpack/pull/2999) ·
[BSD-3-Clause](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/LICENSE.txt#L1-L3)

Run `./replay mlpack-batch-norm` or the two Bash commands in
`cases/mlpack-batch-norm.cpp`. At the running mean, the normalized
input is zero. Adding a saved shift of 3 must give 3. The
[parent](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L229-L248)
gave 0. Only the three zero shifts passed in 12 trials. The
[fix](https://github.com/mlpack/mlpack/blob/7cf46880009f2f9fe882df15bf341f9d832f2949/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L233-L237)
gave 3 and passed all 12.

The [network loader](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/ffn_impl.hpp#L557-L589)
restores the model parameters separately, then resets each layer.
The old loader left the loading flag false, so
[Reset](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L59-L74)
overwrote the scale and shift with 1 and 0. The case follows that
sequence.

The [public calls](../../logs/public-mlpack-batch-norm.log) show what a
user sees. I added one `BatchNorm<>(1)` layer to an `FFN<>`, called
`ResetParameters()` and set `Parameters()(1)` to 3. At input zero,
`Predict` gave 3. Both `mlpack::data::Save("model.bin", "model", model)`
and `mlpack::data::Load("model.bin", "model", restored)` succeeded
without warning. On the same input the restored network predicted 0
on the parent and 3 on the fix. In-memory binary archives gave the
same results.

This reproduces the study's smaller example. I did not rerun the
classifier or verify the reported 88.4481% and 19.7533% accuracies.

I [ran the layer](../../logs/history-mlpack-batch-norm.log) on all 16
releases from [3.0.0](https://github.com/mlpack/mlpack/blob/c58f1127dbef163a5fe70395977e9d2affe42686/HISTORY.md#L1-L2)
(30 March 2018), the first with BatchNorm, through
[3.4.2](https://github.com/mlpack/mlpack/blob/27bfafbae107ac5ca608d90c8e8d4709f2b437c8/doc/tutorials/ann/ann.txt#L670-L693).
Each [tutorial](https://github.com/mlpack/mlpack/blob/c58f1127dbef163a5fe70395977e9d2affe42686/doc/tutorials/ann/ann.txt#L624-L647)
describes saving a binary model for later predictions. Each
[layer description](https://github.com/mlpack/mlpack/blob/c58f1127dbef163a5fe70395977e9d2affe42686/src/mlpack/methods/ann/layer/batch_norm.hpp#L22-L30)
calls the shift a learned parameter. Both [parent](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/doc/tutorials/ann/ann.txt#L697-L720)
and [fix](https://github.com/mlpack/mlpack/blob/7cf46880009f2f9fe882df15bf341f9d832f2949/doc/tutorials/ann/ann.txt#L697-L720)
retain that description of model reuse.

In 3.0.0 through [3.0.3](https://github.com/mlpack/mlpack/blob/90202112302577a9d685ce6ad46c523b1dd85e29/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L139-L144)
the archive omitted the size and running statistics. The layer probe
stopped at the empty parameter vector (exit 2). On all four releases
the whole network predicted 3. Saving and loading succeeded, but
`Predict` then threw a size error. It expected 1 × 1 and got 0 × 1.
The probe caught the exception and exited 4.

[3.0.4](https://github.com/mlpack/mlpack/blob/4bbf0c67e0e0103122442767241f2d2c001a3661/HISTORY.md#L1-L9)
(13 November 2018) [restored the size and statistics](https://github.com/mlpack/mlpack/blob/4bbf0c67e0e0103122442767241f2d2c001a3661/src/mlpack/methods/ann/layer/batch_norm_impl.hpp#L149-L165).
It was the first release to give a wrong prediction without warning
on the same steps. Both probes gave 0 instead of 3, contrary to its
[documentation](https://github.com/mlpack/mlpack/blob/4bbf0c67e0e0103122442767241f2d2c001a3661/doc/tutorials/ann/ann.txt#L624-L647).
The layer probe gave the same pair on every subsequent 3.x release.

For those releases use Boost.Serialization 1.74 binary archives in
place of cereal. Run a training pass on the row `[-1, 1]` to set the
mean before setting the shift. Predict at zero in deterministic mode
before saving and after restoring. Check `Parameters().n_elem` before
assigning the saved weights. Pass inputs with `std::move` and do the
same for outputs through 3.2.1. Use the release's `src` as the first
include directory and link with `-lboost_serialization -llapack -lblas`.
The log includes the 3.2.0 rerun with the missing stb image headers
and the whole network runs on the parent and fix, in that order.

**Never tried.** The missing input was a nonzero shift. The parent's
[BatchNormSerializationTest](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3611-L3656)
trained a network with BatchNorm. It [reloaded XML, JSON and binary copies](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/serialization.hpp#L170-L180)
and [compared their predictions](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3643-L3646).
All 2,008 assertions passed on both commits. Training warned about
the iteration limit and single-element batches. Reloading gave no
warning. After training all ten scales were 1 and all ten shifts were
0. Reset wrote those same values, so the predictions were right.

Insert `model.Parameters()(70) = 3;` after [line 3626](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/tests/ann_layer_test.cpp#L3626).
The first [linear layer](https://github.com/mlpack/mlpack/blob/0d9de4b541de12413dcd77d184390a3a59b2cb59/src/mlpack/methods/ann/layer/linear.hpp#L149-L153)
uses 5 × 10 weights and 10 biases. Ten scales follow, so index 70 is
the first shift. On the parent, Catch stopped at the XML comparison
on line 3644 (exit 1). The fix passed all 2,008 assertions (exit 0).
A [diagnostic run](../../logs/diagnostic-mlpack-batch-norm.log) on
the parent showed that all three formats changed predictions with
this edit. Each maximum absolute difference went from 0 to 5.27244.
The binary copy had 0 at index 70.

To repeat the [test runs](../../logs/own-tests-mlpack-batch-norm.log)
after replay, use Clang 23 and the bundled Catch 2.13.6. Both versions
run the parent's test. The logs omit terminal colours.

```sh
mkdir -p deps
curl -fsSL https://codeload.github.com/mlpack/ensmallen/tar.gz/refs/tags/2.12.0 |
    tar -C deps -xz --strip-components=2 --wildcards '*/include/*'
src=.replay/envs/mlpack-parent/include/mlpack/tests/ann_layer_test.cpp
{
    echo '#define CATCH_CONFIG_MAIN'
    echo '#define CATCH_CONFIG_NO_POSIX_SIGNALS'
    sed -n 's/^setup: #/#/p' cases/mlpack-batch-norm.case
    echo '#include <mlpack/tests/test_catch_tools.hpp>'
    echo 'using namespace mlpack; using namespace mlpack::ann;'
    echo '#include <mlpack/methods/ann/ffn.hpp>'
    echo '#include <mlpack/tests/serialization.hpp>'
    echo '#include <mlpack/core/math/random.cpp>'
    echo '#include <mlpack/core/util/timers.cpp>'
    echo '#include <mlpack/core/util/io.cpp>'
    sed -n '3611,3656p' "$src"
} > serial.cpp
sed '/model.Train(input, output, opt);/a\  model.Parameters()(70) = 3;' serial.cpp > shift.cpp
for t in serial shift; do
    for v in parent fix; do
        echo "$t $v"
        clang++ -std=c++17 -w -isystem .replay/envs/mlpack-$v/include -isystem deps "$t.cpp" -lblas -llapack -o check || exit 2
        ./check
        echo "exit $?"
    done
done
```

To print the scales, shifts and largest absolute differences before
Catch stops, run the following in the same directory.

```sh
sed '/model.Train(input, output, opt);/a\  if (std::getenv("SHIFT")) model.Parameters()(70) = 3;\n  model.Parameters().rows(60,79).t().raw_print("original");
 /binaryModel.Predict(input, binaryOutput);/a\  binaryModel.Parameters().rows(60,79).t().raw_print("binary");\n  std::cout << "maxima XML JSON binary " << arma::abs(originalOutput-xmlOutput).max() << " " << arma::abs(originalOutput-jsonOutput).max() << " " << arma::abs(originalOutput-binaryOutput).max() << std::endl;
' serial.cpp > diagnostic.cpp
clang++ -std=c++17 -w -isystem .replay/envs/mlpack-parent/include -isystem deps diagnostic.cpp -lblas -llapack -o diagnostic || exit 2
./diagnostic
echo "exit $?"
SHIFT=1 ./diagnostic
echo "exit $?"
```

All 10,000 random pairs passed exactly on the fix. Each of five
families supplied 2,000 pairs, including subnormal and extreme doubles.

```sh
g++ -std=c++17 -I.replay/envs/mlpack-fix/include random/mlpack-batch-norm.cpp -o draw
./draw 20261226 written
```
