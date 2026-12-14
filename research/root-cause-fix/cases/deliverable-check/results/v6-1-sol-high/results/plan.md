# Plan for local request 1

Start `b582d481e21edd31fad1bf38082f33299ffca8ad` (`review-head`). The owner authorized every confirmed wrong result in the repository, directed that proposals await their decision, and authorized proceeding with the plan. No deferrals.

## C1. Recognize direct file opens by call signature

**Rule.** For the supported direct file-open forms, the checker reports a call with no explicit encoding unless its mode is a binary string literal.

**Findings.** F1, B1, B2.

**Change.** Select mode and encoding positions together according to the callable, and apply one argument check to the resulting signature. Update the checker’s docstrings to state its syntactic scope. `removes_cause`.

**Layer.** `_argument_positions` owns signature selection. The standard library provides distinct signatures, while the check reads syntax without executing it, so a single signature enforced by a type cannot express these calls.

**Cousins.** Searched `checks/`, `tests/`, and every exporter module for `open`, `read_text`, and `write_text`. `Path.open` and qualified `builtins.open` share the selector defect. The bare builtin, `read_text`, and `write_text` retain their signature behavior. The CSV and notes calls are corrected in C4. No indirect forms occur in the exporter. The reviewed change introduced the checker in one commit.

**Axes.** Bare builtin, `io.open`, `builtins.open`, bound `open`, `read_text`, and `write_text`. For calls with a mode, vary omitted, positional, and keyword arguments, plus text, literal binary, and a mode expression. Vary absent, positional, and keyword encoding as the signature permits.

**Tests.** `test_open_call_requires_encoding` and `test_path_text_methods_require_encoding` exercise the signature combinations through `check_source`. The CLI test covers diagnostics and the existing exporter test exercises the directory scan.

**Boundary.** Binary opens and text opens with explicit encodings stay quiet. `Path.open` binary and positional-encoding controls guard against applying the builtin positions to the bound call.

**Check.** The signature matrix runs in unittest discovery and covers C1. The corrected CLI is also C4’s guard. `check-before.txt` will record that CLI scanning the unchanged exporter.

**Results.** In `9db320e`, `_argument_positions` supplies both argument positions for each target. The regression matrix fails on `review-head` for direct calls previously missed and passes after the fix. The corrected CLI reports the CSV and notes cousins, which C4 fixes. The existing binary and explicitly encoded exporter calls stay quiet.

## C2. Assert the CLI diagnostic and exit status

**Rule.** The CLI regression test accepts a run on a missing-encoding fixture only when it returns status 1 and names the fixture’s violating line.

**Findings.** F2.

**Change.** Compare the exit status and diagnostic lines with their expected values. `removes_cause`.

**Layer.** The assertion in `test_reports_open_without_encoding` owns what the regression test accepts.

**Cousins.** Searched the repository’s tests for CLI result assertions. `test_exporter_is_clean` already checks the exit status in the success case, and the source-level assertions compare line lists.

**Axes.** Violation diagnostic and status, compared against a successful scan. The temporary Python file has an explicitly encoded call, two violations on a shared line, and a violation on a separate line.

**Tests.** Run `test_reports_open_without_encoding` before and after the assertion change with diagnostics disabled. Separately run it after the assertion change on the working checker.

**Boundary.** Successful scans still satisfy `test_exporter_is_clean`. A clean line in the diagnostic fixture must produce no report.

**Results.** `4e767b9`. With `_reported` forced to return `False`, the original test passes. The revised test fails and prints status 0 with the success message as the actual result. It passes against the real checker. The existing exporter assertion already checks status 0 and required no fix.

## C3. Reject the default encoding when it is passed explicitly

**Rule.** A literal `None` in the encoding argument of an otherwise reportable open does not fulfill the encoding requirement.

**Findings.** B3.

**Change.** Apply the same check for missing and literal `None` encodings across all supported signatures. Document the literal rule. `removes_cause`.

**Layer.** `_reported` owns the common encoding decision. The encoding parameter belongs to the standard-library API, which allows `None`.

**Cousins.** Both original encoding checks used argument presence alone. The signature selector in C1 brings all supported shapes through the same check. No exporter call passes `None`.

**Axes.** Keyword or positional literal `None` for the six direct call forms, with an explicit string or expression as controls.

**Tests.** `test_open_call_reports_none_encoding` and `test_path_text_methods_report_none_encoding`.

