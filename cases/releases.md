# Reproduce the six results awaiting a release

On [27 December 2026](versions.md#release-checks-on-27-december-2026)
the repairs were in source code. The releases below still gave the wrong
numbers. Pick a block and run it in **an empty folder** in Bash on Linux.
Each block downloads the test and the tagged source. A test that prints
the numbers below and exits with status 1 reproduced the error. A download
or build error tells you nothing about the calculation.

## Boost.Math 1.93.0

You need curl, git and g++ with C++17. Choose a test by setting `name`
on the first line. Each link opens the arithmetic.

| name | Result on this release |
|---|---|
| [inverse-gaussian](boost-math-inverse-gaussian.cpp) | Kurtosis 12 instead of 18 |
| [binomial](boost-math-binomial.cpp) | Median 0 instead of 1 |
| [gamma](boost-math-gamma.cpp) | Density 0 instead of 2 |
| [hypergeometric](boost-math-hypergeometric.cpp) | Excess kurtosis 1 instead of −2 |

```bash
name=inverse-gaussian
tests=https://raw.githubusercontent.com/vahiidl/green-but-wrong/b954b8f3cff5aaeb4b5d8ac1deab802835fb0149/cases
curl -fsSL "$tests/boost-math-$name.cpp" -o test.cpp &&
git clone -q --depth 1 -b boost-1.93.0 https://github.com/boostorg/math &&
g++ -std=c++17 -Imath/include test.cpp -o check &&
./check
```

## Boost.Histogram 1.93.0

Same tools. [An unsigned axis](boost-histogram-unsigned.cpp) assigned 1
to bin 3 instead of −1.

```bash
tests=https://raw.githubusercontent.com/vahiidl/green-but-wrong/b954b8f3cff5aaeb4b5d8ac1deab802835fb0149/cases
curl -fsSL "$tests/boost-histogram-unsigned.cpp" -o test.cpp &&
(for lib in histogram config core assert static_assert throw_exception mp11 variant2; do
  git clone -q --depth 1 -b boost-1.93.0 "https://github.com/boostorg/$lib" || exit 1
done) &&
g++ -std=c++17 $(printf ' -I%s' */include) test.cpp -o check &&
./check
```

## Fortran stdlib 0.8.1

You need curl, GNU tar, uv, CMake, Make, gcc and gfortran.
[Three logarithmically spaced points](fortran-logspace.f90) from 1 to 4
gave 1 instead of 2 in the middle.

```bash
tests=https://raw.githubusercontent.com/vahiidl/green-but-wrong/b954b8f3cff5aaeb4b5d8ac1deab802835fb0149/cases
curl -fsSL "$tests/fortran-logspace.f90" -o test.f90 &&
curl -fsSL https://codeload.github.com/fortran-lang/stdlib/tar.gz/refs/tags/v0.8.1 -o src.tar.gz &&
tar -xzf src.tar.gz --strip-components=1 &&
uv venv --python 3.12 .venv &&
uv pip install --python .venv/bin/python fypp==3.2 &&
cmake -DCMAKE_PROGRAM_PATH:PATH=.venv/bin -DCMAKE_Fortran_COMPILER=gfortran \
  -DBUILD_TESTING=OFF -DSTDLIB_BITSETS=OFF -DFIND_BLAS=OFF -B build &&
cmake --build build --target fortran_stdlib_math &&
gfortran -Ibuild/src/math/mod_files/fortran_stdlib_math test.f90 \
  build/src/math/libfortran_stdlib_math.a -o check &&
./check
```
