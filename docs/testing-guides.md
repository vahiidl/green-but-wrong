# Which testing guide covers this kind of miss?

We compared one page from each of **11 outside guides**, including
rseng-testing. Two AI readers scored each page independently. None of
those pages compared error detection or test quality with and without
the advice. Our twelfth row covers the earlier checklist. Its
comparison tested input range alone.

Each row links to the page we read. Pick the column that matches
[how the old check missed the error](../README.md#why-did-the-old-tests-let-it-through).

- **Input** · The check never tried an input that goes wrong. Try a new condition.
- **Expected** · The test accepted the wrong number. Check its reference or tolerance.
- **Observed** · The test never checked the number. Assert the result that matters.
- **Inactive** · A failure was expected or a check was off. Find and rerun it.

**Says it** quotes direct advice. **Only implied** gives our inference.
**Not found** means we could not find it on that page. **Unclear** marks
a disagreement the text did not resolve. Guides have different aims.
We drew both the four columns and our checklist from the same cases.
We would expect our checklist to cover all four. That gives no evidence
that it works better.

| Guide · for whom | Input | Expected | Observed | Inactive | Measured effect? |
|---|---|---|---|---|---|
| [NumPy tests](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst) · people | Says it · Test [“robustness to erroneous or unexpected input”](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst?plain=1#L17-L19) | Only implied [The solver example ties tolerance to machine precision.](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst?plain=1#L280-L282) | Says it [“check the array dtype”](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst?plain=1#L172-L174) | Only implied [The summary counts skips and known failures.](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst?plain=1#L395-L399) | No |
| [SciPy assertion tips](https://github.com/scipy/scipy/blob/2abb38d46c506749707cc1f00302f8106f9c3eb9/doc/source/dev/contributor/writing_test_tips.rst) · people. This page only covers which assertion to use. | Not found | Not found | Only implied [Type-specific comparisons suggest checking the values.](https://github.com/scipy/scipy/blob/2abb38d46c506749707cc1f00302f8106f9c3eb9/doc/source/dev/contributor/writing_test_tips.rst?plain=1#L9-L16) | Not found | No |
| [Astropy testing](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst) · people | Says it · Use Hypothesis [“when there are many possible inputs”](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst?plain=1#L555-L558) | Says it [“check whether any of the figures are now wrong”](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst?plain=1#L730-L736) | Says it · Check the time [“hasn't changed or lost precision”](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst?plain=1#L518-L519) | Says it [“pytest --remote-data=any”](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst?plain=1#L283-L285) | No |
| [pytest skips and xfails](https://github.com/pytest-dev/pytest/blob/eccdf3e55b5701fc05ac7b0361fb377b65b07695/doc/en/how-to/skipping.rst) · people | Unclear [Does a Windows-only marker suggest a test input?](https://github.com/pytest-dev/pytest/blob/eccdf3e55b5701fc05ac7b0361fb377b65b07695/doc/en/how-to/skipping.rst?plain=1#L267-L273) | Not found | Unclear [Does limiting allowed exceptions check the result?](https://github.com/pytest-dev/pytest/blob/eccdf3e55b5701fc05ac7b0361fb377b65b07695/doc/en/how-to/skipping.rst?plain=1#L292-L301) | Says it [“pytest --runxfail”](https://github.com/pytest-dev/pytest/blob/eccdf3e55b5701fc05ac7b0361fb377b65b07695/doc/en/how-to/skipping.rst?plain=1#L354-L361) | No |
| [Hypothesis introduction](https://github.com/HypothesisWorks/hypothesis/blob/bc18770b1f4a9a7a35c5952bd48caf159d1eb9d7/hypothesis/docs/tutorial/introduction.rst) · people | Says it [“Simply call your code with random inputs”](https://github.com/HypothesisWorks/hypothesis/blob/bc18770b1f4a9a7a35c5952bd48caf159d1eb9d7/hypothesis/docs/tutorial/introduction.rst?plain=1#L197) | Only implied [A slower, trusted version supplies a reference in the example.](https://github.com/HypothesisWorks/hypothesis/blob/bc18770b1f4a9a7a35c5952bd48caf159d1eb9d7/hypothesis/docs/tutorial/introduction.rst?plain=1#L201) | Unclear · A [round trip](https://github.com/HypothesisWorks/hypothesis/blob/bc18770b1f4a9a7a35c5952bd48caf159d1eb9d7/hypothesis/docs/tutorial/introduction.rst?plain=1#L193-L195) could miss a wrong intermediate result. | Not found | No |
| [Rust Book on writing tests](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md) · people | Says it · Check the code [“handles error conditions as we expect”](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md?plain=1#L428-L433) | Unclear [Does reversing the rectangles verify the expected answer?](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md?plain=1#L242-L251) | Says it [“Assert that the results are what you expect”](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md?plain=1#L9) | Only implied [The run summary shows how many tests were ignored.](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md?plain=1#L100-L103) | No |
| [rseng-testing](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md) · agents | Says it [“cover edge cases and error paths”](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L93-L94) | Says it · Use [“analytic solutions, published benchmark values”](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L253-L261) | Says it [“report the agreement quantitatively within stated tolerances”](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md?plain=1#L253-L256) | Not found | No |
| [Superpowers test-driven development](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md) · agents. We excluded the separate writing-good-tests.md it recommends. | Says it · Found a bug? [“Write failing test reproducing it.”](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md?plain=1#L319) | Only implied [Writing tests first could keep existing output out of the expectation.](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md?plain=1#L228) | Says it [“Assert on real behavior, never on mock behavior”](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md?plain=1#L218) | Not found | No |
| [Awesome Copilot Vitest instructions](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/instructions/nodejs-javascript-vitest.instructions.md) · agents | Says it [“Ensure tests cover edge cases and error handling”](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/instructions/nodejs-javascript-vitest.instructions.md?plain=1#L22) | Not found | Not found | Not found | No |
| [Awesome Copilot test gap audit](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md) · agents | Says it [“Identify happy paths, failure paths, edge cases”](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md?plain=1#L52) | Unclear [Are stale fixtures the expected values?](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md?plain=1#L61-L62) | Says it [“focused tests that prove behavior with clear assertions”](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md?plain=1#L157) | Unclear [Does logging skipped audit steps reveal disabled tests?](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md?plain=1#L82) | No |
| [pandas contributor guide](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/doc/source/development/contributing_codebase.rst?plain=1#L284-L844) · people | Only implied [An issue can supply the failing input.](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/doc/source/development/contributing_codebase.rst?plain=1#L289-L294) | Unclear [Does building the expected Series separately check its values?](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/doc/source/development/contributing_codebase.rst?plain=1#L686-L692) | Says it [“Use `tm.assert_series_equal(result, expected)`”](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/doc/source/development/contributing_codebase.rst?plain=1#L542) | Says it · For tests “skipped unless you ask for them”, use [`--run-high-memory`](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/doc/source/development/contributing_codebase.rst?plain=1#L792-L797) | No |
| [Our checklist](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md) · people | Says it [“Try zero”](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md?plain=1#L13) | Says it [“Can you get the expected number by hand?”](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md?plain=1#L27) | Says it [“Does it compare the number you use?”](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md?plain=1#L52) | Says it · In the pytest report, [“Look for each of your tests”](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md?plain=1#L65-L68) | [Range only](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md?plain=1#L92) |

The pandas [AGENTS.md](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/AGENTS.md) linked to the guide. Both readers marked all four actions **Not found** in AGENTS.md. It reported no comparison.

For **measured effect**, a demonstration alone does not count.
Our [range comparison](../bench/RESULT.md) found a rolling
variance error in 19 of 20 runs with wide inputs and none with narrow
ones. In a [later rehearsal](../judging/run/), agents caught more old
errors with the current instructions than in earlier plain runs.
We already knew many of the errors when we wrote the instructions,
so this difference does not prove the instructions helped.
Two earlier AI trials did not establish a
benefit from adding [an input question and hints](../judging/first-line/README.md)
or [a rule and worked answer](../judging/RESULT.md). Neither tested the
whole checklist.

## What we read and where we disagreed

We [fixed the original selection and rules](https://github.com/vahiidl/green-but-wrong/blob/989094f5362cee386ebddf96212f9f99cb804193/docs/testing-guides.md)
on 27 December 2026 before scoring. We already knew some guides, including
rseng-testing and our own. We chose public English pages by project and
file name, covering scientific libraries, a test runner, property testing,
a language book, and agent instructions and skills. We have no usage counts.

We read the linked files with inline examples, excluding other chapters,
external code, installation guides and command references. The [NumPy
wrapper](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/source/reference/testing.rst) inserts its entire text from line 7 of the
file in the table. We recorded that exception before scoring. We left
out Django, PyTorch, Ruff and TypeScript instructions to keep one
project-wide agent file alongside the dedicated guides.

On 28 December 2026 we changed the pandas row after a reader objected
that we had skipped the testing guide it linked to. We used the section
from “Test-driven development” through “Running the test suite”
at the same commit. Two fresh AI readers scored it independently under
the original rules without seeing the old row.

We quote rseng-testing by Faruk Diblen under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The collection [credits](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/ATTRIBUTION.md)
EVERSE’s RSQKit and the Netherlands eScience Center Software Development Guide.

Before discussion, the readers agreed on **39 of 48** actions in the
current table (originally 41) and all 12 effect labels. We published only
the final effect labels. Of nine differences,
two have direct instructions. Astropy asks readers to check figures
before replacing reference hashes. The pandas guide gives a command to run tests
skipped by default. Seven questions remain open, including the Hypothesis
round trip we reopened on 28 December. It checks a property but can
[miss the value used](../CHECKLIST.md#the-test-accepted-the-wrong-number).

<details>
<summary>First readings, before checking the disputed passages</summary>

Letters follow the four columns from left to right. S means says it,
I means only implied and N means not found.

| Guide | GPT-6.3-Astra (high) | Claude Opus 5.6 (high) |
|---|---|---|
| NumPy tests | SISI | SISI |
| SciPy assertion tips | NNIN | NNIN |
| Astropy testing | SSSS | SISS |
| pytest skips and xfails | INSS | NNNS |
| Hypothesis introduction | SISN | SIIN |
| Rust Book on writing tests | SISI | SNSI |
| rseng-testing | SSSN | SSSN |
| Superpowers test-driven development | SISN | SISN |
| Awesome Copilot Vitest instructions | SNNN | SNNN |
| Awesome Copilot test gap audit | SISI | SNSN |
| pandas contributor guide | IISS | INSI |
| Our checklist | SSSS | SSSS |

</details>

## Try it on one test

- **Input.** Try an edge case as rseng-testing suggests. If you expect
  an exception, check that the call raises it. For a numerical example,
  give the [smallest value](../cases/numpy-zero-weight.py) zero weight.
- **Expected.** Use a known solution as rseng-testing suggests. For
  [three ordered picks from four](../cases/stan-log-falling-factorial.cpp),
  count 4 × 3 × 2 before taking the logarithm.
- **Observed.** Follow the Rust Book and assert the result you expect.
  For [quantile bins](../cases/pandas-quantile-bins.py), check which bin
  gets the value 1 even if the labels look right.
- **Inactive.** Use pytest’s `--runxfail` to see what an expected failure
  would report. With `strict=True`, an unexpected pass fails the run.
  The [Bayesian ridge prediction check](https://github.com/scikit-learn/scikit-learn/blob/311bf6badd74bb69081eb90e2643f15706d3473c/sklearn/utils/estimator_checks.py#L1559-L1575)
  failed [as expected](https://github.com/scikit-learn/scikit-learn/blob/311bf6badd74bb69081eb90e2643f15706d3473c/sklearn/utils/_test_common/instance_generator.py#L839-L846). Our [test](../cases/3-sklearn-bayesian-ridge.py) checks the slope.
