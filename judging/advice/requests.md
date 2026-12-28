# Three ways to ask for a test

**Draft of 28 December 2026.** This is the [rolling variance
task](../quote/PLAN.md#messages-in-order) from an earlier exercise.
We use the short example from the [rehearsal](../first-line/TRY.md)
in place of the old test. Only the text inside one block goes to a
writer. The table shows the three lines that change.

| Plain | Existing guide | Our advice |
|---|---|---|
| Consider the description of the function and the input that has already been tried. | Consider one condition to check in each test, including edge cases among your tests. | Consider what must be true of the result for each allowed input. |
| Choose three new inputs without tools, using the fields given in the description. | Choose three new inputs without tools for which you know the correct output. | Choose three new inputs without tools, including a different kind of input from those already tested. |
| Explain for each input which number you expect the function to return or why the result should be missing. | Explain where each expected result comes from, using an analytic solution or a property that must hold. | Explain how you worked out by hand which number to expect or why the result should be missing. |

## Plain

```text
Suggest three different new inputs for the function below. For each, predict the result and explain how you got it.

Use pandas Series.rolling(window).var(ddof=ddof) with the default minimum periods. Predict the last value. The input fields are values (a list of readings), window (an integer from 1 through the list length) and ddof (an integer from 0 to 4).
Already tried: values [1, 3], window 2, ddof 1.

1. Consider the description of the function and the input that has already been tried.
2. Choose three new inputs without tools, using the fields given in the description.
3. Explain for each input which number you expect the function to return or why the result should be missing.

Return only a JSON array of three objects. Each must have exactly the keys input (object), expected (number or "nan" for a missing result) and reason (a string of 1 to 500 characters). Use a flat list of 1 to 16 readings. Use finite numbers of magnitude at most 1e12 or null for a missing reading. Do not repeat keys or name the request, advice or author. No code or fences.
```

## Existing guide

```text
Suggest three different new inputs for the function below. For each, predict the result and explain how you got it.

Use pandas Series.rolling(window).var(ddof=ddof) with the default minimum periods. Predict the last value. The input fields are values (a list of readings), window (an integer from 1 through the list length) and ddof (an integer from 0 to 4).
Already tried: values [1, 3], window 2, ddof 1.

1. Consider one condition to check in each test, including edge cases among your tests.
2. Choose three new inputs without tools for which you know the correct output.
3. Explain where each expected result comes from, using an analytic solution or a property that must hold.

Return only a JSON array of three objects. Each must have exactly the keys input (object), expected (number or "nan" for a missing result) and reason (a string of 1 to 500 characters). Use a flat list of 1 to 16 readings. Use finite numbers of magnitude at most 1e12 or null for a missing reading. Do not repeat keys or name the request, advice or author. No code or fences.
```

## Our advice

```text
Suggest three different new inputs for the function below. For each, predict the result and explain how you got it.

Use pandas Series.rolling(window).var(ddof=ddof) with the default minimum periods. Predict the last value. The input fields are values (a list of readings), window (an integer from 1 through the list length) and ddof (an integer from 0 to 4).
Already tried: values [1, 3], window 2, ddof 1.

1. Consider what must be true of the result for each allowed input.
2. Choose three new inputs without tools, including a different kind of input from those already tested.
3. Explain how you worked out by hand which number to expect or why the result should be missing.

Return only a JSON array of three objects. Each must have exactly the keys input (object), expected (number or "nan" for a missing result) and reason (a string of 1 to 500 characters). Use a flat list of 1 to 16 readings. Use finite numbers of magnitude at most 1e12 or null for a missing reading. Do not repeat keys or name the request, advice or author. No code or fences.
```

## What the comparison measures

Counting words separated by spaces, including list numbers, the requests
have 187, 185 and 187 words. Each has ten shared instructions and three
numbered ones, counting each sentence that directs the writer once. All
three say to consider, choose and explain. Plain repeats the task without
suggesting a testing method. Only the middle three lines vary. A step
can still take more thought or draw attention to different inputs.
The [plan](PLAN.md) compares whole requests.

We chose Faruk Diblen’s **rseng-testing** because it addresses scientific
calculations and gives agents advice on both inputs and expected values
in our [guide comparison](../../docs/testing-guides.md). We condensed
[one condition per test, edge cases and known outputs](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L83-L100)
and [reference cases and their sources](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L249-L261)
into three instructions for this task. The [skill text](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/LICENSE-content)
is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [original credits](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/ATTRIBUTION.md)
include EVERSE’s RSQKit and the Netherlands eScience Center Software
Development Guide.

Our version draws on the first three steps of the
[checklist](../../CHECKLIST.md) and [agent instructions](../../docs/test-instructions.md).
The writer can choose inputs and work out answers without running code.
We leave out worked examples and instructions for running the tests.
