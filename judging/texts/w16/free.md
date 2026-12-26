Each prediction is zero and each of the five folds contains two targets. Squaring the targets gives a total of 5.5 across the ten observations. In exact arithmetic every rearrangement therefore scores −0.55. As an example of binary64 arithmetic, averaging fold scores with sequential addition gives −0.5499999999999999 in the original order and −0.55 in reverse.

The documentation counts permutations scoring at least as high as the original. It gives no tolerance for near ties. Add one to the count and divide by 1000 for 999 permutations. Each qualifying score adds 0.001 to this unitless fraction. If all scores tie, the fraction is 1000/1000. The displayed 0.015 corresponds to 14 qualifying scores.

The tests check classification scores and permutation p-values on dense and sparse iris data and with a custom scorer. They do not check the input shown in the failing test.
