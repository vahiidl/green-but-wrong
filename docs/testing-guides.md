# Which testing guide covers this kind of miss?

## How we chose the pages · 27 December 2026

We fixed this list from project and file names before reading for this
comparison. We already knew our checklist and some sources, including
rseng-testing. Use one public English file per guide, from a project's
own documentation, contributor instructions or a published skill collection.
We chose scientific libraries, a test runner, property testing, a language
book and agent instructions for writing and reviewing tests. Publication
in these projects is evidence of intended use. We have no usage counts.

The list below fixes the versions and the entire reading scope, including
inline examples. Exclude linked files and external code includes. Keep a
page even if it says little about testing. Leave out installation guides,
tool command references and other chapters. We left out Django, PyTorch,
Ruff and TypeScript instructions to keep one project-wide agent file
(pandas) alongside the dedicated guides. This is a selection, not a survey.

- [NumPy · testing.rst](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/source/reference/testing.rst)
- [SciPy · writing_test_tips.rst](https://github.com/scipy/scipy/blob/2abb38d46c506749707cc1f00302f8106f9c3eb9/doc/source/dev/contributor/writing_test_tips.rst)
- [Astropy · testguide.rst](https://github.com/astropy/astropy/blob/859c5de8489f6e115d2672aff21be24dacd377b3/docs/development/testguide.rst)
- [pytest · skipping.rst](https://github.com/pytest-dev/pytest/blob/eccdf3e55b5701fc05ac7b0361fb377b65b07695/doc/en/how-to/skipping.rst)
- [Hypothesis · introduction.rst](https://github.com/HypothesisWorks/hypothesis/blob/bc18770b1f4a9a7a35c5952bd48caf159d1eb9d7/hypothesis/docs/tutorial/introduction.rst)
- [Rust Book · ch11-01-writing-tests.md](https://github.com/rust-lang/book/blob/0dc9b6b273e51160f839868c1b8287a4e4221cec/src/ch11-01-writing-tests.md)
- [rseng-testing · SKILL.md](https://github.com/fdiblen/rseng-agent-skills/blob/7bb48e306911d8ff3daf19802e4d0d7dd30eba98/skills/rseng-testing/SKILL.md)
- [Superpowers · SKILL.md](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md)
- [Vitest instructions · nodejs-javascript-vitest.instructions.md](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/instructions/nodejs-javascript-vitest.instructions.md)
- [Test gap audit · SKILL.md](https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/test-gap-audit/SKILL.md)
- [pandas · AGENTS.md](https://github.com/pandas-dev/pandas/blob/e398c4f39b69f77267604d3497d8a5d25175c459/AGENTS.md)
- [Our checklist · CHECKLIST.md](https://github.com/vahiidl/green-but-wrong/blob/0007548bd9620e8829cff51ba8f83494025264b1/CHECKLIST.md)

**Scope correction before scoring, 27 December.** NumPy's seven-line
file inserts its whole page from [TESTS.rst](https://github.com/numpy/numpy/blob/0eb560c6dffac4213394427ca40b6fa82ed58535/doc/TESTS.rst).
Use that text starting at line 7, as the directive specifies.

## How to read each cell

Two AI readers independently use the same files. Apply these tests to
each file, including ours.

- **Input.** Choose an input or condition that could expose a missed error.
- **Expected.** Check that the expected value itself is right, for example
  with an independent calculation or a justified tolerance.
- **Observed.** Assert the relevant result or property so a wrong value
  cannot slip past a check of something else.
- **Inactive.** Find, run or fix skipped, disabled or expected failures.

**Says it** requires an explicit instruction on that action and a short
quote. **Only implied** needs a specific example or related instruction
and one stated inference. **Not found** means no such passage on that
page. General advice to test more or run the suite alone earns no mark.
Record the intended audience. Mark a measured effect only if the page
reports a measured change in finding errors or test quality with that
advice, with a comparison. A demonstration alone does not count.

Report exact agreement before discussion on the four actions. Where
labels differ, use **unclear** unless a quotation settles the action.
No totals by guide. These pages serve different purposes.
