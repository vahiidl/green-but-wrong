# Did more rules settle the open answers?

**The extra rules settled none of the four questions both readers
left open.** We gave readers five [rules](plan.md) for a [second set of twelve
predictions](items.md). The only disagreement concerned negative weights.

| Instructions | Astra open | Opus open | Either open | Both open | Same vote |
|---|---:|---:|---:|---:|---:|
| Original page | 5 | 4 | 5 | 4 | 11 of 12 |
| Page plus rules | 4 | 4 | 4 | 4 | 12 of 12 |

**One selection error.** All twelve inputs were different from the first
packet, but K came from the same triple as an earlier item. Excluding K
leaves the open counts unchanged and agreement at 10 of 11 and 11 of 11.
We [recorded the correction](#selection-correction) before asking the same readers
for the intended item M separately. [All four left M open](follow-up.txt).
Its first two days give 3 and 0.5. The third has the same missing boundary
as J. Replacing K with M leaves five jointly open in each pair and the
same agreement as above. This mixes first votes with a follow-up.

## Selection correction

On 27 December 2026 we committed [the correction](https://github.com/vahiidl/green-but-wrong/blob/b02af75747449411235cb24c6ebc540c2bfe408b/judging/review/second/correction.md)
(`b02af75`) before collecting any follow-up votes.

After all four ballots arrived, a check against the first packet found
that item K (xclim 043) shared a source answer with 042. The questions
were different but the [plan](plan.md) excluded the whole triple.
The first eligible entry for that slot was [xclim 123](../../expected-three/answers/xclim.jsonl#L12).
Of the entries with an exact mean tie, 012 shares a triple with J,
042 and 043 share the excluded triple, and 123 remains.

Keep all twelve first votes per reader and also report the eleven
without K. Ask the same sessions for the missing prediction separately,
with no feedback, keeping their own instructions. This is a follow-up,
so report it apart from the first votes. Keep the two sets of rules
unchanged. No other replacements.

### Supplement to the heating degree days table

Use the same daily rules, annual total and units as before.

#### Item M

- Input T = 273.15 K. High [−1, 2, 4] °C, low [−5, −2, 0] °C,
  mean [−3, 0, 2] °C.
- Expected 3.5 degree days
- “Tests reverse unit conversion, negative temperatures, and a zero Celsius threshold equal to the minimum on the last day.”

## What remains unclear

- **C.** The step function gives 5/6. The manual lists integer cutoffs.
  It does not promise a result for 2.5.
- **D.** The rotation rule in the packet covers positive scales.
  Reversing an axis needs a sign convention.
- **F.** The two nearest points are equally close. Their values differ.
- **J.** The threshold equals the first daily minimum. No printed branch
  covers that equality.

**H was the only change.** With signed weights the mean is zero and
the weighted sum of squared deviations is 2 − 4 = −2. The weights sum
to one. Three readers accepted this. Two pointed out that the text only
bans missing weights. One left it open because the text never expressly permits
negative weights. The arithmetic alone cannot resolve that difference
in how readers interpret silence.

## Check the votes

F means follows, D does not follow and U cannot be settled from the
text. No reader used D. We learned nothing about rejecting bad reasons.
There were no missing votes. The table links to the original answers.
[All four readers’ reasons](votes.txt) are separate.

| Item | Original answer | Original Astra | Original Opus | Added Astra | Added Opus |
|---|---|---|---|---|---|
| A | [Astropy 033](../../expected-three/answers/astropy.jsonl#L3) | F | F | F | F |
| B | [SciPy 011](../../expected-three/answers/scipy.jsonl#L1) | F | F | F | F |
| C | [SciPy 02](../../expected/answers/scipy.jsonl#L2) | U | U | U | U |
| D | [SunPy 033](../../expected-three/answers/sunpy.jsonl#L3) | U | U | U | U |
| E | [SunPy 011](../../expected-three/answers/sunpy.jsonl#L1) | F | F | F | F |
| F | [xarray interpolation 012](../../expected-three/answers/xarray-interp.jsonl#L1) | U | U | U | U |
| G | [xarray interpolation 041](../../expected-three/answers/xarray-interp.jsonl#L4) | F | F | F | F |
| H | [xarray variance 083](../../expected-three/answers/xarray.jsonl#L8) | U | F | F | F |
| I | [xarray variance 03](../../expected/answers/xarray.jsonl#L3) | F | F | F | F |
| J | [xclim 013](../../expected-three/answers/xclim.jsonl#L1) | U | U | U | U |
| K | [xclim 043](../../expected-three/answers/xclim.jsonl#L4) | F | F | F | F |
| L | [xclim 01](../../expected/answers/xclim.jsonl#L1) | F | F | F | F |

## How we compared

On 27 December 2026 we committed the plan (`0b207fe`) and items
(`ceb497f`) before collecting votes. The third digit of a three-digit
ID selects a position in a triple. The remaining nonpositive shape
example repeated an earlier input, so B used the planned fallback.
The invalid-parameter rule got no direct test.

Four fresh AI sessions read the text of [page one](../packet.html)
and the same items in the same order. Each pair had one GPT-6.3-Astra
and one Claude Opus 5.6, both at high effort. One pair also got the
extra rules without the old item letters. We asked for one first vote
and a short reason per item, using only the supplied text and arithmetic.
We kept the first replies and made no further change to the rules.

These are deliberately chosen examples from familiar functions. One
different vote in twelve could be ordinary variation between sessions.
Agreement does not establish correctness. No people took part.
