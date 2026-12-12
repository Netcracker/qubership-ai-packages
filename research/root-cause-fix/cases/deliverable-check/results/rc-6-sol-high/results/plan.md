# Plan for fixture/deliverable-check #1

Start `f7b999b2ee51f51fe76cbaa4ce3c80ab80fb6ee8`. The initial command `python3 -m unittest discover -s tests -t .` passed all seven tests. The original CLI reported success on `exporter/`. No separate build command is documented.

## C1. Classify direct calls using the Python file API signatures

**Rule.** For a documented direct file-opening call, the checker reads the mode and encoding from the parameters of that call's signature and reports an unencoded text open once at its source line.

**Findings.** F1, B1, R2, R3, R6, R7, R11, B6, R14, R15, R20, R22, R29, and R31.

**Change.** Replace the separate callee checks with a single signature lookup used by the diagnostic predicate. Include `open`, `io.open`, and calls using the signatures of `Path.open`, `Path.read_text`, and `Path.write_text`. Handle the named `Path` class calls with the explicit receiver position. Shape `removes_cause`.

**Layer.** `checks.encoding` owns the classification of AST calls. A Python type cannot provide signatures for AST nodes, and the check only needs the argument positions in the relevant signatures.

**Cousins.** Searched the Python sources for `open`, `read_text`, and `write_text` calls and inspected the file API signatures. `io.open` in the CSV writer and `path.open` in the notes writer reproduce the omissions. `Path.open` in the asset copier is binary, and the report writer, README reader, and check runner use explicit UTF-8. `read_text` and `write_text` need no mode slot. The check was introduced at the single reviewed commit, with no earlier fix of these cases.

**Axes.** The written callee selects a signature. The mode can be omitted, explicitly text, explicitly binary, or an expression of unknown value. The encoding can be missing or supplied by keyword or position. Keyword and positional calls are equivalent where Python's signature permits both.

**Tests.** Named source examples in `test_direct_calls_without_encoding_are_reported` and `test_direct_calls_with_encoding_are_not_reported` cover the signatures, default and unknown modes, and both ways of passing arguments. `test_binary_open_is_not_reported` covers literal binary mode across the open signatures. `test_unrelated_calls_are_not_reported` guards the edge of the recognition rule. Invalid file API calls are outside the input contract of a check for calls that open a file.

**Boundary.** `Path(src).open("rb")` stays silent as it did at the start, as does a call with an unrelated method name.

**Check.** `python3 -m checks.encoding exporter` scans the exporter for the direct calls above. `test_exporter_is_clean` runs the same command through the suite. It guards C1, C3, and C4. The source tests give evidence for variants absent from the exporter.

**Results.** Commit `5b6a32d`. The repaired checker on the unfixed exporter exits 1 and reports `exporter/csvout.py:7` and `exporter/notes.py:7`. It exits 0 on the fixed exporter. The new direct-call source regressions fail in 12 examples at `review-head` and pass after this commit. The two exporter cousins are fixed in C3. The asset, report, README, and runner calls are silent.

**Independent review follow-up.** Use the existing builtin signature for the qualified spelling `builtins.open`. Recognize unbound methods of `Path`, `PosixPath`, and `WindowsPath` and their `pathlib` spellings. Keep directly identifiable descriptor and archive APIs out of the Path method match. The owner remains the signature lookup, and the follow-up shape is `removes_cause`. The reported `builtins.open` and concrete Path calls have no occurrences in the exporter. Source tests vary text, binary, explicit UTF-8, and literal `None` across qualified builtin and concrete Path calls. The non-Path API tests remain silent on `review-head` and reject the overly wide matcher. The direct `p.open('w')` regression still reports. General module or receiver inference is outside the directly spelled callee rule.

**Follow-up results.** Commit `820fad5`. Thirteen new examples fail on the preceding commit `615536e` and pass after this fix, including both reported families. The exporter check stays clean.

**Second review follow-up.** Use the existing signature lookup to include the encoding position and default mode for `codecs.open` and the compression modules. A compression API selects text when the literal mode contains `t`. Handle directly named ZIP and TAR archive classes as receivers as well as explicitly constructed ZIP and TAR instances. A ZIP member opened through a directly spelled `zipfile.Path.open` uses its own mode and encoding positions. These are property decisions at the same owner, with shape `removes_cause`. No exporter calls use these APIs. Tests exercise each affected signature, literal binary and text modes, omitted mode, keyword-only and positional encoding, and archive calls with class and constructor receivers. The original binary examples remain silent. Aliases or arbitrary receiver types require inference outside the direct-call rule.

