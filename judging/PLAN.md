# Plan: do our facts help to judge a numerical warning?

Written before any warning was selected. Later changes go in a section "Changes to the plan" with the reason and what was known at that time.

A test fails and shows two different numbers. Is it a real error or a false alarm? We ask fresh AI models, with and without the facts that scicheck asks for. Models stand in for people here. The result says nothing direct about people.

## Warnings
The maintainers' decision is the measure, not our opinion.
- **Real errors:** issues about a wrong number that maintainers confirmed and fixed. Target 12.
- **False alarms:** issues about a supposedly wrong number that maintainers closed as expected, documented or ordinary rounding. Target 12.
- Sources: NumPy, SciPy, pandas, xarray, scikit-learn, Astropy, statsmodels and Dask. Created after 1 September 2026, newest first, taking the first that qualify, at most 4 per project and side. If a side has fewer than 12, go back in time by one month at a time, to 1 June 2026 at the latest.
- Two readers select and sort independently. If they disagree, or the maintainers did not clearly decide, the warning is left out. A bot closing an issue is not a decision.
- Left out: bugs from our collection, and anything we have an open question about.
- The list has a link and a reason for every candidate, also the skipped ones. No text or names from issues are copied.
- With fewer than 8 on a side we stop and say so.

## Three versions of each warning
1. **Test only:** a short failing test with both numbers.
2. **Test and facts:** plus the rule with scope, units and tolerance, a worked answer that does not come from the code, and what the project's existing tests check about this function and what they do not.
3. **Test and free explanation:** plus an explanation of about the same length, within 20%, by the same writer. This separates our format from simply having more text.

The writer sees the failing test and the function's documentation, but not the issue, its answers or the label. Another reader checks the texts for hints other than facts, such as wording that sounds sure or refers to an issue, and for differences in form between the two sides. Texts are fixed and committed before judging.

After scoring, a reader checks the facts in versions 2 and 3 for errors. We report how many were wrong and repair none.

## Judges
Claude Opus 5.6 and GPT-6.3-Astra, in fresh sessions without tools or web. Three sessions per model for each warning and version. With 24 warnings that is 432 answers. A session sees one warning once.

Each answers "real error" or "not a real error", a confidence from 50 to 100, and whether it recognised the issue. Judges are not told how many are real. The prompt is tried on two extra warnings that do not count, then fixed.

A separate check gives the facts without the test, once per model and warning. It is reported and disqualifies nothing, because good facts may well be enough by themselves.

An unreadable answer is asked for once more, then counted as wrong.

## Reading the result, decided now
- **Main measure:** share of right answers in version 2 minus version 1. First average the answers within each warning, then over warnings.
- Warnings from one project are treated as related. The 95% interval draws whole projects again and again (10,000 times). With at most eight projects such an interval tends to be too narrow, so we also flip the sign of the difference per project in all combinations and give that p-value.
- **"The facts help"** only if version 2 is at least 10 points better, the interval stays above 0, and the p-value is below 0.05.
- **"Our format helps"** only if version 2 also beats version 3 by the same three conditions.
- Anything else is "not shown". This many warnings can only show a large effect.
- Also reported: real errors dismissed, false alarms accepted, each model separately, confidence, and the result without recognised issues.
- One run. Nothing is added after seeing results, and the result is published either way.

## Changes to the plan
**26 December 2026, before any warning was selected.** The facts in version 2 now have three parts, so that this trial and a later study with people ask the same question. The third part was proposed as "the reason the old test could miss the error". That is only true for real errors and would give the answer away. It is now a neutral description, in the same form for all warnings:
- It describes the version the warning is about and never mentions tests that were added later.
- It is written from the test files alone, by an agent that does not know the side of the warning.
- Length and detail are similar on both sides.
- Before judging starts, a separate agent guesses the side from this part alone. If it is right in clearly more than half of the warnings (17 or more of 24, the one-sided 5% limit; for 22, 20, 18 and 16 warnings that is 16, 15, 13 and 12), the part is rewritten before judging and both results are reported.

**26 December 2026, after the selection and before any test was written.** Two things the plan did not say:
- Each failing test must really run on Linux with a release from PyPI and show the difference the issue describes. "A small call is possible" was judged by reading only. A warning that cannot be reproduced leaves, and the next agreed one on its side takes its place, if there is one within the limit of 4 per project. Such changes are listed. The lower limit of 8 per side stays.
- The two sides do not come from the same projects: all xarray warnings are real errors and all Astropy ones are false alarms. A judge that goes by the project's name could therefore score well without any facts. This is equal in all three versions, so the difference between them stays fair, but the plain scores say little. We report the score a judge would get from the name alone.

**26 December 2026, while the tests were being written, before any judgement.** Four warnings could not be reproduced on Linux and one issue covered eight topics without a clear decision (`excluded.csv`). The real errors were filled up from the agreed list. The false alarms fall to 10, so the first reader now also reads August, as the plan says for a side with fewer than 12. The second reader had already done so. The two sides need not have the same number.

**26 December 2026, after the first reader's August list.** The readers opened 265 of the same issues and agree on 248. Two false alarms from August bring that side back to 12. NumPy and pandas now also appear on one side only.

**26 December 2026, after the blind guesses and before any judgement.** The part "Existing tests" is left out of versions 2 and 3.
- A first agent guessed the side from this part alone and was right for 18 of 24 warnings. The part was rewritten in one fixed form for all warnings. The rest of the texts also got the changes from the check for hints.
- A second agent guessed from the rewritten part and was right for 20 of 24. Before that guess we had decided not to rewrite a third time and to leave the part out if the limit was reached again.
- The new descriptions no longer say what the failing test does, so the topic alone may give the side away. The failing test shows the topic in all three versions. The difference between the versions stays fair, but the plain scores say little, and a high score for version 1 leaves less room for the facts to help.
- The trial therefore tests a rule and a worked answer. It says nothing about a description of the existing tests.
- One explanation (w23) lost two words, so that all pairs stay within 20% without this part.

**26 December 2026, after the independent review.** We recorded two departures from the plan.
- Selection. The readers screened 997 titles from August through December and opened 316 distinct issues. Contrary to the plan, neither [reader 1](reader-1.csv) nor [reader 2](reader-2.csv) recorded an individual reason for the other 681 titles.
- Judging. Before the run we added a stop after eleven answers remained unreadable on retry. All 480 first replies were readable, so the stop never fired.
