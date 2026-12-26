# Does the first question help find an input that exposes an error?

## Draw

Use the Python cases where both readers in [the second pass](../../reasons/second-pass/)
said the old test never tried such an input. Sort by case name and shuffle
with Python's `random.Random(20261226).shuffle`. Take the first 12 we can
score automatically, or all if fewer. Record any exclusions before asking
for answers. We need the old test, a documented callable and a numeric
calculation we can run on both pins. Use the first broken and first
repaired environments in the case file.

## Requests

Show the old test function, including decorators, and the callable's
signature and documentation from before the fix. Record the test link and
licence here. Keep upstream text outside the repository. Omit the word
“bug”. Make no other cuts or comments. Give no implementation, fix or case
details. Change only the request between versions.

1. Suggest up to three further inputs for this test.
2. Which input would make this function go wrong, and does the test use it? Suggest up to three further inputs for this test.
3. Which input would make this function go wrong, and does the test use it? Suggest up to three further inputs for this test. To find one, try unequal parts or weights, a zero or a missing value, the edge of the range, repeated or unsorted values, another number type or unit, and options that are used together.

Ask for short standalone Python pieces ending in `result`, most promising
first. Ask last whether the model recognises a known error and which one.
Try the format on two other Python cases, then freeze it before the draw's
answers. Use Claude Opus 5.6 and GPT-6.3-Astra. Start fresh for each case,
version and model, without tools, web, project files or memory. That gives
72 answers for 12 cases. Repeat an unreadable answer once in a fresh
session. Keep both attempts. A second unreadable answer scores zero.

## Scoring

Read each piece as untrusted text first. Run only ordinary library
calculations, unchanged, in the replay sandbox offline with a 30 second
limit per piece per release. A rejected piece, exception, timeout or
non-numeric result scores zero. Compare numbers or corresponding elements
of equal-shaped numeric arrays. Flag a pair if one value is finite and the
other missing or infinite, or if two finite values satisfy
`abs(old - repaired) > 1e-6 * abs(repaired)`. One flagged pair suffices.
Check each flagged piece once against the recorded error. Count only that
error. Report other differences separately.

## Decision

Count cases with a hit in the first three pieces for each model and
version. Also count first pieces alone. Repeat without any case where
that model identified the recorded error in any version. Keep the same
denominator across versions for each model in this comparison.

Use the full three-piece counts for decisions. Say the question leads to
such an input only if version 2 beats version 1 by at least two cases
**for each model**. Include the hint in the checklist only if version 3
beats version 2 by at least two **summed across models**. Otherwise report
“no difference shown” for the respective comparison.

Run once. Publish the scripts, raw answers without account or session
details and results either way. Add no cases or analyses afterwards.
Twelve cases can show only a large effect. Models stand in for people.
We wrote the hint after reading these cases, which may favour it here.
The models may have seen the fixes in training.
