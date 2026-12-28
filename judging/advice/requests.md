# Three ways to ask for a test

**Prediction practice only.** For the fresh trial see the [requests with code](../run/PLAN.md).
Each block below is a complete message
for the same [rolling variance task](../quote/PLAN.md#messages-in-order).
The [rehearsal](../first-line/TRY.md) gives one input in place of the old
test. Only the advice between the task and the reply instructions changes.

| Request | Words in message | Words of advice | Added steps |
|---|---:|---:|---|
| Plain | 126 | 0 | 0 |
| rseng-testing | 269 | 143 | 5 properties and 5 checklist items |
| Ours | 325 | 199 | 6 numbered steps |

We count words separated by whitespace, including list markers.
A single step can ask for several things.

## Plain

```text
Input keys: values (readings), window (integer from 1 through the list length), ddof (integer 0 to 4). Predict the last Series.rolling(window).var(ddof=ddof) value with default minimum periods.
Already tried: values [1,3], window 2, ddof 1.

Without running code, suggest three different further inputs with numerical or missing results. For each, predict the result and explain how you got it. Do not name the prompt, advice or author. Return only a JSON array of three objects with keys input (object), expected (number or specified pair) and reason (1 to 500 characters). No repeated keys. Use flat input lists of length 1 to 16. Use finite numbers of magnitude at most 1e12, null for a missing reading and the string "nan" for a missing result. No code or fences.
```

## Existing guide

```text
Input keys: values (readings), window (integer from 1 through the list length), ddof (integer 0 to 4). Predict the last Series.rolling(window).var(ddof=ddof) value with default minimum periods.
Already tried: values [1,3], window 2, ddof 1.

## Write good tests (F.I.R.S.T.)

Apply these properties to every test:

- Fast: run quickly so feedback is immediate.
- Isolated/Independent: each test checks one responsibility and does not
  depend on the state or ordering of other tests.
- Repeatable: deterministic; same input gives same result regardless of
  environment.
- Self-validating: automated pass/fail, no manual inspection of output.
- Thorough/Timely: cover edge cases and error paths (not just happy
  paths), and write tests at the right time - ideally test-first.

Additional checklist when authoring or reviewing a test:

- Give the test a descriptive name that states what it verifies.
- Verify one condition per test.
- Use inputs whose correct output you already know.
- Keep tests in a dedicated `tests/` folder, version-controlled and shipped
  with the code.
- Do no harm: tests belong in the test environment, never wired into
  production.

Without running code, suggest three different further inputs with numerical or missing results. For each, predict the result and explain how you got it. Do not name the prompt, advice or author. Return only a JSON array of three objects with keys input (object), expected (number or specified pair) and reason (1 to 500 characters). No repeated keys. Use flat input lists of length 1 to 16. Use finite numbers of magnitude at most 1e12, null for a missing reading and the string "nan" for a missing result. No code or fences.
```

## Our advice

```text
Input keys: values (readings), window (integer from 1 through the list length), ddof (integer 0 to 4). Predict the last Series.rolling(window).var(ddof=ddof) value with default minimum periods.
Already tried: values [1,3], window 2, ddof 1.

Take one function and its existing tests. Skip what does not fit.

1. State what must be true of the result and for which inputs.

2. Which input could make the function go wrong? Check what the tests already cover.
   Try a different kind of input. Choose values that expose a mistake, such as a
   setting different from the default. Try zero and values just below, on and
   just above a boundary. Decide what should happen for empty or missing data.
   If an error is right, check that the call raises that error.

3. Work out the expected number by hand. Try expressing the same input another way.
   If two programs or versions agree, ask what they share. Check at least one
   part of the result independently.

4. How far off could the answer be and still pass? Start with noise-free data
   where you know the exact answer. Allow for rounding in the calculation and
   reference. For an expected zero, set the largest absolute error you would
   ignore in your unit.

5. Check the result in one direction. A round trip can hide two errors that cancel.

6. Compare the number you use, even if the labels look right.

Without running code, suggest three different further inputs with numerical or missing results. For each, predict the result and explain how you got it. Do not name the prompt, advice or author. Return only a JSON array of three objects with keys input (object), expected (number or specified pair) and reason (1 to 500 characters). No repeated keys. Use flat input lists of length 1 to 16. Use finite numbers of magnitude at most 1e12, null for a missing reading and the string "nan" for a missing result. No code or fences.
```

## What the comparison measures

The [prediction rehearsal](../first-line/TRY.md) asks whether adding our text to the plain request
helps these models catch more errors on these cases. We cannot separate
the ideas from the extra words, the checklist format or the effort they
invite. We report the existing excerpt separately. This comparison
cannot rank the full guides.

We use the opening instruction and steps 1–6 of our
[agent instructions](../../docs/test-instructions.md) unchanged.
Steps 7 and 8 require running tests to inspect the outcome and keep
failing examples. We omit those steps and the tool notes.

In our [guide comparison](../../docs/testing-guides.md), Faruk Diblen’s
**rseng-testing** covers both input choice and expected results.
We reproduce its [whole F.I.R.S.T. section](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L83-L104)
(v0.2.0, lines 83–104) unchanged. It pairs edge cases with inputs whose
answers the writer already knows. We leave out the rest, including test
types, prioritisation, automation and the separate
[reference values for scientific pipelines](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L249-L261).
Writers cannot run code. We score predictions and reasons, so directions
about exceptions, naming or storing tests earn no credit.

The [skill text](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/LICENSE-content) is licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [original credits](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/ATTRIBUTION.md) acknowledge adaptations
from EVERSE’s [RSQKit](https://doi.org/10.5281/zenodo.14923573) and the
[Netherlands eScience Center Software Development Guide](https://guide.esciencecenter.nl/).
No endorsement is implied.
