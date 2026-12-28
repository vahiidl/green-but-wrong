! Check every pair, then draw both exponents independently with replacement.
program sample_logspace
  use stdlib_math, only: logspace
  implicit none
  character(32) :: arg
  integer :: a, b, i, failures, grid_failures, n, seed
  integer, allocatable :: state(:)
  double precision :: u(2)

  call get_command_argument(1, arg)
  read(arg, *) seed
  call get_command_argument(2, arg)
  if (arg /= 'written') error stop 'use SEED written'
  call random_seed(size=n)
  allocate(state(n))
  state = seed
  call random_seed(put=state)

  failures = 0
  do a = -8, 8
    do b = -8, 8
      if (wrong(a,b)) failures = failures + 1
    end do
  end do
  print '(i0,a)', failures, ' failures in 289 pairs'
  grid_failures = failures

  failures = 0
  do i = 1, 10000
    call random_number(u)
    a = int(17*u(1)) - 8
    b = int(17*u(2)) - 8
    if (wrong(a,b)) failures = failures + 1
  end do
  print '(i0,a)', failures, ' failures in 10000 draws'
  if (grid_failures + failures > 0) stop 1
contains
  logical function wrong(lo,hi)
    integer, intent(in) :: lo, hi
    double precision :: x(3)
    x = logspace(lo, hi, 3, 4.0d0)
    wrong = x(2) /= 2.0d0 ** (lo + hi)
  end function
end program
