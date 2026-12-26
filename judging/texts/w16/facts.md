**Rule:** The permutation p-value counts scores at least as large as the original, adding one to both the count and the number of permutations. With 999 permutations each additional qualifying score changes this unitless value by 0.001. The count is exact for given scores. The documented comparison specifies no tolerance for near ties.

**Worked answer:** Predicting zero gives a sum of squares of 5.5. Five folds of two targets each give a mean score of −5.5/10 = −0.55 in any order in exact arithmetic. All 999 ties give 1. Adding binary double fold scores sequentially gives −0.5499999999999999 in the supplied order and −0.55 in reverse. If 14 scores qualify, the fraction is 15/1000 = 0.015.

**Existing tests:** The tests check classification scores and p-values using dense and sparse features and a custom scorer. They do not check permutation ties for this constant predictor with equal regression folds.
