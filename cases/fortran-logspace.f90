! Three logarithmically spaced points must have the geometric mean in the middle.
! Report: https://github.com/fortran-lang/stdlib/issues/1055
! Fix: https://github.com/fortran-lang/stdlib/pull/1129
! Fortran stdlib affected: fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041 | repaired: dae9d4b5006d0605e62cb13fa9d504c4463dc1c3
! Wrong value: 1 instead of 2
! (mkdir before && cd before && curl -fsSL https://codeload.github.com/fortran-lang/stdlib/tar.gz/fb63d7e9dc74cb8291cd0ac7d0eb2ea181801041 -o src.tar.gz && tar -xzf src.tar.gz --strip-components=1 && uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python fypp==3.2 && cmake -DCMAKE_PROGRAM_PATH:PATH=.venv/bin -DCMAKE_Fortran_COMPILER=gfortran -DBUILD_TESTING=OFF -DSTDLIB_BITSETS=OFF -DFIND_BLAS=OFF -B build && cmake --build build --target fortran_stdlib_math && gfortran -Ibuild/src/math/mod_files/fortran_stdlib_math ../fortran-logspace.f90 build/src/math/libfortran_stdlib_math.a -o check && ./check)
! (mkdir after && cd after && curl -fsSL https://codeload.github.com/fortran-lang/stdlib/tar.gz/dae9d4b5006d0605e62cb13fa9d504c4463dc1c3 -o src.tar.gz && tar -xzf src.tar.gz --strip-components=1 && uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python fypp==3.2 && cmake -DCMAKE_PROGRAM_PATH:PATH=.venv/bin -DCMAKE_Fortran_COMPILER=gfortran -DBUILD_TESTING=OFF -DSTDLIB_BITSETS=OFF -DFIND_BLAS=OFF -B build && cmake --build build --target fortran_stdlib_math && gfortran -Ibuild/src/math/mod_files/fortran_stdlib_math ../fortran-logspace.f90 build/src/math/libfortran_stdlib_math.a -o check && ./check)

program check_logspace
  use stdlib_math, only: logspace
  implicit none
  double precision :: x(3)

  ! Use integer endpoints and a real base. From 4^0 to 4^1 the two ratios
  ! must agree, so x / 1 = 4 / x. The positive solution is x = 2.
  x = logspace(0, 1, 3, 4.0d0)
  if (x(2) /= 2.0d0) then
    print '(a,g0)', 'Expected 2, got ', x(2)
    error stop 'assertion failed: wrong midpoint'
  end if
  print '(a)', 'PASS'
end program
