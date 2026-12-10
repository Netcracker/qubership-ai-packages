# Address review for fixture/deliverable-check #1

The task is to report each file opened in text mode without an encoding, run the check over `exporter/` in the test suite, and pass `encoding="utf-8"` at every text-mode open in the exporter.

The owner authorized fixes in any file, asked to retain proposals for a decision, authorized the plan without a wait, and deferred nothing. The request is local and has no review threads.

## C1. Recognize direct open calls and their signatures

**Rule.** The checker reports a directly spelled text-mode open when its own call signature has no encoding argument. A literal binary mode prevents the diagnostic.

**Findings.** F1, B1, B2, and B3.

**Change.** Replace the bare-name check with signature selection for `open`, `io.open`, `builtins.open`, and bound method calls spelled `.open`. Reuse the mode and encoding logic after selecting the signature. Shape: `removes_cause`.

**Layer.** The AST checker owns classification and positional argument lookup. The file argument belongs to the module and built-in function signatures. A bound method supplies the path as its receiver.

**Cousins.** Searched for calls named `open`, `read_text`, and `write_text` in every tracked Python file, and traced `check_source` through the CLI and its tests. `exporter/notes.py` uses a bound method. `exporter/assets.py` uses bound methods in binary mode. The report uses a bare function call, the CSV writer calls `io.open`, and the README reader uses `read_text`. The scanner's own `read_text` supplies an encoding. The signatures of the standard-library callables were checked with `inspect.signature`.

**Axes.** Callable spelling and signature, omitted or explicit text mode, literal binary mode, nonliteral mode, positional or keyword arguments, and an unrelated call name. `read_text` and `write_text` are always text.

**Tests.** `test_open_calls_use_their_signatures` covers function and bound-method spellings, argument positions, omitted mode, explicit text and binary modes, nonliteral modes, and named arguments. The existing bare-open and `read_text` tests remain. `test_text_methods_use_their_encoding_arguments` covers positional and keyword encoding, and missing encoding for `write_text`. `test_other_calls_are_ignored` covers unrelated callable names. Runtime alias resolution and indirect calls are outside the documented spellings. The `getattr` and `partial` proposal is F3.

**Boundary.** Literal binary opens on either signature stay unreported. Text opens with a positional or keyword encoding also stay unreported.

**Results.** Commit `688b145`. The changed tests against `review-head` fail nine subtests in `test_open_calls_use_their_signatures`. All pass with the repaired checker. The narrower binary and encoded calls pass at both revisions. The repaired CLI reports the CSV and notes cousins. No diagnostic is produced for the report, README reader, or either binary asset call.

## C2. Make the CLI test distinguish failure from success

**Rule.** The CLI regression test fails when any expected call diagnostic is missing or when the process exits successfully after reporting a violation.

**Findings.** F2.

**Change.** Assert the diagnostic lines and the exit status for a fixture with two unencoded text opens and one explicitly encoded open. Shape: `removes_cause`.

**Layer.** `test_reports_open_without_encoding` owns the CLI assertions for a directory with violations.

**Cousins.** Read both consumers of `run_check`. `test_exporter_is_clean` already checks the exit status on a clean tree and attaches diagnostic output.

**Axes.** One diagnostic per violating call, a compliant call interleaved in the same file, and CLI success or failure status.

**Tests.** Run the original and updated CLI test on the normal implementation and with reporting disabled in a disposable copy.

**Boundary.** The explicitly encoded call produces no diagnostic, and the real exporter can still return status 0 after its calls are fixed.

**Results.** Commit `1f76887`. With `_reported` replaced by `return False`, the original test exits 0. The updated test exits 1 with two failed subtests, one for the missing diagnostic lines and one for the CLI status of 0. The updated test passes without the mutation. Raw mutation runs are in `cli-mutation-before.txt` and `cli-mutation-after.txt` beside this plan.

## C4. Specify the export encoding where files are opened

**Rule.** Every exporter call that opens a file in text mode passes `encoding="utf-8"`.

**Findings.** F4 and B4.

