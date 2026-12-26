# What fresh readers got stuck on

Readers who have never seen this project get a copy of it and one real task.
They write down every place where they get stuck or believe something false.
**All readers so far were AI agents**, so this finds unclear pages. It does not
show that the project helps people. Their reports are not stored here. Problems from real users go first.

| Round | Task | Problem | What we changed |
|---|---|---|---|
| 1 | Add our cases to an own package (Claude) | "Keep the numbers" also kept a tolerance that pandas needs. A wrong rolling standard error passed one check with it | The steps now say to choose your own tolerance |
| 1 | same | The scope describes the library, and was taken for the reader's own function | The steps say the difference |
| 1 | same | Finding a calculation meant reading all 47 rows | The list is sorted by kind of calculation and names the language |
| 1 | same | The commands failed from the root of the repository | The steps say to run them in a folder with only that test |
| 1 | same | The README speaks of 0 and 1, the test used −1 and 0 | The test uses 0 and 1 |
| 1 | Use the checklist on an own function, as a scientist who hardly knows testing (Codex) | A copied test without `test_` in its name was never run, and pytest did not say so | Both pages say it |
| 1 | same | Terms such as "weak oracle", `XFAIL` and `ddof=1` were unknown | The terms are gone, the other two are explained |
| 1 | same | "Outside the count" was read as "not counted" for a case that is counted | Removed |
| 1 | same | The table counted eight later cases, the recount still seven | The recount covers eight |
| 1 | same | Nothing in the list matched the function, and the checklist was hard to find | The steps link to it |
| 1 | Add a case (Codex) | Replay could not start Python installed by uv in a folder of the reader's choice | Repaired |
| 1 | same | Saved logs kept the path of an unusual temporary folder | Repaired |
| 1 | same | "Versions and full results" covered only 39 cases | Links to both parts |
| 1 | same | The guide did not say where the random input method is or where a new row goes | Added |
| 1 | Try your own advice, all steps (Claude) | The page can only measure advice about choosing inputs. The reader's was about the expected number and could hardly score | The page says so first, and the request now demands the call |
| 1 | same | An answer whose own check caught the error scored zero | Such an answer is now shown for a person to judge |
| 1 | same | The plain request found 5 of 12 cases, against 7 in our run. A difference of two is no sign of anything | The page asks for a larger difference and a repeat. The [run](../judging/first-line/repeat/) is stored |
| 2 | Checklist on an own function (Claude) | "Allow what rounding needs" would fail a correct function on noisy data | The page says to test without noise first |
| 2 | same | The pvlib test failed without showing the wrong date | It shows it |
| 2 | same | "State when the rule holds" and Hypothesis were not usable without an example | An example to copy, tried on both pandas versions |
| 2 | same | The opening exercise, the case counts and the trial results changed nothing for the reader | Removed from the checklist |
| 2 | Add our cases to an own package (Codex) | The pandas binning rule fails for whole numbers near 2^53, inside its stated scope | The scope is corrected. A random check found the same independently |
| 2 | same | The list spoke of links in the second column, gave rounded numbers as exact and did not name the p-value method | Corrected |
| 2 | same | The question whether the rule fits came after downloading two versions | It comes first now, and running the versions is optional |
| 2 | Check every claim of the README (Codex) | "The tests did not raise an alarm" sounded like whole test suites | The first sentence speaks of the project's own test for the calculation |
| 2 | same | "19 rules held" although a reviewer broke one of them | The README says so |
| 2 | same | "Five years" rested on four releases | We read the formula in all 38 releases |
| 2 | same | Two tests needed Julia or R on the machine, two Python tests needed git, and one was no pytest test | The first two use Docker, git is named, the last is a pytest test |
| 2 | same | The median error rule fails for 32-bit numbers within its scope | The scope is corrected |
| 2 | same | The README shortened the question we asked the models and did not say that each warning was judged three times | Both are there |
| 2 | Add a case (Claude) | Steps 5 to 8 needed a compiler download, guesses about logs, totals and marks, and a second reader | A contributor sends one test. The rest is ours and is listed as such |
| 2 | same | `BLOOD` could name the compiler, but the build ignored it | Removed. `blood` must be on the PATH |
| 2 | Try your own advice, all steps (Claude) | The script could not read numbers with units and scored a found error as zero | Repaired. Results it cannot read are shown to a person. All 216 scores of our own trial stay the same: its 20 failures were in the answers' code |
| 2 | same | No example of a threshold, "the walkthrough" was never explained, scoring took five minutes in silence | Four is suggested, the run is named, scoring takes about one minute |
| 3 | Check own functions against our cases (Claude) | "Keep the inputs, the right number" sounded like one input. Two wrong functions passed the first input and failed only those in the loop | The steps say to copy every input. The two tests now give a right number for each |
| 3 | same | The rolling variance test tries one earlier reading. The reader nearly concluded that ordinary data are safe | The test and the README link to the open pandas issue about several large readings |
| 3 | same | "Whatever the hour" was read as covering clock changes | The rule names a fixed UTC offset |
| 3 | same | "Counting into bins" has nothing about decimal bin widths | The list says so |
| 3 | Check every claim of the README (Claude) | "The projects have repaired all of them" was read as "right after an upgrade" | The README limits it to the reported errors |
| 3 | same | Two examples with a wrong expected number looked like the usual reason | The README says that a missing input is more common |
| 3 | same | Our tolerance was called "what the library needs", but the replay needed a wider one | Reworded |
| 3 | same | 19 rules that held and 25 changed ones do not add up to 39 | The README says which overlap |
| 3 | same | The results of the first trial took three readings | A small table, now with the third request too |
| 3 | Add a case (Codex) | `pytest.approx` accepts zero for a right number near 10⁻¹⁸ | The guide says to set `abs=0` |
| 3 | Checklist on an own function, as a scientist who hardly knows testing (Codex) | A test without `test_` in its function name was never run, and `-ra` did not show that | The checklist says to use `-ra -v` and look for each test |
| 3 | same | "Allow what rounding needs" and "an error can be the right answer" did not say how | One line of pytest for each, also for an expected zero |
| 3 | same | The example failed as intended, but looked like a mistake. "Every value" sounded like a list to write | The page says what should happen and that Hypothesis picks the values |
| 3 | same | "Copy it and run the two commands" sounded like work for each of ten links | The page says that running them is optional |
| 3 | Look again at the corrected scopes (Codex) | The ridge rule fails for targets near 10⁻¹⁷⁴, inside its new scope | The scope now limits small sizes too |
| 3 | Try your own advice, all steps (Claude) | Step 1 shows the case names before the reader writes the advice, so the advice can lean on the answers | The page says to write it first |
| 3 | same | With a threshold of four, advice must find 11 of 12 if the plain request finds 7. The page did not say how little it can show | It does now, and what a second success would mean |
| 3 | same | No rule for a repaired version that gives no number. "Fresh folder" was unclear, and deleting it may free little space | All three are stated |
| 3 | Check the science of all 47 cases (Codex) | Six scopes still failed at extreme sizes, where a square, product or quotient leaves the range of the number type | One sentence in the list of cases now says this for every scope |
| 3 | same | The two Bayesian ridge fits can stop after a different number of updates and then differ by 1% or more | The scope is corrected |
| 3 | same | Four rows of the list left out a condition: the midpoint for a median, no intercept, the unit of stored predictions, and which number is the reference | Added |
| 3 | Check every claim outside the README against the raw files (Claude) | The page about judging warnings said that a doubt about one label came up after the trial. Both readers had noted it before | Corrected. The page also says now that 681 titles were passed over without a reason |
| 3 | same | The page on the repeated trial left out that advice about expected values found 1 of 12 | Added |
| 3 | same | About twenty sentences described an older state, used a number without a stored run, or named a thing nowhere explained | Corrected or removed |
| 4 | Follow the new contribution guide from a clean copy, Python (Codex) | `check-case` said "Good" for a wrong value with the wrong sign, and the reader took that as ready to send | It shows what the old version said next to the value in the header, and lists what only a person can check |
| 4 | same | The check depended on the reader's own pytest settings | It ignores them |
| 4 | same | The new sentence about number ranges seemed to exclude a case whose old version overflowed | It speaks of the repaired version |
| 4 | same | Unclear whether release candidates count, and where a second link goes | Both are stated |
| 4 | Follow the new contribution guide from a clean copy, Julia (Claude) | `check-case` looked for the wrong number anywhere in the output and found "0.9" in a package version, so a test that never ran got "Good" | It no longer searches. It shows the failing lines for a person to read |
| 4 | same | The Docker image of the example was too old for the new package, and the check showed only a stack trace | The guide says to choose a fitting image, and the check shows the lines with the error |
| 4 | same | Where to write the rule was not stated | In the test and the pull request form |
| 5 | Check own helpers: trimmed mean, weighted median, time zones (Codex) | A case fitted only in part: the reader's median takes the lower middle value. The steps did not say what to do then | Keep the inputs and work out your own right number, with an example |
| 5 | same | The checklist's pytest command needs pytest on the machine, and it gave no hint for choosing inputs where the list has no case | A command that needs only uv, and one line about the points where a function changes |
| 5 | Add a case in C++ or R (Codex) | Nothing stopped or misled this reader. Git's messages hid the failing line | Those messages are left out |

In round 1 the first reader found two errors in their own new code with our
cases, and the third built a working case from a fixed SciPy error.
In round 2 the first reader found an error in their own new code with our SciPy
case: a conversion that lost one unit from very large numbers.

In round 3 the first reader found two errors in their own new code with our cases,
and the third built a working case from a fixed SciPy error. The second
found with the checklist that two readings at almost the same time gave their growth
rate a meaningless number. In round 4 the first reader
built a working case from a fixed scikit-learn error, the second one in Julia. In round 5 the first reader found three errors in
their own new helpers with the project's questions and cases, and the second built a
working C++ case.