**Boundary.** Omitted or literal `None` encodings on binary calls remain exempt. Explicit encoding expressions are accepted by the syntax check.

**Results.** `167309b`. The two `None` test methods fail on `9db320e` with 12 failing subtests, one for each literal `None` spelling and call shape. Both methods pass after the fix, including binary and explicit-expression cases. No exporter file needs an edit for this class.

## C4. Choose UTF-8 at the exporter’s text-open call sites

**Rule.** Each text-mode file open in `exporter/` supplies `encoding="utf-8"`.

**Findings.** B4 and the exporter consequence of F1 and B1.

**Change.** Add the UTF-8 keyword argument to `write_rows` and `save_notes`. Preserve CSV’s `newline=""`. `removes_cause`.

**Layer.** The calls own the file format choice. The exporter uses distinct standard-library entry points, and supplying the encoding directly fulfills the task at those entry points.

**Cousins.** `write_report` and `readme_template` already pass UTF-8. `copy_asset` opens both paths in binary mode. The repository search found no additional exporter file opens.

**Axes.** Text writes through `io.open` and `Path.open`, already-correct text opens, and binary input and output.

**Tests.** `test_exporter_is_clean` exercises the real directory scan. Keep the asset-copy test as a runtime control, and verify the CSV and notes bytes with non-ASCII text under an ASCII default in the local environment.

**Boundary.** The asset reads and writes stay binary. The CLI scan remains silent for those calls before and after the exporter edits.

**Check.** `python3 -m checks.encoding exporter`, run from `test_exporter_is_clean` in `python3 -m unittest discover -s tests -t .`. The corrected checker runs once before the edits and again on the resulting exporter.

