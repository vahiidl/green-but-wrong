Choosing nothing from five objects gives the empty selection exactly once. Permission to repeat a choice makes no difference to that example. The empty-selection argument applies to sets of nonnegative size.

The call uses a population of −1 and asks for 0 draws. The documentation assigns 0 when either integer argument is negative. It lists no separate convention for negative inputs when repetition is allowed. The answer is a unitless count. Both 0 and 1 have exact floating-point representations, and the assertion compares for equality.

The tests check integer and floating-point counts for empty selections with repetition from nonnegative populations and for negative populations without repetition. They do not check the input shown in the failing test.
