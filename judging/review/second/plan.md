# Can another rule settle an open prediction?

27 December 2026 · before drawing the second sample

I helped make both studies and the [first packet](../key.md). I saw the
vote tables then, including mixed judgements on invalid parameters,
nearest ties and threshold boundaries. I know some inputs repeat.
I have not reopened the second sample's votes for this comparison.
This is a new selection from familiar records. It cannot test transfer
to new functions.

## One change to the instructions

Keep [page one](../packet.html) and add just these rules to one copy.
Use the supplied text, definitions and ordinary arithmetic. **F** requires
a justified prediction. **D** means a contradiction, calculation error
or no relevant reason. **U** means the supplied text cannot decide.

- **B · Invalid parameter.** Check the allowed range first. If a failure
  response is specified, give F for that response with a valid reason
  or D for another. Otherwise use U. Invalidity alone does not imply NaN.
- **C · Extending a definition.** Check restrictions on the original
  arguments before shifting or rounding. Outside them use U unless the
  text allows the extension. Inside them apply the stated definition.
  Give F for a justified value and D for a wrong step or value.
- **D · Reversed axis.** Use only the stated order of scaling and
  rotation. Give F if it yields the claimed matrix for the supplied
  signs, D if a required entry differs. Use U if applying the rule
  needs an unstated sign convention.
- **G · Ties.** Compare all equally near choices. Give F if a stated
  rule selects the prediction or every permitted choice gives it for
  the stated reason. Give D if none does or the reason contradicts a
  rule. If the choice matters and no rule selects it, use U.
- **K and L · A missing boundary.** Test each inequality as printed.
  Use an explicit definition if it fixes a missing case. Give F if
  all terms and the total follow, D for a definite error. Use U when
  a necessary term is undefined. Matching limits either side do not
  supply a missing equality.

A clear error still takes priority. U is a valid result.

## Draw without votes

Use the public answers at `5ba6e92`. Skip withheld and malformed items,
every source answer used in the first packet (all three positions for
a triple), and inputs already used for that function in either packet.
Compare parsed input objects ignoring field order and numeric spelling.
Take the lowest entry ID satisfying each slot below, in order, never
reusing a source answer. If none qualifies take the first remaining
entry of that function. Within a function try the three-input study
first except where specified. Append the position to the two-digit ID
for triples. Use only inputs, predictions and reasons to select.

- A · Astropy, an array with a unit.
- B–C · SciPy, nonpositive alpha then fractional k from the one-input study.
- D–E · SunPy, a negative scale then two positive unequal scales.
- F–G · xarray interpolation, a nearest tie then a linear interpolation.
- H–I · xarray weighted variance, a negative weight then a missing value
  from the one-input study.
- J–L · xclim, threshold equal to any daily minimum, then equal to a
  daily mean, then strictly between minimum and maximum on at least
  one day from the one-input study. Compare in common units.

Keep the same tasks, order, manuals and calculation aids for both groups.
Quote the calculation part of each reason. Remove references to prompts,
old tests and proposed bugs. Include any extra parameter definitions
needed by the selected calls in both copies before sending either.

## Compare

Use four new sessions. Give each pair one GPT-6.3-Astra high and one
Claude Opus 5.6 if available. Each gets one packet only. Ask for A–L,
one vote per item and a short reason, without external sources.
Keep first replies. Report missing votes separately. No rewrites after
reading results. Publish the four columns, U counts per reader, items
with either and both U, and exact agreement including U/U. Look for an
item open under both original readers that both new readers settle the
same way with support from the manual. Report new gaps and contradictions
too. Fewer open votes alone cannot show better judging. These twelve
deliberately chosen items cannot measure general effectiveness.
