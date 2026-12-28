# Rule file reference

Write one `key: value` per line. Blank lines and lines beginning with `#` are ignored. The four bold keys are required for `check`. A star means the key can repeat. Use spaces around ` | ` between choices. Run only trusted rules because expressions and setup execute as code.

| Key | Meaning |
|---|---|
| **name** | Unique rule ID. |
| **language** | `python` or `cplusplus`. Replay also accepts `fortran`, `julia` and `r`. |
| **result** | Expression for the number being tested. |
| **reference** | Expression for the number it should agree with. |
| rule | State the relationship in words. |
| under test | Loaded Python module or included C++ header whose path must be checked. |
| scope | Inputs and assumptions for which the rule applies. |
| units | Physical units of the answer or why it has none. |
| setup * | One Python statement or C++ line before the generated calculations. |
| sizes | Space-separated list lengths in search order, default `1`. Each length replaces `{n}`. |
| each X | Fill each of the `{n}` slots independently from the choices. Use `{X}` for the whole list. |
| one X | Choose one expression as a whole per input and substitute it for `{X}`. |
| distinct X | After `each X`, require at least this many different choices in its list. |
| group * | `label \| top` repeats the grid with `{group}` set to the label and `{top}` replaced in choices. |
| rtol | Nonnegative relative tolerance, default zero. The finite gap may be at most `atol` plus `rtol` times the absolute reference. |
| atol | Nonnegative absolute tolerance in the units of the answer, default zero. Explain any allowance in `tolerance reason`. |
| tolerance reason | Explain the allowed numerical error. |
| nonfinite pairs | `nan`, `infinity` or both separated by ` \| ` count matching pairs as comparable. Explain why in scope. |
| example * | `label \| expression \| finite number` checks an independent answer before the grid. The expression can contain bars. |
| example source * | Give the arithmetic, calculation or source of the expected number. |
| show | Input label using placeholders. Defaults to group, length and all inputs. |
| show result | Label for the observed number. |
| show reference | Label for the comparison number. |

Use different input names. The names `group`, `top` and `n` are reserved. Each list has the same length. Two NaNs or two infinities of the same sign match. They count as comparable only if you list them in `nonfinite pairs`. Other nonfinite pairs break the rule. Without a comparable pair or a disagreement, the grid is incomplete.

Python compares integers, including NumPy integers and booleans, `Fraction`, `Decimal` and NumPy `longdouble` without rounding them to `float`. C++ uses `long double` for standard integers and extended precision. Ordinary floating-point pairs use double precision. For a type the adapter cannot represent, return an exact type or request rounding explicitly with `float(expr)` or `static_cast<double>(expr)`. Worked answers can lose fractional digits when converted to the precision used for the comparison, especially at magnitudes of 2^52 or more.

Write worked answers without underscores. The magnitude must round below 2^53 in R and Fortran and 2^64 in C++ and Julia. For larger readings subtract a common offset before comparing.

A choice is inserted as text, so write `({x})**2` to square a negative value.

## Case index

Replay ignores comments. The [CSV exporter](../scicheck/dataset.blood) reads
two kinds of date comments in the collection’s rule files. Use the GitHub timestamps of `bug`
(opened and last closed) and `fix` (merged or committed), in that order.
Write `none` for missing timestamps. Include the second line only with
[evidence for both release dates](data.md#three-different-clocks).

```text
# GitHub UTC: opened | closed | fixed
# Release span: first affected version | YYYY-MM-DD | first repaired version | YYYY-MM-DD
```

See [pandas rolling SEM](../cases/pandas-rolling-sem.case). Name weights in
the rule if the calculation uses them, including unit weights.

## Python

Save as `dot.case` and run `"$SCICHECK" check dot.case`. The two groups give 64 combinations, 32 selected, zero broken.

```case
name: dot-order
language: python
rule: swapping the factors preserves a scaled dot product
scope: length-two lists of small positive integers
units: dimensionless
tolerance reason: all products and sums are exact integers
setup: dot = lambda x, y: sum(a*b for a, b in zip(x, y))
group: small | 2
group: large | 3
sizes: 2
each x: 1 | {top}
each y: 1 | 2
one scale: 1 | 2
distinct x: 2
result: {scale} * dot({x}, {y})
reference: {scale} * dot({y}, {x})
example: small | dot([1, 2], [2, 1]) | 4
example: large | dot([1, 3], [2, 2]) | 8
example source: by hand, 1×2 + 2×1 = 4 and 1×2 + 3×2 = 8
```

## C++17

Save this intentionally faulty header as `include/reading.hpp`.

```cpp
inline double midpoint(int a, int b) { return (a + b) / 2; }
```

Save as `midpoint.case`.

```case
name: midpoint
language: cplusplus
under test: reading.hpp
setup: #include "reading.hpp"
one a: 1 | 2
one b: 1 | 2
result: midpoint({a}, {b})
reference: ({a} + {b}) / 2.0
rule: the midpoint equals half the sum
scope: integer readings of one or two
units: metres
tolerance reason: halves are exact in binary
example: unequal | midpoint(1, 2) | 1.5
example source: by hand, three divided by two
```

Run this command from the project root. Two of four inputs break the rule and the check exits 1. Change `/ 2;` to `/ 2.0;` in the header and rerun the check. Expect exit 0.

```text
"$SCICHECK" check midpoint.case --flag -Iinclude
```

## Replay only

| Key | Meaning |
|---|---|
| bug | Link to the reported bug. |
| fix | Link to the fix. |
| toolchain | Value for the language's installation or run command. |
| run * | `environment broken\|holds [version]` gives an expected outcome. Replay also requires explicit sizes. |
| prepare * | Additional installation command following the language's steps. |
| probe * | `label \| expression \| answer …` compares exact output text with one answer per run. |
| own tests | Target in the project's test suite. |
