**Rule:** The permutation p-value is (C + 1)/(N + 1), where C counts scores at least as large as the original among N permutations. With 999 permutations each additional qualifying score changes this unitless value by 0.001. The documented comparison lists no near-tie tolerance.

**Worked answer:** Predicting zero gives a sum of squares of 5.5. Five folds of two targets each give a mean score of −5.5/10 = −0.55 in any order in exact arithmetic. If all 999 permutation scores tie the original, the fraction is 1000/1000. In an example using sequential binary64 addition, the average fold score is −0.5499999999999999 in input order and −0.55 in reverse. A p-value of 0.015 corresponds to 14 qualifying permutations.

**Existing tests:** The tests check classification scores and permutation p-values on dense and sparse iris data and with a custom scorer. They do not check the input shown in the failing test.
