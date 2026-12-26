# When a green suite hides a wrong number

Research checked **26 December 2026** against [the prototype](../README.md) at `38ebccc`. The [roadmap](../ROADMAP.md) sets the freeze for 30 December at 12:00 Amsterdam time.

**Give a maintainer one failing assertion they can run in their checkout.** Next to it, show which tests ran, what they asserted, which failures were expected and how the numerical bound was chosen. The closest demand signal comes from a [contributor integrating the Array API suite][df379] who had to reconstruct the exact call from a traceback. [Scikit-learn asks for short reproductions and regression tests that fail before repair][slg]. Demand for another runner is **not verified**.

## Five findings that change the decision

1. **A green exit can conceal detection.** [RESULT](../RESULT.md) counts 22 marked cases among 28 ordinary agent runs and warns that some logs are pending. [pytest already exposes the reasons][ndd]. [Our parser](../scicheck/results.blood) calls strict unexpected passes “mended”. [Our summary](../scicheck/main.blood) can omit missing files from the paired count. A change of status alone cannot tell us which assertion failed.
2. **The closest competitor is often inside the project.** [Scikit-learn checks integer weights against repeated rows][slec] and [registers expected failures][slxt]. The [Array API suite][df] runs across implementations. Try an existing check first and document the gap, such as a missing dtype or independent reference.
3. **Automation already reaches well beyond generation.** [Ghostwriter emits equivalence tests][hc], [GeMTest renders paired runs][gem], and [Skills-4-SE stores both calls and outputs][bdy]. A fair comparison supplies each the same rule, inputs and time. A second experiment can measure who can devise the rule unaided.
4. **Agreement can hide a shared error.** [Our comparator](../scicheck/case.blood) accepts paired NaNs. [NumPy exposes a switch for that][npac]. [NIST supplies exact answers for difficult data][nistf]. Put an independent worked value and a domain restriction alongside each relation.
5. **Check the result by hand.** A [fest user][fest13] made a reported surviving change by hand and saw tests fail. A [SWT-Bench user][swt40] saw errors even with reference patches. Reproduce the individual assertion on both revisions and run a clean control before calling a result confirmed.

## Reading the comparisons

This review covers 41 tools, components and datasets. I did not install, execute or benchmark the products. Each linked tool or manual covers the capabilities, setup and output in its row. Licence labels refer to the linked code or material as observed on **26 December 2026**. Separate model charges, dataset rights and third-party project licences are outside those labels. Setup lists required steps. I did not time them. Language lists give verified examples and may be incomplete.

The tables distinguish downstream use, authors' examples and first-hand reports. A report is evidence that someone tried a workflow or raised a concern. It does not establish prevalence, independent adoption or a defect in the current release. Some reports disclose agent assistance. “Not verified” means the inspected sources did not establish the fact. I compared each tool with [our ordered grid](../scicheck/case.blood), [two-number Python adapter](../languages/python.language), [C++ adapter](../languages/cplusplus.language) and [reporter](../scicheck/main.blood). The survey does not establish who was first or which tool detects more faults.

## Generating inputs and checking relations

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [Hypothesis][hyp] for Python, [MPL-2.0][hc]. Install with pip and supply a property and [strategies][hps]. | Generates and simplifies failing inputs. Prints a concrete falsifying call. NumPy strategies cover arrays, shapes and dtypes beyond a fixed grid. | [Array API tests][df] use it extensively and warn that expected failures can be flaky. A [pytest debugger user][hyp4996] landed in the wrapper before the test body. |
| [Hypothesis Ghostwriter][hc], same licence, generated fragments CC0. Install the CLI extra and Black, then point `hypothesis write` at Python functions. | Emits editable pytest or unittest source for equivalence, round trips, binary laws and other patterns. Useful for comparing implementations. | A [matrix multiplication user report][hyp4303] exposed missing NumPy strategy imports. The manual warns of placeholder strategies. A generated property still needs scientific review. |
| [GeMTest][gem], MIT. Install with pip. Register source data, transformation, relation and Python function under pytest. | Runs source and follow-up cases. Offers console and HTML reports with optional input/output visualisation. One relation can cover multiple implementations. | The authors [apply five relations to linear solvers][gst]. The relation and any visualiser are user work. Independent use and [user complaints][gemi] not verified. |
| [QuickCheck][qc] for Haskell, [BSD-3-Clause][qcl]. Add the dependency and specify a property and generators. | [Failure records][qcs] include case, seed, size and shrink count. Can replay or limit shrinking. | [Haskell containers tests][qcc] import QuickCheck. [A build user][qc438] hit old GHC compatibility errors. Seed replay across versions is expressly unsupported. |
| [SmallCheck][small] for Haskell, [BSD-3-Clause][sml]. Add [the package][sma], choose a depth and define series for custom types. | Enumerates finite cases by construction depth and [prints failures and counts][smc]. Typed series generalise our list grid. | A [user defended exhaustive small cases and direct series access][small58] after the README called the library largely obsolete. Depth bounds what was checked. |
| [fast-check][fc], MIT. Add a JS/TS development dependency with npm and call `fc.assert` in the test runner. | Shrinks to a counterexample and prints a seed and path, useful for replaying a generated failure. | A [typed-array user][fc6532] observed no non-canonical NaNs. Sampling NaNs does not establish coverage of bit patterns. |
| [RapidCheck][rc], BSD-2-Clause. Build and link C++11 code with CMake. | Generates and shrinks C++ arguments, including stateful command sequences. Reports inputs, the failed expression, test and shrink counts. | A [GoogleTest integration report][rc338] shows suite setup can depend on test order with fixture properties. Check fixture execution before trusting results. |
| [PropCheck.jl][prop], MIT. Add the Julia package and supply a property and generator. | [Logs and shrinks counterexamples][propd] using integrated generators. Gives a native Julia value to inspect. | A [user wrote a wrapper for non-Boolean failures][prop15]. Historical report. The README says maintenance only and recommends Supposition. |
| [Supposition.jl][snk], EUPL-1.2. Add [the Julia package][fg] and use `@check` with Test. | Targeted and error-based shrinking plus replay of stored examples. Reports counterexamples within test sets. | [A quadrature user][sme] lost an example to a timeout during shrinking. [An agent-assisted report][snk85] describes a printed failure and green run on Julia 1.10, with different behaviour on 1.11+. Check the process status as well as output. |

