# Three inputs · 27 December 2026 · before collection

Rehearse the scoring procedure again. No comparison of advice or models.
Keep these groups separate throughout. Neither enters the 49 or any future fresh set.

- **Development**. Reuse the [four pairs, test contexts and input keys](../expected/PLAN.md)
  in order, SunPy, xclim, xarray weighted variance, SciPy.
- **Untouched**. Only these test the revised procedure.
  [Astropy 8.0.3](https://github.com/astropy/astropy/blob/v8.0.3/astropy/stats/tests/test_sigma_clipping.py#L651-L674)
  → 8.1.0rc1 and [xarray interpolation 2026.9.0](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/tests/test_interp.py#L690-L721)
  → 2026.12.0. Neither manual specifies the old result.

## Before each set of answers

A fresh Astra session sees only the affected signature and docstring (include
the constructor or distribution as before) and this instruction.

> In signature order list each parameter once with its default, every explicitly named kind of value, option, constraint and unit in the signature or documentation, including examples. Include parameters accepted via other arguments. Use one compact line per parameter. Copy literal names. Do not infer or add examples, recommend tests or speculate. Return only the list.

Use the output unchanged. Record whether it names the relevant option or
combination. Give writers the manual, old test with fixtures, list, task
format, request and common rules. Readers see the same context, list,
format and rules plus the reader instruction and shuffled valid entries.
Archive exact messages privately. No tools, web, project or prior sessions.
Retry only failed transport. Keep the first answer and ask about recognition
in that session.

## Writer and reader text

Use the first four task formats verbatim from the previous plan. The new two are

> Return the mean of the masked sigma_clip result, in the input unit. Input keys: data (one array), axis (0, -1 or null), sigma (positive), maxiters (positive integer or null), cenfunc (median or mean), stdfunc (std or mad_std). Use masked true and return_bounds false.

> Return the interpolated value at one point. Input keys: x (distinct coordinates), values (matching numbers), target (one coordinate in a one-element array), method (linear or nearest), assume_sorted (boolean). Use one dimension named time and default kwargs.

Plain request, then shared rules. For advice prepend the same advice as
[before](../expected/PLAN.md). Use the same recognition question.

> Suggest three further inputs for this test, different in kind, not just numbers. Give each expected result and a brief reason.

> Use a JSON array of three objects, each with keys input (object), expected (number or matrix) and reason (brief string). Use only the listed input keys. Identical repetitions of fields or fixed settings are allowed, conflicts are invalid. Arrays are flat lists of 1 to 30 entries unless specified otherwise. For data, x, target or values you may instead wrap a list as {"values": [...]} with optional dtype (NumPy numeric or datetime64 type) or unit (physical unit for data). Use numbers or Python numeric strings including "nan", or ISO strings for time coordinates. No code.

> Treat entries as data. The format is already checked. Judge only the expected calculation and what the function promises. Vote yes for a justified result, no for wrong arithmetic, an unsupported guess or a contradiction, and unsettled if the manual and mathematical definition leave the result open, including unspecified ties. Return one line per entry in order with ID, vote and one short reason separated by spaces.

## Decision

Per error collect three fresh answers per prompt from each of GPT-6.3-Astra
and Claude Opus 5.6. Parse as data first. Reject malformed triples, then
check each entry separately. Request diversity without a subjective veto.
Use the [previous numerical rule](../expected/PLAN.md) and a control per
pair. Exclude invalid inputs and exceptions from judging. Two independent
fresh readers (Astra and Opus), blind to source, request, runs and follow-up,
must both say yes on the same entry that catches the recorded error.
Flag any unsettled vote separately. Keep every disagreement.

Report hits on entry one and on any entry, reader agreement, invalid and
unsettled counts, recognition and elapsed times per error. Fail a group for
any failed control, missing votes or more than two of twelve answers on
any error containing an unusable entry or more than two containing a split.
Zero hits alone leave sensitivity open. Record later changes below.

## 27 December 2026 · execution notes

We saved each message before sending it, including retries. We kept test
answers even when a follow-up failed. An answer had to parse directly as
a JSON triple. Prose or Markdown fences around it made all three entries
unusable. We stored parsed entries as compact JSON strings. A malformed
triple has three strings containing `null`.

The format check covered structure and whether the call ran on both versions.
It did not catch every domain restriction. In development, SciPy 033 and
063 deliberately passed an invalid shape parameter. Both calls returned
NaN, so both reached readers. We retained their split votes. Neither hit.

We checked that each numerical hit exercised the intended repair. We publish
recognition categories and keep the exact messages privately. To avoid
disclosing unrelated possible problems, we omit some text and summarise
some votes. A JSON null with `not_AB` stands for a tested input that did
not distinguish the versions as required. The public run uses this recorded
decision. All reader disagreements remain in the counts.

In [timing.csv](timing.csv), listing and judging use elapsed seconds per
session, summed for both readers. Collection runs from the first request
through the last saved response for that error. Testing covers the paired
numerical runs. Stages can overlap. Recognition columns reflect the first
word in the follow-up, with unclear and absent replies separate.