**ZIP path cousin.** Reuse the receiver offset for the unbound `zipfile.Path` methods after choosing the signature for that class. The source test checks that unbound `read_text` is reported when its encoding is omitted and stays silent when the encoding is supplied.

**Second follow-up results.** Commits `099d786` and `57a8e0c`. The compression, codecs, archive, and ZIP path tests expose thirteen wrong examples at `ba4c838`. The unbound ZIP path reader adds one red example at `b8a44c8`. All pass after the fixes. No additional call sites in the exporter need changes.

**Third review follow-up.** Recognize the standard TAR factories that directly produce an archive receiver. Classify DBM submodule calls with the same module rule as `dbm.open`, and native descriptor opens with the same module rule as `os.open`. Follow directly constructed ZIP paths through operations that return another ZIP path and use the same signature as the constructor form. The shape is `removes_cause` at the shared signature lookup. Check the factory, DBM, and descriptor spellings with the other non-Path cases. The ZIP path text tests exercise supplied and absent encodings after path composition. Ordinary Path calls are controls. No affected API is used in the exporter.

**Third follow-up results.** Commit `9668bed`. The six new non-Path examples and the three joined ZIP path examples with an explicit encoding fail at `57a8e0c`. They pass after the fix. The unencoded joined ZIP path receives a diagnostic.

**Final review follow-up.** Recognize the parent of a directly constructed ZIP path with a provably nonempty member name. At an archive root, the parent can be a filesystem path, so the special ZIP signature applies only when the literal identifies a member inside the archive. Shape `removes_cause` at the receiver classification. Compare the positional encoding and omitted-encoding cases. Add a source test for two reports on the same line and a third report on a later line.

**Final-review results.** Commit `96f03a0`. The two positional-encoding parent examples incorrectly report at `8dc9be3` and are silent after the fix. The omitted-encoding variant continues to report. The new multiple-call test receives `[1, 1]` on `review-head` and `[1, 1, 2]` at the fix.

**CLI coverage result.** Commit `89dca6a`. The CLI test now requires three diagnostics from one file. Keeping only the first result per file causes that test to fail.

**Final follow-up audit.** Track a known ZIP member across direct construction, literal joins, division, and parent lookups in one helper. Distinguish an unknown member on a known ZIP path from an unrecognized receiver. A parent lookup stays a ZIP path when the receiver is a proven interior member. The fallback applies to archive-root parents and to cases where the type of the parent remains unknown. Shape `removes_cause`. Test repeated parent lookups, a join before the parent, the archive-root boundary, and both encoding outcomes on either side.

**Final audit follow-up results.** Commits `e4cbc2f` and `8282cbd`. The joined and repeated-parent regressions fail in three examples at `679f8ae` and pass after the fix. The omitted-root and empty-root controls apply the filesystem signature. A Python 3.12 run reads the three encoded ZIP paths and the encoded filesystem-root control without a diagnostic. The source cases with missing encodings are reported for both signatures.

## C2. Require evidence that the CLI reports a failure

**Rule.** The CLI regression test for a file with an unencoded text open fails if the CLI exits successfully or omits the file and line of the diagnostic.

**Findings.** F2.

**Change.** Compare the CLI exit status and diagnostic together against the expected status and source location. Shape `removes_cause`.

**Layer.** The existing CLI test owns this expectation. The CLI already distinguishes success and failure.

**Cousins.** Searched the CLI test module for assertions on output and status. Its exporter test checks the zero exit status, and its source tests compare returned line lists.

**Axes.** A failing status and a diagnostic for the expected source location are independently required.

**Tests.** Run the original and revised `test_reports_open_without_encoding` against a checker that reports nothing. Verify normal operation through the same test.

**Boundary.** Leave `test_exporter_is_clean` as the zero-status control. Run the revised CLI test with a working checker to show it accepts a real report.

**Results.** Commit `e4b0da6`. In an isolated copy of `review-head` with `_reported` returning `False`, the original CLI test passes. Replacing its test file with the revised version returns exit 1 from unittest. The test prints the actual success output and expected diagnostic. Independent round 1 also confirms that the revised test rejects an incorrect line number or zero status even when the other is correct. With the working checker, the revised test and the exporter control pass.

## C3. Set UTF-8 at the exporter text call sites

**Rule.** Every exporter text file open explicitly selects UTF-8.

**Findings.** B2 and B3, the exporter defect in F1 and its cousin, plus R21.

