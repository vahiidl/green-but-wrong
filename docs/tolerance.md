# How much error can this assertion hide?

GeoCAT-comp calculates how fast saturation vapour pressure rises with
temperature. Its [old scalar test](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/test/test_meteorology.py#L625-L628)
expects **0.142793 kPa/°C** at 67.55 °F.

## Set a limit from the calculation

Use [FAO 56, equation 13](https://www.fao.org/4/x0490e/x0490e07.htm)
as the [manual](https://github.com/NCAR/geocat-comp/blob/59122e919e1f02db0ee7be24e06f3e506cfe8624/geocat/comp/meteorology.py#L1094-L1126) specifies. Treat its printed constants
as given. At T = (67.55 − 32) × 5 / 9 = 19.75 °C, put D = T + 237.3.

    slope = 4098 × (0.6108 × exp(17.27 × T / D) / D²)
          ≈ 0.142792677692676 kPa/°C

Rounding to six decimal places can cost **0.0000005 kPa/°C**.
To cover rounding and the much smaller calculation error, allow one whole
last place, **0.000001 kPa/°C**, with no relative tolerance.

<details>
<summary>Check the binary64 arithmetic for this input</summary>

For rounding to nearest, use u = 2⁻⁵³ as the relative error limit
for each normal basic operation and decimal conversion. The relative error
in 67.55 grows by less than a factor of two on subtracting 32.
Allowing another u each for subtraction, multiplication and division
keeps the relative error in T below 6u.

Adding positive terms cannot amplify the larger relative error before rounding.
That gives less than 8u in D. The product 17.27 × T is within 9u,
so the quotient is within 20u. Its value is below 1.33, giving
an absolute exponent error below 3 × 10⁻¹⁵.

Allow 10⁻¹² relative error for exp at this argument. This is a
local assumption. At the binary64 argument 1.3269111067885624,
NumPy 2.5.5 gave 3.7693821677200763. Its relative error against
Python's `Decimal.from_float(x).exp()` at 60 digits was below 10⁻¹⁷
on this machine. Here x is that same binary64 argument.
The exponent error adds less than 4 × 10⁻¹⁵ in relative terms.
For this input `D**2` matched `D*D`, within 18u including the input
error. Even with conversion of 0.6108, two multiplies and one divide,
the slope's relative error stays below 2 × 10⁻¹². At a slope below
0.15 that costs less than 3 × 10⁻¹³ kPa/°C. Storing the expected
decimal costs less than 2 × 10⁻¹⁷ more.

</details>

## What passed?

[NumPy’s comparison](https://numpy.org/doc/2.5/reference/generated/numpy.allclose.html)
adds the absolute tolerance to the relative tolerance times the
magnitude of the reference. The old check set only `atol=0.005`,
so it also allowed 0.00001 × 0.142793.

| At 67.55 °F | kPa/°C |
|---|---:|
| Rounding the reference to six places, at most | 0.0000005 |
| Chosen allowance including arithmetic | 0.000001 |
| Full allowance in the old test | 0.00500142793 |
| Error in [v2026.04.0](https://github.com/NCAR/geocat-comp/tree/v2026.04.0) against equation 13 | 0.000069689 |
| Gap from the rounded reference in that release | 0.000070011 |
| Gap from the rounded reference in [v2026.11.0](https://github.com/NCAR/geocat-comp/tree/v2026.11.0) | 0.000000322 |

Both passed the old test. With `atol=1e-6, rtol=0`, only the repair
passed. The [case test](../cases/geocat-vapor-slope.py) uses a different
reference. It differentiates the pressure formula, so it must also
allow for rounding 4098.171 to 4098 in equation 13.

When preparing v1.1, we found limits or comparisons that could hide an
error in 18 of the 49 standalone tests. For example, an absolute allowance of 1e−12 accepted
5.12e−14 for a weighted mean of 1.99e−16. We made the limits scale with
the answer where needed, tightened two other bounds and checked for missing
or misordered results.

## Try your assertion

1. Write down the reference in physical units. How many digits survived rounding?
2. Bound the calculation error at your input, including conversions and library calls.
3. Express the relative allowance in the same units. NumPy adds the absolute
   allowance. `pytest.approx` takes the larger of the two when you set both.
   Try a scientifically important error and check that it fails.