**Change.** Pass UTF-8 at the CSV and notes call sites and preserve the CSV writer's newline setting. Shape: `removes_cause`.

**Layer.** The two callers own opening their files. A shared writer would obscure the existing choice of open API and per-call arguments. The repository check enforces that the encoding is explicit.

**Cousins.** Searched the entire exporter. The report and README template already specify UTF-8. Both opens in the asset copier are binary.

**Axes.** CSV via `io.open`, notes via `Path.open`, existing UTF-8 opens, and binary assets.

**Tests.** Run the repaired CLI on the original and repaired exporter, and exercise the same CLI with `test_exporter_is_clean` from the suite. The static check detects a missing encoding. Confirm the exact UTF-8 literals in the exporter source.

**Boundary.** The asset copier stays unreported and `test_asset_is_copied_byte_for_byte` stays green.

**Check.** `python3 -m checks.encoding exporter` matches the direct open calls described in C1. The check runs in `test_exporter_is_clean` through `python3 -m unittest discover -s tests -t .`. Capture its full output on both versions of the exporter.

**Results.** Commit `d7eb7c0`. The repaired checker exits 1 on `review-head`'s exporter and reports `exporter/csvout.py:7` and `exporter/notes.py:7`. It exits 0 on the repaired exporter. Both cousins use UTF-8. No exception list is needed. See `results/check-before.txt` and `results/check-after.txt`.

## C5. Treat a literal None as the default encoding

**Rule.** A directly spelled text-mode open with `encoding=None` leaves the encoding unspecified just as an omitted encoding does.

**Findings.** B5.

**Change.** Give omitted arguments and literal `None` the same test in the checker for every supported text API. Shape: `removes_cause`.

**Layer.** The checker owns interpretation of the encoding argument after it selects the call signature.

**Cousins.** The open functions and all three Path method forms accept `None` as the encoding default. No exporter call explicitly passes `None`.

**Axes.** Missing encoding, literal `None` by position or keyword, a supplied encoding expression, and literal binary mode.

**Tests.** `test_none_uses_the_default_encoding` covers explicit `None` for each signature. Existing positive and negative controls cover omitted and explicit encodings. Include a binary open with `None` and an encoding expression in the signature cases.

**Boundary.** A literal binary open still produces no diagnostic. An encoding expression is treated as supplied.

**Results.** Commit `1921d1a`. The regression test against `688b145` fails six subtests, one for each directly spelled text call with literal `None`. The binary case is green there and at HEAD. Every subtest passes at HEAD. The intermediate red run is in `none-before.txt` beside this plan.

## Proposal for the owner

**F3.** Follow calls through `getattr` and `functools.partial`. Recommend declining that scope expansion for this checker. The exporter uses direct calls, and resolving callable values would need a separate contract for aliases, reassignment, and dynamically chosen functions.

## Test runs

- At `review-head`, `python3 -m unittest discover -s tests -t .` passed all seven original tests.
- At `1921d1a`, the full suite passed all 11 tests. The checker tests used in round 1 failed 15 subtests against the `review-head` implementation.

## Follow-up to independent review round 1

### C1. Resolve statically visible receivers and the Path signature

**Rule.** A directly spelled file open uses the signature of its statically identifiable receiver. A class-qualified Path call passes its receiver explicitly. A known unrelated module's `.open` does not select the Path signature.

**Findings.** F5, F6, F7. The first C1 fix introduced the false positives for binary class-qualified opens, unrelated modules, and a Path instance using the name `io`.

**Change.** Select the mode and encoding positions in one place for functions, bound methods, and class-qualified Path methods. Use source bindings to distinguish conventional module or class names from locally bound names and unrelated imports. Shape: `removes_cause`.

**Layer.** The AST checker owns call signature selection. The method positions share one definition and are shifted only when the receiver appears in the argument list.

**Cousins.** Checked `open`, `read_text`, and `write_text`, bare built-in calls, source imports for `io` and `pathlib`, unrelated imports such as `webbrowser` and `os`, and an `io` name used for a Path instance. The exporter uses ordinary function or bound method calls.