**Scientific precedent.** The [SWMM and PEST study][swmp] examined improved, unchanged and worse fits, then investigated causes. [A second study][swfm] drew relations from modelling questions on user forums. This suggests a practical way to source rules before seeing fixes. Keep exploratory observations separate from prespecified expectations.

## Mutation testing

A mutant is an intentional code change. If the suite still passes, the change survived. It may preserve behaviour or the relevant test may never have run. Compare [Stryker's status definitions][muttest] and [this manual replay][fest13]. We should keep these outcomes separate from wrong numbers on unchanged code.

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [mutmut][mut], BSD-3-Clause. Install with pip in a Python pytest project, select source paths and run. | Selects tests and lets the reviewer apply changes. Counts survived, killed, no tests, timeout and suspicious outcomes separately. Exports HTML. | An [import-time table example on 3.8.1][mut641] was reported as surviving despite a checking test. Current docs classify code run only on import under no tests. |
| [Cosmic Ray][cr], MIT. [Install with pip][crd], configure Python modules, test command and timeout in TOML. Create a baseline and SQLite session. | Resumes pending mutations and displays session progress and survivors through `cr-report`. A reviewer can inspect an unfinished run. | [A package tester with about 70 survivors][cr596] wanted to retry just those to avoid hours of reruns. Resuming pending work and retesting survivors are separate needs. |
| [fest][fest], Apache-2.0. Install the Rust CLI via pip with pytest and pytest-cov for Python targets. | Parallel workers, resumable sessions, text, JSON and standalone HTML reports. | [An acidica experiment][fest13] found a reported survivor that failed under manual application. Require a second run before blaming the assertion. |
| [StrykerJS][str], Apache-2.0. [Initialise with npm][srg] and select a runner for [JS or TS][strd]. The same site lists separate .NET and Scala products. | [HTML and JSON reports][strcfg] distinguish [uncovered, surviving and invalid changes][muttest]. [Incremental mode][strinc] reuses earlier results. | [Vitest integration report][str6416] shows how a computed import can drop a covering test and leave a false survivor. Scope here is the JS engine. |
| [PIT][pit], Apache-2.0. Configure [Maven][pitq] with test and target classes. Current project notes require Java 17 to run PIT. | JVM mutation testing with HTML reports, history reuse and configurable failure thresholds. Can exclude uncovered changes from a strength measure. | A [Java record example on PIT 1.25.8][pit1487] reported 100% despite two untested branches filtered from mutation. Always show the denominator. |
| [Mull][mull], Apache-2.0. [Rebuild C/C++ with a version-matched Clang plugin][mulls] and run the test executable under Mull. | [Source-line warnings with operator changes, SQLite, HTML and CI annotations][mutd]. Can aggregate several binaries. | A [ccache user][mull1104] reported an incomplete full run after a changed-files run. [A request for the killing test ID][mull1239] illustrates the gap between binary and assertion. |

## Numerical checks, reference answers and reproducibility

These tools answer different questions. Variation under rounding is a lead. A frozen output guards against change. Only a justified reference or invariant tells the reviewer why a particular result violates the intended science.

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [Verificarlo][ver], Apache-2.0 with LLVM exceptions. Use its image or rebuild C, C++ or Fortran under the compiler wrappers. Choose a backend and repeat. | Perturbs floating-point operations. [CI probes][vfc] plot distributions, significant digits and trends. Can locate unstable branches. | [DeepGOPlus researchers][vrpaper] used the instrumented Python interpreter but could not recompile MKL. A [precision-exploration report][ver221] describes plots missing after partial exploration. Sensitivity alone cannot identify the correct answer. |
| [Fuzzy][vrapp], [Apache-2.0 with LLVM exceptions][fuzzyref]. Choose a CPU-compatible container and select instrumented Python, NumPy, SciPy or native libraries. | Switch particular libraries between ordinary and stochastic builds. Compare repeated outputs and retain a seed. Helps localise sensitivity without compiling the entire stack. | [DeepGOPlus study][vrpaper] used Fuzzy. [A NumPy user][vci34] reported a power operation problem in an old image. Compare against a control. |
| [Verrou][vrou], GPL-3.0. Install a matching Valgrind build and run the executable under it. Works at binary level, including a [Python interpreter example][vroudocs]. | [Random rounding, operation counts and cancellation diagnostics by source line][vroudocs]. Can investigate an existing binary. Debug information helps locate the operation. | [DeepGOPlus researchers][vrpaper] used Verrou as well as Verificarlo. A [user testing cancellation mode][vrou28] saw noise at legitimate exact zeros such as `x/x − 1`. A warning needs domain context. |
| [Herbie][herb], [MIT][herl]. Install Racket and the package or use [the web interface][her]. Supply a floating-point expression in FPCore, with its domain. | Suggests rewritten expressions and [reports sampled accuracy and speed][her]. Offers a candidate repair for a local calculation. | An [FPBench author][herb1740] reported different improvement for two forms of log-softmax in 2.3. Sampled improvement cannot certify a whole program. |
| [CADNA][cadpaper]. Change declarations and I/O to use stochastic types in [C, C++ or Fortran][cadcpp]. Current distribution, licence, price and installation steps **not verified**. | Estimates round-off propagation probabilistically and flags run-time instabilities. Tracks uncertainty within computations. [Authors describe how to interpret the output][cadpaper]. | [ODE researchers][cadpub] compared ordinary and stochastic arithmetic in collocation examples. Source changes are required. Current user tracker and complaints **not verified**. |
| [mpmath][mp], BSD-3-Clause. [Install][mpinstall] in Python and select [working precision][mps] explicitly. | Returns high-precision numbers. A host test must compare them. [SciPy][sciuse] uses it for special functions and reports assertion differences. Useful when both ordinary implementations could round the same way. | [SciPy's test module][sciuse] documents thread constraints. A [50-digit calculation][mp1300] reportedly lost a small contribution. More working digits alone cannot certify a reference. |
| [NumPy `assert_allclose`][npac], [BSD-3-Clause][numl]. Use in an existing Python test, specify absolute and relative tolerances. | Reports array mismatches. Strict mode checks shape and dtype. `equal_nan` is explicit and defaults to true. More diagnostic control than a scalar comparison. | [SciPy][sciuse] uses it for reference checks. A [uint8 report][num21768] found that the verdict was correct while displayed differences wrapped. Check both verdict and explanation. |
| [pytest-regressions][reg], MIT. [Install the plugin and numeric extras][rgi]. Record and review [reference files][rd] for Python fixtures. | [Per-column tolerances and numeric comparisons][regd] give expected/obtained differences and keep a baseline under review. | A [simulation-data request][reg93] asks for signed and percentage change. [A mixed-column user][qrg] combined fixtures. A bad first answer can become the baseline. |
| [pytest-arraydiff][tst], [BSD-2-Clause][tl]. Install with NumPy and pytest, decorate Python tests, generate and verify reference arrays, then enable comparison. | Compares saved arrays including FITS with absolute and relative tolerance diagnostics. Retains the full scientific output. | A [cliff erosion test user][tst20] saw a missing reference under coverage. The README warns a normal run can execute without comparing arrays. |
| [ReproZip][zip], BSD-3-Clause. Install the Linux tracer, trace a command and pack its dependencies. Use reprounzip or an appropriate backend to replay. Language independent at the process boundary. | Produces a portable `.rpz` experiment archive. Captures dependencies beyond our package pins. No built-in scientific verdict verified. | A [PCA and t-SNE user][zip388] reported a hang during tracing. Packing is Linux-only. Review captured files before sharing. |

## Scientific validation already in use

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [Array API tests][df], MIT. Fetch the suite with its specification, install Python dependencies, select `ARRAY_API_TESTS_MODULE` and run pytest. | Hypothesis-driven checks of shapes, types and values across implementations. Per-library skip and expected-failure files. A ready-made selection of scientific rules. | [NumPy integration experience][df379] describes reconstructing a failing `repeat` call. [Maintainers track expected-failure friction][df381]. Dependencies between operations can obscure the cause. |
| [scikit-learn estimator checks][extra], BSD-3-Clause. Pass a Python estimator to [`check_estimator`][slc] or parameterise pytest. | [Checks repeated rows and integer weights][slec]. [Callbacks][slc] expose exceptions, status and expected failures across an estimator family. | [Used by scikit-learn's own suite][slxt]. [Issue 16298][extra16298] tracks real failures and uncertainty about stochastic estimators. With `on_fail` set to warn or None, inspect results explicitly. |
| [SciUnit][sci], MIT. Install with pip. Wrap the model, expose capabilities and supply an observation and Python test. | A test judges a prediction and returns a score object. [NeuronUnit][nunit] compares simulated channel curves with experimental data and handles units. | [NeuronUnit][nunit] is a concrete downstream application. A [trace-fitting report][sci172] questions ratio scores for opposite signs. The score needs as much justification as our tolerance. |
| [NIST Statistical Reference Datasets][nstd]. Read a data file and write the comparison in any language. [General rights guidance][nn] found. Dataset-specific redistribution terms or price **not verified**. | Certified answers independent of the program. [NumAcc4][nistf] has 1,001 observations, mean 10000000.2 and sample standard deviation 0.1 with denominator n−1. The caller reports the difference. | [SciPy's ANOVA tests][ns] use NIST data. A finite set covers only the named statistics. User issue tracker and complaints **not verified**. |

**Worked review.** On [our xarray case](../cases/1-xarray-weighted-mean.case), two values of 1 with weights 1 and 255 have mean (1 + 255) / 256 = 1. This check is independent of the widened call. [The recorded broken result](../RESULT.md) is NaN. A zero total weight is outside that calculation's domain. Report the exclusion count or specify its own expected outcome. Do not silently add such pairs to the evidence for invariance.

## Bug collections and evaluation

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [BugsInPy][bugs] for Python. Clone and build the container or prepare dependencies, then check out, compile and test a bug ID. Licence **not verified**. [An explicit licensing question][bugs94] remains relevant to reuse. | [Per-bug metadata][bl] names the interpreter, both revisions and the test file. [Runner][bpy] captures pytest or unittest output. More reusable checkout metadata than a hand-selected example. | A [pandas-12 user][bugs67] could check out and compile but hit a missing extension on the fixed side. Exclude such infrastructure errors from numerical counts. |
| [Defects4J][def], MIT infrastructure for Java. Set up Java 11, Perl dependencies, timezone and the project database. | Tracks active and deprecated faults with triggering tests, filters flaky tests and [prints failing classes or methods][dl]. A case can be retired without losing its history. | A [benchmark user challenged Math-29][def668]. Record the objection. The entry's validity is unresolved here. JVM version can alter results. |
| [SWT-Bench][swt], MIT harness. Install the Python environment and Docker. Provide predictions or gold patches and a run ID. | [Authors evaluate issue-informed test generation][swtp] on real repositories. Harness reports resolution and coverage with per-run results. Can also score standalone scripts by exit status. | A [Verified user][swt40] reported 12 unresolved and two errors on gold. [A cache report][swt57] questions reuse across environments. Supplying the issue changes the task compared with blind detection. |

## Review agents, skills and generated tests

Read as source only. The skills below describe intended workflows. An example in a README is weaker evidence than a downstream test. Model and hosting prices **not verified**.

| Tool, licence and setup | What the reviewer gets and where it goes further | Use evidence and limits |
|---|---|---|
| [pytest][nd], MIT. Install in the Python test environment. Request [extra status output][ndd] and [JUnit XML][jdoc]. | Shows skip, expected failure and unexpected pass with reasons. Strict unexpected passes fail the suite. [Exit code 5][esc] means no tests collected. This is the native evidence source for an agent audit. | [Our adapter](../languages/python.language) uses it. [A user reports repeated output for skips][nd15761]. [A float16 example][nd15767] challenges approximate equality. XML alone may omit intent. |
| [Trail of Bits property-based-testing][sks], [CC BY-SA 4.0][skill]. Load the skill and review guide in an agent. Examples span Python, JS, Rust and Java frameworks. | [Severity-ranked findings][trb] for tautologies, excessive filtering, reimplementations and missing assertions. Audits the test's logic even without a known fix. | The authors give review examples. A rubric alone cannot validate a scientific premise. Independent use and [skill-specific complaints][skt] **not verified**. |
| [Skills-4-SE metamorphic test generator][mets], [Apache-2.0][met]. Feed JSON cases to a Python driver for Python, JS, compiled Java or executables. | [Source][bdy] generates follow-ups and records both inputs, outputs, anomalies and rule violations in JSON. Reusable transformations across languages. | Author examples only. Permutation can sort list outputs before comparing, hiding order errors. Exit status follows violations, so inspect anomalies separately. Independent use and [complaints][meti] **not verified**. |
| [Airfoil geometry validation][airs], [MIT][air]. Load the skill with coordinates and physical conventions. No implementation language prescribed. | Requests an accept/reject decision, transformation history and error in chord units. Covers rotation, scale, reversed order and physically meaningful gaps. | Author worked example linked in [the skill][airs]. Valid geometry cannot establish aerodynamic accuracy. External use and [complaints][airi] **not verified**. |
| [mutantswarm][sws], [MIT][swarm]. Install its package and agent plugin with a passing Python pytest suite and mutmut. | Verifies new tests against the original and survivors. Keeps qualifying tests and records a receipt plus discarded work. | [Authors report a Copilot CLI shop demo][swr]. Equivalence remains a judgement. Requiring a pass on the original can discard the very regression test we want. External use and [complaints][swarmi] **not verified**. |
| [agent-mutator][ag], MIT. Install CLI, give it source, tests and a runner for Python, JS/TS or Rust. | [Skill][ags] narrows to a function, gives survivors IDs and returns JSON with operator, location and timeout counts. Supports a focused rerun loop. | Author examples only. The skill warns against concurrent in-place changes. A mutation score is not a probability of catching real bugs. External use and [complaints][agi] **not verified**. |
| [Qodo Cover, formerly Cover Agent][qgs], AGPL-3.0. Install CLI, configure model access, source and test paths, test command and coverage XML. Python and Go examples. | Generates test source and runs it against a coverage target. Can extend an existing test file. Coverage improvement alone leaves the numerical assertion unjudged. | [A C++ user][qref] reported trouble including context files. This demonstrates an attempt. Full C++ support **not verified**. |
| [PR-Agent][prreal], MIT. Configure a provider and model with CLI or CI. Reviews repository diffs across languages. | [Prompt schema][pragent] optionally asks whether relevant tests changed and can surface failed tests in CI artifacts. Gives a PR-level review before replay. | A [local Python reproduction with a mock model][pr5381] showed omitted diff content after a symlink change. That tests prompt construction only. A yes/no answer cannot establish assertion quality. |
| [Pynguin][pgt], MIT. Install with pip in isolation and select a Python module, project and output path. | [Can export pytest and select assertions by mutation analysis][pmk]. Generates test programs for a module without requiring a hand-authored grid. | [ROS users][pgt56] reported low coverage and an unhelpful vehicle test. The README warns of arbitrary execution and experimental interpreter support. |

## What to leave out

- **No new shrinking engine, mutation engine or floating-point instrumenter.** Use [Hypothesis][hyp], [RapidCheck][rc], [mutmut][mut], [Mull][mull] and [Verificarlo][ver] as comparators where the build fits. Retain the grid when exact finite coverage matters.
- **No automatic approval of snapshots or generated assertions.** [pytest-arraydiff][tst] asks for manual reference checks. [Trail of Bits][trb] shows why repeating the implementation can pass forever.
- **No hosted agent launcher, public leaderboard or universal container packer for this freeze.** [Pynguin][pgt] documents execution risk. [SWT-Bench][swt40] shows reference runs can fail. [ReproZip][zip] already addresses environment capture. Accept recorded results and document trust boundaries.
- **No blanket rejection of expected failures.** [Real estimator suites][slxt] record them intentionally. Count acknowledgement, a failing assertion, an infrastructure error and an untested path separately.

## Ranked work for this project

My estimates assume [Blood-only implementation and existing adapters](../CONTRIBUTING.md). Small means roughly half a day or less, medium one to two days, large several days or more including tests. **Yes** applies to the bounded version described, using existing project work where available. Prioritise 1–3 as one demonstration. Do not promise every row by the [freeze](../ROADMAP.md).

| Rank and user problem | Demand and precedent | Decision, size and freeze | How to prove it |
|---|---|---|---|
| **1. Show what happened to each test.** A green run can include an expected failure, an unrun test or an unrelated exception. | [Array API maintainers][df381], [pytest][ndd] and [estimator checks][slc]. [Our parser](../scicheck/results.blood) merges errors with failures. | **Build** a short table and matching machine records from existing reports. Preserve ID, assertion or error, reason, exit and remaining failures. **Medium. Yes** for pytest plus existing C++ status lines. Label missing detail unknown. | Replay fixtures for skip, xfail, strict and ordinary XPASS, unchanged failure, setup error, absent report and duplicate ID. Compare with native summaries. Unknown or missing observations must never count as a repair. |
| **2. Run one rule in a trusted checkout.** A maintainer needs to know which build was tested. | [Array API module selection][df], [scikit-learn reproduction guidance][slg] and [BugsInPy environment failure][bugs67]. | **Build** one explicit Python interpreter and checkout mode in Blood. Print the resolved import, revision and exact command. Never auto-install case dependencies. **Medium. Yes** for one existing rule if [wave 1](../ROADMAP.md) already supplies the runner. Otherwise defer. | Use two local xarray revisions and a conflicting installed copy. Verify the import path and [recorded probe values](../cases/1-xarray-weighted-mean.case). Reject the wrong copy or missing dependency. |
| **3. Give the reviewer a runnable assertion.** Recreating a traceback loses time. | [Array API reproduction request][df379], [Ghostwriter][hc] and [RapidCheck][rc]. | **Build** a one-example export using the existing generated call. Include the literal input, dtype, expected value, actual value and bound. **Small. Yes** for xarray. General export later. | Run the exported assertion with the project environment alone. It must fail numerically before and pass after. Remove an import to verify the error is distinguished. Time a reviewer reproducing it from the report. |
| **4. Explain when equality is meaningful.** Two wrong calls can agree. | [Ratio-score complaint][sci172], [NumPy][npac], [NIST][nistf] and [airfoil conventions][airs]. | **Build** case notes for units, domain, NaN handling and bound rationale. Reuse existing probes for one independent value. **Small. Yes** for xarray and Boost. A general policy language is out of scope. | Check the constant mean above and [Boost's variance of 1 and 2](../RESULT.md), which is 0.5. Make both paths return the same wrong value in a fixture. The relation passes and the independent probe must fail. Exercise zero weight separately. |
| **5. Preserve each run.** A rerun [removes earlier logs](../scicheck/main.blood). | [SWT-Bench cache report][swt57], [Mull cache report][mull1104] and [Cosmic Ray sessions][crd]. | **Build** separate run directories and a redacted manifest with source, toolchain, rule, exit and evidence paths. **Medium. No** as a full migration alongside 1–3. | Replay twice with one changed dependency, then interrupt a third run. Verify earlier files are unchanged, the partial run is labelled, and no credentials or private paths appear. |
| **6. Check whether the extra review actually helps.** Better tests and warnings cost time. | [Manual survivor check][fest13], [gold failures][swt40] and [our unresolved comparison](../RESULT.md). | **Reuse** upstream tests, Hypothesis or GeMTest and a mutation tool in a preregistered comparison. **Large. No** for a credible held-out result. | Freeze rules, cases, scoring and equal time budgets first. Blind reviewers to fixes. Include benign changes and known broken environments. Count independently reproduced numerical assertions, false alarms, marked cases, timeouts and reviewer minutes per arm. Report inconclusive results. |

[df379]: https://github.com/data-apis/array-api-tests/issues/379
[slg]: https://scikit-learn.org/stable/developers/contributing.html
[ndd]: https://docs.pytest.org/en/stable/how-to/skipping.html
[slec]: https://raw.githubusercontent.com/scikit-learn/scikit-learn/d7914e80432c3d0ae44911ab67b4aeb0e3c2d391/sklearn/utils/estimator_checks.py
[slxt]: https://raw.githubusercontent.com/scikit-learn/scikit-learn/d7914e80432c3d0ae44911ab67b4aeb0e3c2d391/sklearn/tests/test_common.py
[df]: https://github.com/data-apis/array-api-tests
[hc]: https://hypothesis.readthedocs.io/en/latest/reference/integrations.html#ghostwriter
[gem]: https://github.com/tum-i4/gemtest
[bdy]: https://raw.githubusercontent.com/ArabelaTso/Skills-4-SE/4f38503747e0617504bce5329283ef837d375c09/skills/metamorphic-test-generator/scripts/generate.py
[npac]: https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html
[nistf]: https://www.itl.nist.gov/div898/strd/univ/data/NumAcc4.dat
[fest13]: https://github.com/sakost/fest/issues/13
[swt40]: https://github.com/logic-star-ai/SWT-Bench/issues/40
[hyp]: https://github.com/HypothesisWorks/hypothesis
[hps]: https://hypothesis.readthedocs.io/en/latest/reference/strategies.html
[hyp4996]: https://github.com/HypothesisWorks/hypothesis/issues/4996
[hyp4303]: https://github.com/HypothesisWorks/hypothesis/issues/4303
[gst]: https://raw.githubusercontent.com/tum-i4/gemtest-examples/358b2a49c99cb72cb6bf9c6ac9fa40cdff223db1/examples/linalg/test_solve.py
[gemi]: https://github.com/tum-i4/gemtest/issues
[qc]: https://github.com/nick8325/quickcheck
[qcl]: https://raw.githubusercontent.com/nick8325/quickcheck/3d8fe8686024760006ca1ca656cbdd82cd71f11e/LICENSE
[qcs]: https://raw.githubusercontent.com/nick8325/quickcheck/3d8fe8686024760006ca1ca656cbdd82cd71f11e/src/Test/QuickCheck/Test.hs
[qcc]: https://raw.githubusercontent.com/haskell/containers/bdc4448bc0d060f35432c8d3519b964787fbd797/containers-tests/tests/map-properties.hs
[qc438]: https://github.com/nick8325/quickcheck/issues/438
[small]: https://github.com/Bodigrim/smallcheck
[sml]: https://raw.githubusercontent.com/Bodigrim/smallcheck/433ada587bf4ff898031aaa5530c0b7aaab10e3a/LICENSE
[sma]: https://hackage.haskell.org/package/smallcheck
[smc]: https://raw.githubusercontent.com/Bodigrim/smallcheck/433ada587bf4ff898031aaa5530c0b7aaab10e3a/Test/SmallCheck/Drivers.hs
[small58]: https://github.com/Bodigrim/smallcheck/issues/58
[fc]: https://github.com/dubzzz/fast-check
[fc6532]: https://github.com/dubzzz/fast-check/issues/6532
[rc]: https://github.com/emil-e/rapidcheck
[rc338]: https://github.com/emil-e/rapidcheck/issues/338
[prop]: https://github.com/Seelengrab/PropCheck.jl
[propd]: https://seelengrab.github.io/PropCheck.jl/stable/Examples/basic.html
[prop15]: https://github.com/Seelengrab/PropCheck.jl/issues/15
[snk]: https://github.com/Seelengrab/Supposition.jl
[fg]: https://raw.githubusercontent.com/Seelengrab/Supposition.jl/7024b2f0736026994c026fa86132d9e06e824592/Project.toml
[sme]: https://github.com/Seelengrab/Supposition.jl/issues/80
[snk85]: https://github.com/Seelengrab/Supposition.jl/issues/85
[swmp]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7252536/
[swfm]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8129917/
[muttest]: https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/
[mut]: https://github.com/boxed/mutmut
[mut641]: https://github.com/boxed/mutmut/issues/641
[cr]: https://github.com/sixty-north/cosmic-ray
[crd]: https://cosmic-ray.readthedocs.io/en/latest/tutorials/intro/index.html
[cr596]: https://github.com/sixty-north/cosmic-ray/issues/596
[fest]: https://github.com/sakost/fest
[str]: https://github.com/stryker-mutator/stryker-js
[srg]: https://stryker-mutator.io/docs/stryker-js/getting-started/
[strd]: https://stryker-mutator.io/docs/stryker-js/introduction/
[strcfg]: https://stryker-mutator.io/docs/stryker-js/configuration/
[strinc]: https://stryker-mutator.io/docs/stryker-js/incremental/
[str6416]: https://github.com/stryker-mutator/stryker-js/issues/6416
[pit]: https://github.com/hcoles/pitest
[pitq]: https://pitest.org/quickstart/maven/
[pit1487]: https://github.com/hcoles/pitest/issues/1487
[mull]: https://github.com/mull-project/mull
[mulls]: https://mull-project.com/getting-started/setup/
[mutd]: https://mull-project.com/reference/reporters/
[mull1104]: https://github.com/mull-project/mull/issues/1104
[mull1239]: https://github.com/mull-project/mull/issues/1239
[ver]: https://github.com/verificarlo/verificarlo
[vfc]: https://raw.githubusercontent.com/verificarlo/verificarlo/5142c8f7a86106bce1800e433a49ec22c594f175/doc/06-Postprocessing.md
[vrpaper]: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0296725
[ver221]: https://github.com/verificarlo/verificarlo/issues/221
[vrapp]: https://github.com/verificarlo/fuzzy
[fuzzyref]: https://raw.githubusercontent.com/verificarlo/fuzzy/master/LICENSE
[vci34]: https://github.com/verificarlo/fuzzy/issues/34
[vrou]: https://github.com/edf-hpc/verrou
[vroudocs]: https://edf-hpc.github.io/verrou/vr-manual.html
[vrou28]: https://github.com/edf-hpc/verrou/issues/28
[herb]: https://github.com/herbie-fp/herbie
[herl]: https://raw.githubusercontent.com/herbie-fp/herbie/e26d6f61d868a321b2d2daa31b815765d415bf7a/LICENSE.md
[her]: https://herbie.uwplse.org/
[herb1740]: https://github.com/herbie-fp/herbie/issues/1740
[cadpaper]: https://api.archives-ouvertes.fr/search/?q=halId_s:hal-01146486&fl=title_s,abstract_s,uri_s,doiId_s
[cadcpp]: https://api.archives-ouvertes.fr/search/?q=halId_s:hal-01146511&fl=title_s,abstract_s,uri_s,doiId_s
[cadpub]: https://api.archives-ouvertes.fr/search/?q=halId_s:hal-01150604&fl=title_s,abstract_s,uri_s,doiId_s
[mp]: https://github.com/mpmath/mpmath
[mpinstall]: https://mpmath.org/doc/current/setup.html
[mps]: https://mpmath.org/doc/current/basics.html
[sciuse]: https://raw.githubusercontent.com/scipy/scipy/0c90c7b0a1f9e46c569bbce9257b8cf50a92646e/scipy/special/tests/test_mpmath.py
[mp1300]: https://github.com/mpmath/mpmath/issues/1300
[numl]: https://raw.githubusercontent.com/numpy/numpy/fdcb378fee5e3fabda5791a37b7dd5cb9859d9d3/LICENSE.txt
[num21768]: https://github.com/numpy/numpy/issues/21768
[reg]: https://github.com/ESSS/pytest-regressions
[rgi]: https://pytest-regressions.readthedocs.io/en/latest/installation.html
[rd]: https://pytest-regressions.readthedocs.io/en/latest/overview.html
[regd]: https://pytest-regressions.readthedocs.io/en/latest/api.html
[reg93]: https://github.com/ESSS/pytest-regressions/issues/93
[qrg]: https://github.com/ESSS/pytest-regressions/issues/47
[tst]: https://github.com/astropy/pytest-arraydiff
[tl]: https://raw.githubusercontent.com/astropy/pytest-arraydiff/8505795c4f93d32262ad350506cda3cd6efa5c77/LICENSE
[tst20]: https://github.com/astropy/pytest-arraydiff/issues/20
[zip]: https://github.com/VIDA-NYU/reprozip
[zip388]: https://github.com/VIDA-NYU/reprozip/issues/388
[df381]: https://github.com/data-apis/array-api-tests/issues/381
[extra]: https://github.com/scikit-learn/scikit-learn
[slc]: https://scikit-learn.org/stable/modules/generated/sklearn.utils.estimator_checks.check_estimator.html
[extra16298]: https://github.com/scikit-learn/scikit-learn/issues/16298
[sci]: https://github.com/scidash/sciunit
[nunit]: https://github.com/scidash/neuronunit
[sci172]: https://github.com/scidash/sciunit/issues/172
[nstd]: https://www.itl.nist.gov/div898/strd/
[nn]: https://www.nist.gov/open/license
[ns]: https://raw.githubusercontent.com/scipy/scipy/0c90c7b0a1f9e46c569bbce9257b8cf50a92646e/scipy/stats/tests/test_stats.py
[bugs]: https://github.com/soarsmu/BugsInPy
[bugs94]: https://github.com/soarsmu/BugsInPy/issues/94
[bl]: https://raw.githubusercontent.com/soarsmu/BugsInPy/11c5f1eea954a42132cfd06bf257766a7963e0fd/projects/pandas/bugs/12/bug.info
[bpy]: https://raw.githubusercontent.com/soarsmu/BugsInPy/11c5f1eea954a42132cfd06bf257766a7963e0fd/framework/bin/bugsinpy-test
[bugs67]: https://github.com/soarsmu/BugsInPy/issues/67
[def]: https://github.com/rjust/defects4j
[dl]: https://raw.githubusercontent.com/rjust/defects4j/8c16da8230843cdc918eaf4ddb449637f02b83c6/framework/bin/d4j/d4j-test
[def668]: https://github.com/rjust/defects4j/issues/668
[swt]: https://github.com/logic-star-ai/SWT-Bench
[swtp]: https://arxiv.org/abs/2406.12952
[swt57]: https://github.com/logic-star-ai/SWT-Bench/issues/57
[nd]: https://github.com/pytest-dev/pytest
[jdoc]: https://docs.pytest.org/en/stable/how-to/output.html#creating-junitxml-format-files
[esc]: https://docs.pytest.org/en/stable/reference/exit-codes.html
[nd15761]: https://github.com/pytest-dev/pytest/issues/15761
[nd15767]: https://github.com/pytest-dev/pytest/issues/15767
[sks]: https://raw.githubusercontent.com/trailofbits/skills/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/property-based-testing/skills/property-based-testing/SKILL.md
[skill]: https://github.com/trailofbits/skills
[trb]: https://raw.githubusercontent.com/trailofbits/skills/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/property-based-testing/skills/property-based-testing/references/reviewing.md
[skt]: https://github.com/trailofbits/skills/issues?q=is%3Aissue+%22property-based-testing%22
[mets]: https://raw.githubusercontent.com/ArabelaTso/Skills-4-SE/4f38503747e0617504bce5329283ef837d375c09/skills/metamorphic-test-generator/SKILL.md
[met]: https://github.com/ArabelaTso/Skills-4-SE
[meti]: https://github.com/ArabelaTso/Skills-4-SE/issues
[airs]: https://raw.githubusercontent.com/Louisprojects42/scientific-computing-skills/096794152d3f051addc1d3ab1e9316c319f97976/skills/airfoil-geometry-validation/SKILL.md
[air]: https://github.com/Louisprojects42/scientific-computing-skills
[airi]: https://github.com/Louisprojects42/scientific-computing-skills/issues
[sws]: https://raw.githubusercontent.com/rajumuke-dev/mutantswarm/d9174d89ed9afb40e43de1fe87a6966f3c03d09a/skills/mutantswarm/SKILL.md
[swarm]: https://github.com/rajumuke-dev/mutantswarm
[swr]: https://raw.githubusercontent.com/rajumuke-dev/mutantswarm/d9174d89ed9afb40e43de1fe87a6966f3c03d09a/README.md
[swarmi]: https://github.com/rajumuke-dev/mutantswarm/issues
[ag]: https://github.com/flimble/agent-mutator
[ags]: https://raw.githubusercontent.com/flimble/agent-mutator/928f0dc6054c188d12214abb57bbe882ee2e074f/skills/agent-mutator/SKILL.md
[agi]: https://github.com/flimble/agent-mutator/issues
[qgs]: https://github.com/qodo-ai/qodo-cover
[qref]: https://github.com/qodo-ai/qodo-cover/issues/345
[prreal]: https://github.com/The-PR-Agent/pr-agent
[pragent]: https://raw.githubusercontent.com/The-PR-Agent/pr-agent/7d2f080b63e2cd0d8f783491baac9e6b89b834e2/pr_agent/settings/pr_reviewer_prompts.toml
[pr5381]: https://github.com/The-PR-Agent/pr-agent/issues/5381
[pgt]: https://github.com/se2p/pynguin
[pmk]: https://raw.githubusercontent.com/se2p/pynguin/ac5550f116fc7b25019694fa1d60b9656ace6672/src/pynguin/configuration.py
[pgt56]: https://github.com/se2p/pynguin/issues/56
