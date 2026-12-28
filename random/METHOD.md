# Random inputs for every rule

We wrote this before the first run, but [the public commit](https://github.com/vahiidl/green-but-wrong/commit/6f11863e3c296f22f4cce6bc7263b18cecebc285) includes the first results too. Its date cannot verify the order.
The aim is to find inputs inside the stated scope where a rule fails on the repaired version.

**Drawing.** Each word of the scope sets a range. What the scope does not limit is drawn too: length, order, ties, number type, magnitude. "Finite" means every finite value of the type. Each sample comes from one named family: small integers, short decimals, ordinary reals, a small spread on a large offset, magnitudes spread evenly in the exponent over the whole type, and boundary values (zero, smallest, largest, all equal). Lengths go from the smallest allowed to at least a hundred where the scope sets no limit. Where a scope is vague ("small"), the generator states the reading used.

**Count.** At least 1,000 comparable pairs per rule, 10,000 where that takes less than a minute.

**Seed.** 20261226 for the first run and for the run after a correction. 20261227 for the second run after a correction.

**Comparison.** The two expressions of the case file. The gap may be at most `rtol` times the size of the reference, with the `rtol` of the case. The absolute allowance is 0, except where the tolerance reason of the case names one. Integers are compared as integers. Two NaNs, or two infinities of one sign, are counted apart and are not comparable pairs.

**Failure.** A larger gap, one side not finite, or an error raised for an input the scope allows. Failures are counted per family. The share of failures depends on this mix of families and is not a probability for real data.

**Correction.** Draws outside the corrected scope are skipped and replaced, so the same generator serves both scopes. The affected version must still break the corrected rule.

**Running.** After `./replay CASE`, run `random/CASE.*` with the environment it installed, the seed and `written` or `corrected`. The commands are those in `languages/`, with the generator as the program. Each generator uses the project under test and nothing of ours.

Read the summary as well as the exit status. A clean run returns 0. Failed
comparisons give a nonzero status, including on the affected version, where
we expect to see the rule break. Check the printed counterexample before
counting a failure. A setup error can also exit nonzero. The samplers with
a limit on attempts return 2 if they run out before reaching their count.
