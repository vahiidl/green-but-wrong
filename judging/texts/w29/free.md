For 1448 copies of one number the exact average is the number itself. Subtracting it leaves zeros throughout. With one degree of freedom deducted the divisor is 1447, so the sample standard deviation is zero in the original measurement units. A relative margin about zero still requires equality.

An absolute scale comes from the precision of the mean. Around 1.81 one step between binary doubles is about 2.22044604925e-16. A mean displaced by this much leaves 1448 identical squared deviations. Dividing their sum by 1447 and taking the square root multiplies the step by √(1448/1447), giving about 2.22121317522e-16.

Tests compare varying series with NumPy under different divisor choices and check a single observation for a missing result. They omit exact equality for this repeated value.