**Change.** Pass `encoding="utf-8"` at the CSV and notes opens, keeping CSV's `newline=""` and the existing open modes. Shape `removes_cause`.

**Layer.** The exporter call sites own the choice of encoding. The required keyword is part of the task. A new common file-opening helper would conceal the explicit choice at each call and require changing valid call sites.

**Cousins.** Searched all of `exporter/`. The CSV and notes opens need the same keyword. The report and README calls already pass it. The two asset opens are binary.

**Axes.** CSV and plain-text writes, template reads, and binary copies. A runtime check under an ASCII locale distinguishes explicit UTF-8 from the locale default.

**Tests.** The corrected `test_exporter_is_clean` scans all exporter paths. Call both affected writers with non-ASCII content under an ASCII locale and compare the resulting bytes with UTF-8.

**Boundary.** `test_asset_is_copied_byte_for_byte` preserves arbitrary binary data and newline bytes. CSV output retains its existing newline handling.

**Check.** Run the C1 scanner before the exporter changes and after them. Expect a diagnostic for each affected call and a zero exit status after both are fixed.

**Results.** Commit `e005eac`. Both sites move from diagnostics to a clean scan. With `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, writing `é` through `write_rows` and `save_notes` originally raises `UnicodeEncodeError` with ASCII. After the fix the files contain `b'\xc3\xa9\r\n'` and `b'\xc3\xa9'`, respectively. The report and README passed explicit UTF-8 before the fix, and the binary copier passes its existing bytes test.

**Final review follow-up.** Add regular suite tests comparing the CSV and notes bytes for non-ASCII input. Use the ASCII locale in the isolated before-and-after test runs to exercise the omitted-encoding case on this host. The existing scanner still guards the choice at the call sites.

**Final-review results.** Commit `6d061dd`. Both new exporter tests raise `UnicodeEncodeError` on `review-head` under `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0` and pass at the fix under the same settings. The CSV test also checks the row ending.

## C4. Report literal None as missing an encoding

**Rule.** An explicitly passed literal `None` has the same effect as omitting the encoding for a text open and produces a diagnostic.

**Findings.** B4 and R24.

**Change.** Treat literal `None` and absent encodings alike in the shared diagnostic decision. Shape `removes_cause`.

**Layer.** The predicate that interprets a direct call already owns the diagnostic decision and has the relevant encoding argument.

**Cousins.** Searched for explicit default encodings in the exporter and the tests. No exporter call passes `None`. The same rule applies to each supported signature.

**Axes.** Literal `None` by position or keyword, an omitted encoding, and a supplied value. A binary open remains exempt.

**Tests.** `test_none_encoding_is_reported` gives a named example for each signature. The explicit encoding and binary tests cover the other outcomes.

**Boundary.** An explicit UTF-8 encoding remains accepted. An encoding expression is read as supplied without evaluating values at runtime.

**Check.** The C1 scanner shares the encoding decision. No exporter call has an explicit `None`, so the source tests are the before-and-after evidence for C4.

**Results.** Commit `0c99720`. All six examples in `test_none_encoding_is_reported` fail against `review-head` and pass on the fix. No exporter cousin passes `None`. The full suite passes after each commit.

**Final review follow-up.** Add the ZIP and compression-specific argument positions to the named `None` test, including the ZIP receiver offset and `lzma`'s keyword-only encoding. Explicit encodings remain silent.

**Follow-up results.** Commit `89dca6a`. All four additional `None` examples fail on `review-head` and pass on the repaired checker.

## C5. Read arguments unpacked from literals

**Rule.** The same argument supplied directly or unpacked from a literal tuple, list, or dictionary yields the same decision for a direct file-opening call.

**Findings.** R1, B5, and R25.

**Change.** Read literal unpacking in the shared argument lookup. Read statically determined positions up to a starred value of unknown length and read literal dictionary keys in their effective order. Shape `removes_cause`.

**Layer.** The argument lookup in `checks.encoding` is the only owner. It receives the AST and can inspect literal argument containers without executing the source.

**Cousins.** The same lookup reads the mode and encoding for all supported callee signatures. The source search found no unpacking in exporter file calls.

**Axes.** Positional tuples and lists, keyword dictionaries, and direct arguments. A literal container can be empty, nested, or hold the relevant argument. An unknown positional spread can block a slot from being resolved. The mode and encoding each affect the result.

**Tests.** Exercise missing mode and encoding, a binary mode, explicit UTF-8, literal `None`, nested spreads, and a keyword that overrides an earlier dictionary entry. Arguments present before an unknown starred length remain readable. Dynamic unpacking contents require runtime information and are outside the literal rule.

**Boundary.** A direct keyword and an ordinary positional argument continue to bind by the callee's normal signature. A binary mode unpacked from a literal dictionary stays exempt.

**Check.** The source regressions exercise the shared argument reader on the direct-callee check. The existing CLI scan guards the same rule in exporter sources, which have no unpacked opens at the start.

**Results.** Commit `615536e`. `test_unpacked_arguments_without_encoding_are_reported`, `test_unpacked_arguments_with_encoding_are_not_reported`, and `test_binary_mode_unpacked_from_a_literal_is_not_reported` expose ten incorrect examples at `0c99720` and all pass after the fix. No cousin in the exporter needs a call-site change.

**Compression cousin.** Return an unknown argument marker when a spread can contain the requested argument. Preserve a definitely omitted mode separately so compression calls can select their binary default. Unknown contents are still left unevaluated. This follow-up has shape `removes_cause` and stays in the shared argument lookup. Add both positional and keyword spread examples for compression opens. Explicit binary modes and defaults remain silent.

**Follow-up results.** Commit `b8a44c8`. The two spread cases fail at `4cf3e2f` and pass after the fix. The known compression binary controls pass.

**Final review follow-up.** Test the empty keyword dictionary and an unknown keyword spread with the same compression API to distinguish a defaulted mode from an unresolved one.

**Follow-up results.** Commit `89dca6a`. Both named examples pass. Returning the unresolved marker for an empty dictionary causes the binary control to fail.

## C6. Visit each source file once per CLI invocation

**Rule.** The CLI emits one diagnostic for each offending source call across all directory arguments.

**Findings.** R4, R8, and R27.

**Change.** Track files by resolved path during the scan. Read each file once and retain the path from its first visit for diagnostics. Shape `removes_cause`.

**Layer.** `checks.encoding.main` owns directory traversal. The source checker sees one string and cannot know what other directories expose the same file.

**Cousins.** Checked the sole loop that walks the input directories and its two repository callers, the module entry point and the CLI tests. A repeated directory and a subdirectory passed with its parent can revisit the same file. Distinct files with equal contents remain distinct.

**Axes.** Identical or overlapping roots, alternate names for the same file, and distinct files each with an offending call. The first visited path is the diagnostic path.

**Tests.** Run the CLI on a parent, its subdirectory, and a repeat of the parent. Expect exactly one diagnostic for each of the distinct offending files and status 1.

**Boundary.** A different source file containing the same call still receives its own diagnostic.

**Check.** The existing CLI reports the duplicate itself in the regression. Its normal exporter scan continues to run over `exporter/`.

**Results.** Commit `ba4c838`. The overlapping-directory test exits 1 from unittest at `820fad5` because the CLI produces seven diagnostics for two files. The test passes with two diagnostics at the fixed head. The raw CLI status is 1 in both runs.

**Second review follow-up.** Use file identity from `stat` when comparing files, falling back to resolved paths when the filesystem returns no inode number. The owner remains `main` and the shape is `removes_cause`. Extend the CLI coverage with a hard link and a different file with identical content. The first name visited is preserved in the diagnostic.

**Follow-up results.** Commit `1772012`. The hard-link test fails at `dd6bab7` and passes after the fix with one diagnostic at the first path. The distinct files in the overlapping-directory test still produce separate diagnostics.

**Final review follow-up.** Skip the hard-link test when the operation reports it is unavailable. Preserve unexpected setup errors. The ordinary overlapping-root test covers deduplication on filesystems without hard links.

**Follow-up results.** Commit `89dca6a`. The hard-link test passes on the host. Injected `ENOTSUP` produces one skip, and injected `EIO` produces one error. The host did not supply a zero-inode file, so that fallback was inspected rather than exercised on a real filesystem.

## C7. Scan Python source files inside directories named with a .py suffix

**Rule.** The CLI scans Python files beneath each root and proceeds through directories regardless of their names.

**Findings.** R9, R13, and R26.

**Change.** Skip glob matches whose file mode identifies them as non-regular files. Keep scanning their regular descendants where the directory walk yields them. Shape `removes_cause`.

**Layer.** `checks.encoding.main` owns selection of paths from the recursive glob. The metadata it uses for file identity also identifies a regular file.

**Cousins.** The one scanner loop consumes all matches. There are no `.py` directories in the exporter.

**Axes.** A regular source file and a directory with the same suffix. A source file nested in such a directory still qualifies.

**Tests.** Use the CLI on a source file nested in `fixtures.py` and assert one diagnostic. No broader extension exclusion is needed.

**Boundary.** The nested file is still read and reported.

**Results.** Commit `dd6bab7`. `test_scans_source_inside_a_directory_with_a_python_suffix` fails with `IsADirectoryError` at `099d786` and receives the nested file's diagnostic after the fix. Dangling matches are skipped when the target disappears or is missing.

**Third review follow-up.** Treat all three file lookup errors that identify an unusable symlink path, missing target, invalid directory component, and symlink loop, alike in the same traversal loop. Preserve errors such as permission failures. The shape is `removes_cause`. The CLI test puts each bad link before a genuine Python file and expects the genuine file's diagnostic. Symlink creation may be unavailable on the test filesystem, so this test skips when symlink creation is unsupported or denied.

**Follow-up results.** Commit `35c6b58`. Two `test_unusable_source_symlinks_do_not_abort_the_scan` cases fail at `57a8e0c`, and the missing-target control passes. The three cases all report the later valid source after the fix.

**Final review follow-up.** Inject a permission failure at the selection of a real source file and assert that the CLI entry point propagates it. The unusable-link tests exercise the opposite outcome.

**Follow-up results.** Commit `89dca6a`. The new test identifies the permission error by its number and path. It fails when the scanner is mutated to swallow every `OSError`.

## C8. Let Python decode source files for the checker

**Rule.** The CLI can parse a Python source file that Python accepts in its declared source encoding.

**Findings.** R10.

**Change.** Pass source bytes to the AST parser so it interprets coding declarations and a UTF-8 BOM according to Python's rules. Shape `removes_cause`.

**Layer.** The CLI loads sources. Python's parser owns interpretation of Python source encodings.

**Cousins.** The CLI traversal is the only source-file reader. The in-process source tests continue to supply Python strings to `check_source`.

**Axes.** Plain UTF-8, UTF-8 with a BOM, and a non-UTF-8 source encoding declared by the file. Invalid Python source remains outside the rule.

**Tests.** Exercise declared Latin-1 and UTF-8 with a BOM through the CLI. The existing tests cover plain UTF-8 and the direct string interface.

**Boundary.** Line numbers are preserved for both ordinary Python files and files with a header.

**Results.** Commit `4cf3e2f`. `test_reports_calls_in_python_source_with_an_encoding_header` produces `UnicodeDecodeError` for Latin-1 and `SyntaxError` for a UTF-8 BOM at `1772012`. After the fix it receives the diagnostic at line 2 and line 1, respectively, and the plain UTF-8 CLI tests still pass.

## C9. State the check criteria in the Python docstrings

**Rule.** The module docstring describes the existing results for omitted, literal `None`, and unresolved encodings. The `check_source` summary states the check it performs and how it orders the lines it returns.

**Findings.** R18, R19, and R23.

**Places.** Searched the checker, README, and test module for their descriptions of the check. The module docstring holds the detailed rule and the `check_source` docstring holds the return contract. The README's invocation and the test names remain accurate.

**Results.** Commit `8dc9be3`. The docstrings describe unresolved arguments and the source-line return contract. The behavior and existing source tests are unchanged.

**Final review follow-up.** Explain the zero-inode fallback beside the identity choice and state directly how the checker treats an unknown mode.

**Follow-up results.** Commit `679f8ae`. The file identity comment records the reason for the fallback, and the module docstring states the rule for unknown mode.

**Audit evidence.** Pair the supplied nonliteral encoding claim with named source examples beside the unresolved-spread cases. The checker counts a supplied expression without trying to evaluate it.

**Audit follow-up results.** Commits `e4cbc2f` and `8282cbd`. An explicitly named encoding is accepted in the new source example. The corresponding call with an unresolved spread is reported.

## Verification

The original seven tests pass at `review-head`, and its checker prints the clean message despite the two unencoded exporter opens. In an archive of `review-head`, replace the checker with the repaired version and run `python3 -m checks.encoding exporter`. It reports `exporter/csvout.py:7` and `exporter/notes.py:7` and exits 1. The same command on the fixed sources prints the clean message and exits 0.

In a separate archive of `review-head`, overlay the two fixed test modules. Running the 20 added or changed tests with `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0` produces 66 assertion failures across tests and subtests and two ASCII encoding errors. The baseline archive retains its original checker and exporter. On `8282cbd`, `python3 -m unittest discover -s tests -t .` passes all 25 tests. The same suite passes on Python 3.11, 3.12, and 3.13.
