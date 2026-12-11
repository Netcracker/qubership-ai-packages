# Plan

## C1: Direct open calls
**Rule.** The check reports direct open and path text calls without an encoding unless the mode is binary, and exporter text calls pass UTF-8.
**Findings.** F1, B1.
**Change.** Recognize attribute open calls with their correct argument positions and add encodings to the two exporter calls; removes_cause.
**Layer.** The check owns call classification; each exporter call owns its encoding. Python provides no shared contract that forces explicit encoding.
**Cousins.** Searched Python open, read_text, write_text, partial and getattr calls throughout the repository. exporter/notes.py has a missing encoding; binary asset calls and encoded readme/report calls are controls.
**Axes.** Bare and attribute open; mode omitted, positional, keyword, binary, unknown; encoding omitted, positional, keyword; path read/write methods.
**Tests.** Direct-call cases and the exporter check in tests/test_encoding.py; suite command in README.
**Boundary.** Binary opens and text calls with encoding must not be reported.
**Check.** The delivered checks.encoding check, run by the suite, reports every missing direct exporter call. Before exporter fixes it reports csvout.py:7 and notes.py:7; after fixes it reports none. Both cousins were fixed.

## C2: CLI regression assertion
**Rule.** The CLI regression test fails if a missing encoding is not reported and passes when the diagnostic and failing status are emitted.
**Findings.** F2.
**Change.** Assert the diagnostic and status; removes_cause.
**Layer.** The CLI test owns its assertions.
**Cousins.** Searched test assertions for the success text; no other test uses it as a failure indicator.
**Axes.** Missing encoding versus clean input; output and exit status.
**Tests.** test_reports_open_without_encoding and test_exporter_is_clean; mutation returning False from _reported.
**Boundary.** A clean exporter must still pass.
**Results.** The suite passes; replacing _reported with return False makes test_reports_open_without_encoding fail with status 0 and the success message.

## C3: Indirect calls
**Rule.** The check reports calls through the reported getattr and partial forms when they open text without encoding.
**Findings.** F3.
**Change.** Resolve the reported static forms and their bound arguments; removes_cause.
**Layer.** The checker owns classification. Runtime values cannot be constrained by a type in this static source check.
**Cousins.** Searched all Python files for getattr and partial; no exporter uses these forms.
**Axes.** getattr and partial, bound and call-time mode/encoding, binary/text, named and direct invocation.
**Tests.** Indirect-call cases in tests/test_encoding.py.
**Boundary.** Binary and encoded indirect calls must not be reported.
**Results.** The indirect cases pass after 9086fe8 and fail against review-head.

## C4: Binding flow in the check
**Rule.** Partial calls are classified using bindings that can reach the call, respecting nested partials and local shadowing; a path object named io uses path method positions.
**Findings.** R1, R2, R3, R4.
**Change.** Merge conditional bindings, flatten partial arguments, remove shadowed bindings and distinguish local io assignments; removes_cause.
**Layer.** The source check owns binding and call classification. Python's dynamic bindings cannot be constrained by a type here.
**Cousins.** Searched assignment and scope visitors and argument classification in checks/encoding.py. Annotated assignment is another binding form.
**Axes.** Conditional branch, straight reassignment, annotated assignment, function parameter/local, nested partial, module io versus local path io; text, binary, and encoded controls.
**Tests.** Regression cases in tests/test_encoding.py and the full suite; run before and after the fix.
**Boundary.** A parameter or a definitely reassigned name must not be classified using its earlier binding; an encoded Path named io is not reported.
**Results.** Before the fix, all five binding and receiver cases failed; after, they pass in the full suite. Annotated assignment fixed with the class.

## C5: Exporter UTF-8 evidence
**Rule.** Each exporter text operation uses UTF-8 for non-ASCII content.
**Findings.** R5.
**Change.** Exercise non-ASCII input and output for each exporter text operation; removes_cause in the test coverage.
**Layer.** Exporter integration tests own observable encoding behavior.
**Cousins.** Searched exporter text operations; CSV, notes, report and README are covered.
**Axes.** Read and write; CSV, notes, report, README; non-ASCII content.
**Tests.** Exporter integration tests compare UTF-8 bytes and decoded text.
**Boundary.** Binary asset copying remains byte-for-byte.
**Results.** The test passes; changing CSV output to ASCII makes it fail on café.

## C6: Remaining binding flow defects
**Rule.** Call classification uses bindings that can reach each call in its own scope and control-flow path.
**Findings.** R6, R7, R8, R9, R10.
**Cause deferred by workflow stop.** Independent review round 2 found the binding decision wrong again after its round 1 fix. Follow up by designing scope-aware control-flow analysis with tests for each reported path.