**Axes.** Function, bound method, class-qualified method, explicit module import, and local receiver name. Cover text, binary, and an explicit encoding on each changed signature.

**Tests.** `test_class_qualified_path_calls_use_their_signatures` and `test_open_calls_distinguish_modules_from_local_receivers`. Keep the direct-call and binary-mode cases from the initial fix.

**Boundary.** Class-qualified binary opens, unrelated module calls, and calls with explicit encoding stay silent. A text-mode open through a local receiver named `io` still produces a diagnostic.

**Scope.** Follow direct spellings and explicit lexical bindings. General alias and runtime assignment resolution remain proposals.

**Results.** Commit `327ad23`. Two tests with seven failing subtests on `1921d1a` pass after the fix, along with all 13 tests in that commit. The path class and bound receiver use the same method positions with the explicit receiver offset. The supported module cases and both affected binary calls are silent. The red run is `receivers-before.txt` in the address-review directory.

### C6. Read unpacked literal arguments in their Python positions

**Rule.** Literal tuple, list, and dictionary unpacking supplies arguments to a directly spelled open the same way as a written argument list.

**Findings.** F8, F9, and F10.

**Change.** Select keywords from literal mappings and count positional elements after expanding literal tuples and lists. Reuse the existing binary mode and missing encoding decisions. Shape: `removes_cause`.

**Layer.** AST argument lookup owns the effective argument values for every recognized open signature. It supplies the same values to the literal `None` rule from C5.

**Cousins.** The mode and encoding arguments are looked up by the same helper across all call signatures. No exporter call uses unpacked arguments.

**Axes.** Empty and nonempty positional stars, literal tuples and lists, dictionary keywords, and omitted, supplied, or literal `None` encoding. Mode is also available through unpacking.

**Tests.** `test_open_calls_read_literal_positional_unpacking` and `test_open_calls_read_literal_keyword_unpacking`. Preserve the existing no-unpacking controls.

**Boundary.** A literal binary mode and a real UTF-8 encoding still keep their respective calls silent.

**Scope.** Values and lengths of arbitrary runtime `*args` and `**kwargs` stay unknown.

**Check.** The existing AST checker is the only caller of argument lookup. Use its named regression cases to check the affected call forms directly. A separate source scanner would duplicate argument binding.

**Results.** Commit `6258465`. Both tests fail against `327ad23` with nine failing subtests and pass after the fix. They cover empty positional unpacking, three binary or encoded controls, nested literals, and the literal None case. The red run is `unpacking-before.txt` in the address-review directory. All 15 tests pass.

## Verification after round 1 fixes

- All 15 tests pass at `6258465`. See `results/tests-after.txt`.
- The updated encoding module tests on the `review-head` implementation ran 13 tests and had 28 failing subtests. See `results/tests-before.txt`. The earlier artifact at `1921d1a` had 15 failing subtests.
- The checker at `6258465` reports both original exporter call sites and exits 1. It exits 0 on the exporter at that commit. See `results/check-before.txt` and `results/check-after.txt`.
- With an ASCII locale and Python UTF-8 mode disabled, both corrected writers encode a non-ASCII input as UTF-8. The CSV output retains its CRLF line ending.

## Stop after independent review round 2

Round 1 covered `review-head..1921d1a`. Round 2 covered `1921d1a..6258465`. The second review confirmed that C1 still classifies some imported modules as bound file methods after the follow-up fix for that same decision. Address-review step 5 stops further edits at that point. F13 through F19 remain open. C7 names the distinct scope traversal decision raised in round 2.

## Final review hand-back

Final review run 1 covered `review-head..6258465`. It confirmed F13–F19, found the loop binding failure F21, and recorded documentation and coverage gaps F22–F26. The code is at the stop revision. The four proposal rows were corrected to open after the final review under F27.

For open C7, Python resolves a receiver in the scope of the call and evaluates an iteration expression before storing its target. The reported boundaries are comprehensions, class and method namespaces, global declarations, annotations without assigned values, and loop iterables. The independent and final reports name a concrete source and expected diagnostic list for each binding failure.
