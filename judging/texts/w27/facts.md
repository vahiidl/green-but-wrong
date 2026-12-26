**Rule:** The function’s documentation assigns zero to a negative population size or negative selection size. This convention covers integer inputs and gives no exception for selection with repetition. The result counts combinations and has no units. Zero and one are exactly representable even in floating-point mode, so no tolerance is needed.

**Worked answer:** For a population of five, there is one way to choose zero objects, the empty selection. Allowing repeated choices leaves that count unchanged. A population of −1 cannot describe a set of objects. In the supplied pair (−1, 0) the population satisfies the negative-input condition, giving the documented value 0 independently of the selection size.

**Existing tests:** The tests check zero draws with repetition from nonnegative populations in exact and floating-point modes and negative populations without repetition. They do not check zero draws with repetition from a negative population.
