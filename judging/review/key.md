# After you vote

These are earlier AI votes. **They can be wrong.** Keep your reasons
even if both readers disagreed with you. The last column gives a check
you can do from the packet. In particular, a mathematical extension can
be sensible even when the function makes no promise about that input.

| Item | Original answer | Reader 1 | Reader 2 | Check or gap |
|---|---|---|---|---|
| A | [Astropy 011](../expected-three/answers/astropy.jsonl#L1) | yes | yes | The mean is 5. The largest deviation is 4, below three times √(26/3). |
| B | [SciPy 033](../expected-three/answers/scipy.jsonl#L3) | yes | unsettled | α must be positive. Nothing says how the call handles −1. |
| C | [SciPy 04](../expected/answers/scipy.jsonl#L4) | yes | yes | 11/12 + 11/156 = 77/78. The earlier readers allowed the shifted cutoff. The function lists integer k, so the packet leaves the call at 2.5 open. |
| D | [SunPy 01](../expected/answers/sunpy.jsonl#L1) | yes | no | Rotating signed pixel steps would give 2.5 and −0.4 off the diagonal. The text does not say how to combine reversal and rotation. |
| E | [SunPy 02](../expected/answers/sunpy.jsonl#L2) | yes | yes | The rotated steps are (√3, 1) and (−2.5, 5√3/2). Divide row one by 2 and row two by 5. |
| F | [xarray interpolation 021](../expected-three/answers/xarray-interp.jsonl#L2) | yes | yes | 3 January is halfway from 2 to 4 January. Half of the rise from 10 to 40 gives 25 after adding 10. |
| G | [xarray interpolation 032](../expected-three/answers/xarray-interp.jsonl#L3) | unsettled | unsettled | Sorting leaves a tie between 2 and 4. The text gives no preference. |
| H | [xarray variance 01](../expected/answers/xarray.jsonl#L1) | no | yes | Mean 3, weighted sum of squared deviations 8, total weight 4. |
| I | [xarray variance 02](../expected/answers/xarray.jsonl#L2) | no | yes | Mean 1.6. (4 × 0.36 + 6 × 0.16) / 10 = 0.24. |
| J | [xclim 023](../expected-three/answers/xclim.jsonl#L2) | no | no | The daily figures are right. The first pair adds to 6 and the last to 2. The total is 8. |
| K | [xclim 042](../expected-three/answers/xclim.jsonl#L4) | unsettled | yes | Days two and three give 2 and 4. No branch covers day one, when all temperatures equal T. |
| L | [xclim 11](../expected/answers/xclim.jsonl#L11) | no | yes | The first four give 8 + 3 + 1.5 + 0. On day five low = T. Zero is plausible but the inequalities omit equality there. |

## What the text can settle

Two more AI readers tried the draft. Both left B, C, D, G, K and L open.
One also missed the addition error in J and corrected it on a second
reading. A vote can identify a missing rule without settling the number.
The sample deliberately includes disagreements and related examples.
It cannot estimate how often people would agree.

## Trace the entries

The [selection order](selection.md) within each study and request was
accepted, rejected, split, with the recorded fallback when a slot was empty.

| Study | Plain | Advice |
|---|---|---|
| [One input · votes](../expected/votes/) | C, H, L | E, D, I |
| [Three inputs · votes](../expected-three/votes/) | A, J, B | F, G, K |

Two digits identify a single answer. A third digit picks the position in
a triple. The first study allowed only yes or no. In H and I one reader
[rejected the spelling of NaN](../expected/votes/xarray-reasons.txt).
This packet treats it as data. Votes refer to the original answers.
We standardised notation and excerpted the calculation from each reason,
leaving out remarks about test coverage and possible bugs.

The [first plan](../expected/PLAN.md) and [second plan](../expected-three/PLAN.md)
link the source versions and tests. The packet shortens their function
manuals and supplies calculation aids separately. For A use Astropy 8.0.3
`sigma_clip`, B–C SciPy 1.18.1 `yulesimon.cdf`, D–E SunPy 8.0.1
`make_fitswcs_header`, F–G xarray 2026.9.0 `DataArray.interp`, H–I its
weighted `var`, and J–L xclim 1.0.1 `degree_days_below_approximation`.
The geometry explains positive scales, and population variance matches
the example in the old test. Neither aid adds a rule for a missing boundary.
