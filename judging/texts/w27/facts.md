**Rule:** The function’s notes give zero if either integer argument is negative. They list no separate negative-input rule for repetition. The arguments are the population size and the number of draws. The count of combinations has no units. The floating-point values 0 and 1 are exact. The test uses equality.

**Worked answer:** For a population of five, there is one way to choose zero objects, the empty selection. Allowing repeated choices leaves that count unchanged. This reasoning applies to sets of nonnegative size. Here the population is −1 and the number of draws is 0, so the negative-input convention gives 0.

**Existing tests:** The tests check integer and floating-point counts for empty selections with repetition from nonnegative populations and for negative populations without repetition. They do not check the input shown in the failing test.
