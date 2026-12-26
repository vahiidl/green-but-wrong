# Instructions for an AI reviewer of scientific code

Passing tests show that the code does what its tests expect. They do not show that the numbers are right. When you review a change to a numerical function:

1. **Pick the rules that must hold.** Skip any that the documentation says do not apply.
   - Storing the same values in a wider number type does not change the result.
   - A row with weight 2 equals the same row listed twice.
   - Equal weights equal no weights.
   - Splitting the data, computing in parts and merging equals computing at once.
   - A value outside a window or mask does not change the result.
2. **Try small inputs first**, including the largest value each number type can hold, empty and single-item input, missing values, and one very large value followed by ordinary ones. When merging, use two parts with different means; merging a part with a copy of itself hides errors.
3. **Compare with an independent calculation.** Never copy the function's current output into a test as the expected value.
4. **Choose the tolerance before you look at the result** and say why. Rounding differences are not bugs.
5. **Report a broken rule in this form:** the rule in one sentence, the smallest input that breaks it, the number you got, the number you expected.
6. **Do not hide it.** If you mark a test as an expected failure, say so at the top of your report. The suite will look green.
7. **Ask a maintainer** when you are not sure a rule applies. Say which rules you checked and which you skipped.

To keep a rule, add a file to `cases/` and run `./replay`.