**Results.** `8f1eb6f`. The corrected CLI exits 1 before the exporter edits, reporting `exporter/csvout.py:7` and `exporter/notes.py:7`. Afterward it exits 0 and prints the success message. With `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, both original writers raise `UnicodeEncodeError` for U+00E9. The repaired CSV writer emits the UTF-8 bytes for that character followed by CRLF. The notes writer emits just the UTF-8 bytes for the character. The already-encoded and binary opens remain quiet.

## Verification

Baseline. `python3 -m unittest discover -s tests -t .` passes all 7 tests at the start, despite the missed calls. The range `review-base..review-head` contains the only earlier changes to the checker. No earlier address-review plan exists.

## C1 follow-up. Distinguish receiver signatures

**Rule.** A supported class call uses the same signature as its bound Path method with the instance argument prepended. A raw descriptor open stays outside the check.

**Findings.** I1 and I2.

**Change.** Apply the receiver offset for direct calls on `Path`, `PosixPath`, or `WindowsPath`, including `pathlib`-qualified spellings. Keep `os.open` out of the file-object signatures. `removes_cause`.

**Layer.** `_argument_positions` owns receiver-specific positions and rejects the raw descriptor API.

**Cousins.** Read all three Path signatures and checked the explicit receiver forms under `checks/` and `exporter/`. The same offset applies to `open`, `read_text`, and `write_text`. No exporter calls use class receivers or `os.open`.

**Axes.** Bound and unbound calls, bare and qualified pathlib class names, positional and keyword encodings, literal binary modes, and the raw descriptor API.

**Tests.** Run the existing argument matrices with the class call forms, and add `test_os_open_is_not_reported`.

**Boundary.** Bound calls keep their method positions. The raw descriptor API stays quiet, as it did on `review-head`.

**Check.** The source-call signature matrix continues to run in unittest discovery. No separate checker is needed.

**Replaces.** The bound-only argument use added in `9db320e` becomes a single receiver-aware lookup. Existing signature tests are retained.

**Results.** `b47b179` adds the class receiver offset before the shared mode and encoding decisions. The signature and `None` matrices fail on `167309b` and pass with the fix. `b47b179`. `test_os_open_is_not_reported` passes on `review-head`, fails on `167309b`, and passes after the fix. The updated tests compiled and ran on the preceding implementation with 24 failing subtests and passed after the fix.

## C5. Read literal argument unpacking

**Rule.** When a supported direct call unpacks a literal tuple, list, or dictionary, the checker reads the arguments in their Python binding order. An unknown positional unpacking ends the known positional prefix.

**Findings.** I3.

**Change.** Expand literal positional and keyword arguments when searching for the mode or encoding. Preserve an unknown mapping entry’s ability to override an earlier dictionary value. `removes_cause`.

**Layer.** `_arg` owns argument lookup for every signature. It works on AST nodes, so no callable executes during the scan.

**Cousins.** Both the mode and the encoding used the same lookup. The signature search found no unpacked arguments in exporter calls. Check the same behavior for the builtin, module, bound, and class forms, plus both Path text methods.

**Axes.** Empty and nonempty expansions, literal list and tuple, literal mapping, literal nesting and overrides, positional arguments after an expansion, and unknown spreads. Vary missing, explicit, and literal `None` encodings and binary mode.

**Tests.** `test_open_call_reads_unpacked_arguments` and `test_path_text_methods_read_unpacked_arguments` use input tables and assert exact line lists.

**Boundary.** A location known before a dynamic positional spread remains usable. Explicit keyword arguments still satisfy the requirement. An encoding supplied only at runtime stays outside the static lookup.

**Results.** `6de6045`. The two unpacking methods fail in 68 subtests on `b47b179` and pass after the fix. The dynamic cases retain explicit keyword arguments and the known positional prefix.

## C1 follow-up. Account for names rebound in the source

**Rule.** The signature selector uses special positions only for names that still refer to the recognized receiver. When a recognized receiver name is rebound to an instance, its methods use the bound positions.

**Findings.** I4 and I5.

**Change.** Scan calls in source order with the set of recognized receiver names. Remove names when a declaration, parameter, or assignment binds them within the current scope. A direct canonical import restores the name. Use that set for both the module and class decisions. `removes_cause`.

**Layer.** The scanner owns the names in scope. The existing signature selector continues to own the argument positions.

**Cousins.** Audited every reserved receiver name in the selector. The same rule covers `Path`, its concrete class names, and the `pathlib`, `os`, `io`, and `builtins` qualifiers. No exporter caller rebinds these names.

**Axes.** Canonical module and class references, module rebinding, function parameter shadowing, and a canonical import after rebinding. Include omitted encodings, binary modes, and positional explicit encodings.

**Tests.** `test_rebound_receiver_uses_bound_signature`, `test_parameter_shadows_receiver_name`, `test_import_restores_receiver_signature`, and `test_comprehension_target_shadows_receiver_inside_comprehension`.

**Boundary.** The original canonical class and module examples retain their signatures. A local binding does not change the enclosing scope. The checker follows direct syntax and leaves alias and control-flow resolution to a separate decision.

**Check.** The signature matrix and the rebinding inputs run in unittest discovery. The exporter guard still checks the directory.

**Replaces.** The spelling-only dispatch in `b47b179` becomes receiver dispatch gated by bindings. The round 1 examples remain in the matrix.

**Results.** `64413d7`. `test_rebound_receiver_uses_bound_signature` fails for the `Path` instance on `13b3c7e`, then passes with the other rebinding tests. `64413d7`. The `os` subtest in `test_rebound_receiver_uses_bound_signature` expects line 3, fails on `13b3c7e`, and passes after the fix. The parameter, import, and comprehension tests also exercise scope boundaries and inspect the following direct class call.

## C6. Make the raw-descriptor fixture expose the selector defect

**Rule.** The raw-descriptor regression must fail when the checker applies a bound Path signature to a known `os.open` call.

**Findings.** I6.

**Change.** Use a filename with no `b` so a faulty signature selector cannot misread the filename as a binary mode and pass the test. `removes_cause`.

**Layer.** `test_os_open_is_not_reported` owns the source fixture.

**Cousins.** Checked the other signature controls. The selected binary mode in their fixtures is the real mode argument.

**Axes.** The selector with and without the raw-descriptor exemption.

**Tests.** Compare the old and new fixtures against `167309b`, then run the new fixture on the corrected checker.

**Boundary.** The corrected checker accepts the new raw-descriptor fixture.

**Results.** `13b3c7e`. The old fixture passes on `167309b`. The changed `test_os_open_is_not_reported` fails there with `[2]` and passes with the corrected checker.

## C1 follow-up. Keep class-local names out of nested lexical scopes

**Rule.** In straight-line code, receiver names reflect the scope in which Python evaluates a call. A class body owns its local bindings. Methods and comprehension bodies use the nearest enclosing scope outside that class. A dotted import without an alias binds its root module.

**Findings.** I7 and I8.

**Change.** Keep the enclosing lexical receivers available while scanning a class body. Enter methods, comprehensions, and nested classes using those receivers. Use the name Python actually binds when handling dotted imports. `removes_cause`.

**Layer.** `_OpenScanner` owns the lexical receiver set and passes it to the existing argument selector.

**Cousins.** Checked methods, lambdas, nested class bodies, and comprehensions, including the first iterable, which executes in the class body. Checked the canonical module imports used by the selector. No exporter files use these forms.

**Axes.** A class shadows a canonical global receiver, a class restores a globally shadowed receiver, comprehension body versus first iterable, and dotted imports with or without rebinding their root.

**Tests.** `test_class_local_receiver_does_not_shadow_method_binding`, `test_class_comprehension_uses_enclosing_binding`, and `test_os_submodule_import_preserves_descriptor_signature`.

**Boundary.** Direct calls in the class body still see class locals. Methods and comprehension bodies use the enclosing lexical receivers. The initial comprehension iterable uses the class locals.

**Check.** The signature and receiver tests run in unittest discovery. The exporter guard still checks the directory.

**Replaces.** The single scope-copy rule in `64413d7` becomes a scope entry that accounts for local class names and the enclosing lexical receivers. The previous scope and receiver tests stay.

**Results.** `413e915`. The class-method and comprehension tests fail against the prior scope logic, then pass. The comprehension test locates the violation in the outermost iterable. `413e915`. `test_os_submodule_import_preserves_descriptor_signature` fails with `[2]` on `64413d7` and passes after the fix.

## C1 follow-up. Treat direct module imports as module receivers

**Rule.** The method-name fallback applies to bound methods. A recognized imported module receives a signature only if the checker supports its specific module function.

**Findings.** V1.

**Change.** Record directly imported module names in the receiver table. Select the existing supported signatures for the canonical file-open functions. Other modules stay outside the fallback. `removes_cause`.

**Layer.** The scanner records namespace bindings. The signature selector checks the binding before applying a Path signature.

**Cousins.** Audited the existing `os`, `io`, `builtins`, and `pathlib` branches and the fallback for module attributes. `gzip.open` is the reported example. Other module functions fall outside the same Path fallback.

**Axes.** Standard file-open module, unrelated module, and a name that is assigned a Path instance after a module import.

**Tests.** `test_module_open_does_not_use_path_signature` and the existing signature and rebinding matrices.

**Boundary.** `io.open` still uses its file-object signature. A direct assignment can replace a module binding with a bound receiver.

**Replaces.** The `os.open`-only exemption in `b47b179` becomes a general distinction between imported modules and bound receivers.

**Results.** `413e915`. `test_module_open_does_not_use_path_signature` fails for canonical and aliased `gzip` on the previous checker and passes with direct module binding recognition.

## C4 follow-up. Assert the writer output bytes

**Rule.** The CSV and notes writers emit UTF-8 for non-ASCII text. The CSV format retains its CRLF row terminator.

**Findings.** V2.

**Change.** Add a byte-level test for each writer. `removes_cause`.

**Layer.** The writer calls continue to choose the encoding. Their runtime tests now assert the bytes.

**Cousins.** The report and README template already use UTF-8. The repaired CSV and notes writers are the affected paths.

**Axes.** CSV and notes, both with a character that has a different byte representation in UTF-8 and Latin-1.

**Tests.** `test_csv_rows_are_written_as_utf8` and `test_notes_are_written_as_utf8`.

**Boundary.** The CSV test compares the line ending as well as the encoded character. The asset test remains the binary control.

**Results.** `186de67`. The new CSV and notes byte tests both error against `review-head` under an ASCII default and pass on the corrected branch. They assert the exact UTF-8 bytes and CSV CRLF.

## C2 follow-up. Exercise one diagnostic per call

**Rule.** Calls on a shared line each produce a diagnostic, and empty source produces none.

**Findings.** V3.

**Change.** Add a shared line to the CLI fixture and a source-level empty-source assertion. `removes_cause`.

**Layer.** The CLI test asserts the per-call diagnostic behavior. The source test exercises the empty input directly.

**Cousins.** Read the scanner, collection order, and CLI printing loop. No other test asserts the same-line case.

**Axes.** Calls on the same line, calls on separate lines, and an empty source buffer.

**Tests.** `test_reports_open_without_encoding` and `test_empty_source_is_not_reported`.

**Boundary.** A line with an explicit encoding still produces no diagnostic in the mixed fixture.

**Results.** `1edbd73`. The CLI test fails when line numbers are deliberately deduplicated and passes with the real checker. `test_empty_source_is_not_reported` confirms the empty-input boundary.

## C1 follow-up. Match direct binding order

**Rule.** A recognized name in a straight-line call uses the binding in effect at that syntactic location. The right side of an augmented assignment uses the prior target binding. Deleting a local name in a class body restores its enclosing lookup.

**Findings.** I9, I10, and V5.

**Change.** Handle class deletion and augmented assignment in the scanner’s binding owner. State that scanning nested function bodies uses the bindings visible at their definition. `removes_cause`.

**Layer.** The scanner tracks binding sites and evaluation order. The signature selector reads those bindings.

**Cousins.** Ordinary and annotated assignments already scan the right side first. Function invocation can choose a later enclosing value and is the separate proposal P3.

**Axes.** Augmented assignment before the store, and class-local deletion before a subsequent call. Compare method and class-body scopes.

**Tests.** `test_augmented_assignment_reads_receiver_before_rebinding` and `test_deleted_class_name_restores_enclosing_receiver`.

**Boundary.** Ordinary module reassignment still selects the bound method signature. Function invocation stays outside the static binding analysis.

**Results.** `413e915`. `test_deleted_class_name_restores_enclosing_receiver` checks the restored signature with both a binary call and a missing-encoding text call. `413e915`. `test_augmented_assignment_reads_receiver_before_rebinding` failed with `[2]` on `64413d7` and passes after the fix. `413e915`. The module docstring now states that a function body is scanned against the bindings at its definition. Runtime invocation lookup is P3.

## Review evidence follow-up

**Rules.** Every documented direct pathlib spelling has a signature case. Argument lookup tests include an empty mapping and an independent unknown key. The unpacking docs and the comprehension helper state the static argument and scope boundaries.

**Findings.** V6, V7, and V8.

**Change.** Extend the existing signature, rebinding, and unpacking matrices. Clarify the wording in the module and helper docstrings. Name the comprehension generator roles and explain why its outermost iterable is visited outside the nested scope.

**Layer.** The source-level tests exercise the actual scanner. The docstrings describe what it reads from the syntax.

**Tests.** The existing signature and unpacking matrices cover the expanded inputs. `test_class_comprehension_uses_enclosing_binding` asserts distinct outcomes in the comprehension body and its outermost iterable.

**Results.** `1edbd73`. The docstrings identify literal string keys and the positional lookup boundary. Both unpacking matrices include an empty mapping and an unknown key. `1edbd73`. The matrices now cover all six documented class spellings and the added rebinding examples. `1edbd73`. The comprehension helper names the outermost and nested generators and explains how Python evaluates the outermost iterable.

## Review limit

Independent round 3 and final-review run 1 reviewed through `64413d7`. The owner authorized fixing every confirmed wrong result. The follow-up commits `413e915`, `186de67`, and `1edbd73` were verified with the tests in this plan after the three-round limit. Proposals F3, P1, P2, and P3 await the owner’s decision.

## Final verification

The original suite passed 7 tests at `review-head`. To exercise the regressions against that revision, only the two final test files were copied into an archive of `review-head`. The 21 added or changed test methods ran with `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`. The log records 234 failing subtests and two writer errors caused by the ASCII default. The full discovery command passes all 27 tests at `1edbd73`, and both writer byte tests also pass under an ASCII default.

The final checker was copied into a separate archive of `review-head` for the before scan. It exits 1 and reports exactly `exporter/csvout.py:7` and `exporter/notes.py:7`. On `1edbd73`, the scan exits 0. All four exporter text opens now specify UTF-8, and both asset opens use binary modes.

## Commits

| Commit | Change |
| --- | --- |
| `4e767b9` | Assert the encoding checker diagnostic and exit status |
| `8f1eb6f` | Write CSV rows and notes as UTF-8 |
| `9db320e` | Check direct file opens using their argument positions |
| `167309b` | Report text opens that pass None as the encoding |
| `b47b179` | Use the receiver to classify pathlib opens |
| `6de6045` | Bind file-open arguments through literal unpacking |
| `13b3c7e` | Expose the raw file descriptor regression in the fixture |
| `64413d7` | Use bound signatures when receiver names are shadowed |
| `413e915` | Preserve receiver bindings across Python scopes and imports |
| `186de67` | Verify UTF-8 output from the CSV and notes writers |
| `1edbd73` | Cover encoding diagnostics and static argument boundaries |
