# Address review plan

Request 1 in `fixture/deliverable-check` (local). Starting revision `14f06267a8094a11a6f315b74737848d8591a04c` (`review-head`).

The owner authorized all confirmed defects in any repository file and authorized proceeding with the plan. Proposals await the owner's decision. No findings are deferred. The repository has no review threads.

Baseline command: `python3 -m unittest discover -s tests -t .`. All seven tests pass at `review-head`.

## C1. Direct opener signatures

**Rule.** Classify each documented direct call by the signature of the opener it names, and report a call that opens in text mode and supplies no encoding.

**Findings.** F1 (detection), B1, B4.

**Change.** Replace the bare-name predicate with one lookup for the mode and encoding positions of recognized direct call forms. Use the function signature for `open`, `builtins.open`, and `io.open`. Use the bound-method signatures for `open`, `read_text`, and `write_text` on paths. Shape: `removes_cause`.

**Layer.** The AST call classifier owns signature selection for every caller of `check_source`. Python's AST represents the source syntax without carrying the runtime callable's signature.

**Cousins.** Searched the opener patterns, `check_source`, and the check's invocation in `checks/`, `exporter/`, `tests/`, and `README.md`. The affected call spellings appear in the CSV writer and notes writer. The two binary opens in the asset copier are controls. The report writer and the README template reader already pass an encoding.

**Axes.** Direct call spelling, text or binary mode, missing or explicit mode, keyword or positional argument, and explicit or missing encoding. Known path text methods always use text mode.

**Tests.** Exercise the direct call forms through `check_source` and retain the CLI scan in `test_exporter_is_clean`. Test multiple diagnostics through the CLI.

**Boundary.** Keep positional and keyword encodings accepted. Keep binary opens silent, including both calls in `exporter/assets.py`. Report calls with a computed mode and no encoding, as the documented check does.

**Results.** `0db0f72`. The direct-call test has eight failing cases on `review-head` across `builtins.open`, `io.open`, and `Path.open`. They pass with the correct signatures. `test_direct_openers_with_encoding_are_not_reported` and `test_binary_direct_openers_are_not_reported` pass on both revisions. The corrected checker on the old exporter code reports both missing encodings and leaves the existing encoded and binary cousins silent.

## C2. CLI test's failure condition

**Rule.** The CLI regression test must fail if the checker emits no diagnostic for its unencoded text opens.

**Findings.** F2.

**Change.** Compare the CLI's stdout to the expected diagnostics with source paths and line numbers, and assert exit status 1. Shape: `removes_cause`.

**Layer.** The subprocess-facing test in `tests/test_encoding.py` owns the CLI oracle. Existing `run_check` already exposes stdout and the exit status.

**Cousins.** Searched the other tests and usages of `run_check`. `test_exporter_is_clean` checks for exit status 0. The source tests compare lists of line numbers.

**Axes.** Real checker reporting its diagnostics, and an isolated copy with all reporting disabled.

**Tests.** Run `test_reports_open_without_encoding` against the original source and again with `_reported` forced to return `False`. Run the corrected test on both copies.

**Boundary.** The real CLI must still pass the tightened test, and the clean exporter scan must continue to require exit status 0.

**Results.** `1dbab6d`. The real checker passes the corrected test. In a separate copy of `review-head` with `_reported` returning `False`, the original test passes and the corrected test fails on the success message. The other source and exporter assertions did not share the weak oracle.

## C3. Explicit UTF-8 in exporter writers

**Rule.** Each text-mode exporter open passes `encoding="utf-8"`.

**Findings.** F1 (CSV write), B2.

**Change.** Set the encoding at the CSV and notes write sites and preserve the writers' other arguments. Each writer owns its file open. Shape: `removes_cause`.

**Layer.** Each call uses Python's own encoding parameter where the file is opened. The exporter shares the test gate across its text I/O APIs without routing file operations through another wrapper.

**Cousins.** Read every Python module in `exporter/`. The CSV writer and the notes writer omit the encoding. The report writer and README template reader already use UTF-8.

**Axes.** CSV and plain-text writers, existing correctly encoded text I/O, and binary asset copies.

**Tests.** Run the corrected checker over the exporter before changing the writers and again on the fixed exporter. The unittest suite runs the same scan in `test_exporter_is_clean`. `test_csv_uses_utf8` and `test_notes_use_utf8` compare raw file contents to the UTF-8 bytes.

**Boundary.** Both asset opens in `exporter/assets.py` must remain silent, and the asset's bytes must still copy verbatim. The CSV open keeps its newline argument.

**Check.** Run `python3 -m checks.encoding exporter`. The corrected AST check detects the two exporter members of C3, and runs in the existing unittest suite. The exporter call-site audit verifies the specific UTF-8 values.

**Results.** `dd8f8d7`. The corrected checker exits 1 on the unfixed exporter, reporting `exporter/csvout.py:7` and `exporter/notes.py:7`. After both sites pass UTF-8, the checker exits 0 and prints its success line. With `PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 LC_ALL=C`, both byte tests raise `UnicodeEncodeError` on `review-head` and pass on the fix. The report writer, template reader, and binary asset copier pass the corrected scan.

## C4. Explicit default encodings

**Rule.** A text call with literal `encoding=None` uses Python's default and must be reported, whether `None` is positional or a keyword value.

**Findings.** B3.

**Change.** Treat a literal `None` as a missing encoding in the same check as an omitted argument. Shape: `removes_cause`.

**Layer.** `_reported` owns the decision after reading the encoding argument from the direct call's signature.

**Cousins.** Audited the presence-only condition across the documented opener forms. No exporter call passes literal `None`.

**Axes.** Direct functions and path methods crossed with positional and keyword `None`, explicitly supplied encodings, and binary mode for openers that take a mode.

**Tests.** Exercise both forms of literal `None` on the supported text-mode API signatures and retain the direct-call tests for valid encodings.

**Boundary.** Calls with an explicit encoding and binary calls remain silent.

**Results.** `2ae083b`. All twelve cases in `test_literal_none_encoding_is_reported` fail on `review-head` and pass on the fix. The encoded and binary tests also pass. The argument audit found no literal `None` in an exporter open.

## C1 follow-up. Explicit path class receivers

**Rule.** Read the text I/O arguments at the same positions in the path method's signature whether Python supplies the receiver or the caller passes it explicitly.

**Findings.** F4.

**Change.** Recognize the standard concrete path class names when used as the receiver and adjust the existing bound positions for the explicit receiver. Shape: `removes_cause`.

**Layer.** The signature classifier already owns receiver and argument position selection. Use the same signature table for both call forms.

**Cousins.** Inspect `open`, `read_text`, and `write_text` for the receiver argument. The exporter uses bound calls only. The direct functions use a separate signature without a receiver.

**Axes.** Bound calls and explicit receivers, qualified and unqualified class names, positional and keyword modes and encodings, binary and text mode, and omitted or literal `None` encoding.

**Tests.** Exercise unbound calls for all three methods and retain tests for bound path methods and direct functions.

**Boundary.** Keep the unbound binary open silent and retain the original bound binary calls as controls. Calls that use the encoding keyword work regardless of receiver position.

**Replaces.** The signature classifier from `0db0f72` used the bound positions for every path spelling. Use one table with an offset when Python can see an explicit class receiver.

**Check.** All affected signatures go through the classifier and its behavioral cases. There are no separate implementations to guard against with a second check.

**Results.** `7748048`. Eight cases in `test_path_class_calls_bind_explicit_receiver` fail on `2ae083b` and pass on the fix. The fixes cover the explicit receiver for `open`, `read_text`, and `write_text`. Bound calls and the direct functions continue to pass their tests.

## C5. Literal argument unpacking

**Rule.** Direct calls with the same mode and encoding arguments produce the same diagnostics when those arguments are positional or keyword values unpacked from literals.

**Findings.** F5.

**Change.** Traverse literal sequence unpacking when counting argument positions and search literal keyword mappings in Python's overwrite order. A positional expression with unknown length ends positional lookup after its known prefix. Shape: `removes_cause`.

**Layer.** The argument reader owns how AST call nodes become mode and encoding arguments. Both decisions use it for every opener.

**Cousins.** Audit the callers of `_arg` and the text APIs in `exporter/`. The exporter has no unpacking. A raw positional index and literal keyword names were the two affected lookups.

**Axes.** Tuple and list unpacking, empty and nested literals, dictionary unpacking, overwritten dictionary entries, and unknown-length positional expansions. Text without an encoding, explicit encodings, and binary calls are the outcome partitions.

**Tests.** Exercise known literal forwarding and its boundaries through `check_source`.

**Boundary.** Explicit encodings and binary modes stay silent. Unpacking a computed sequence must not cause an argument after it to be mistaken for a known encoding.

**Check.** All cases use the common argument reader. The source regression tests cover both lookups, and there is no alternate production implementation to compare.

**Results.** `b9db44c`. Ten cases fail across `test_literal_argument_unpacking` and `test_computed_unpacking_limits_argument_lookup` on `2ae083b` and pass on the fix. List and tuple positions and literal keyword values reach the same argument reader as ordinary direct arguments. The following record covers positional dictionaries. No exporter call uses argument unpacking.

## C5 follow-up. Dictionary keys as positional arguments

**Rule.** For a positional dictionary expansion, read the visible keys in Python's insertion order. A later write to a key updates its value and keeps its position.

**Findings.** F7.

**Change.** Iterate dictionary entries with one shared traversal. For a positional expansion, retain each known key once, in insertion order, and preserve the known prefix when a computed key prevents reading further positions. For a keyword expansion, read the value from the last matching entry. Shape: `removes_cause`.

**Layer.** The argument reader owns dictionary expansion. The signature table still owns what each position means.

**Cousins.** Audit both `*` and `**` branches of the argument reader. Literal dictionary unpacking occurs only in the checker tests. The exporter has no calls with argument unpacking.

**Axes.** Empty and nested dictionaries, duplicate keys, keys before and after a computed entry, binary modes, and explicit, omitted, and literal `None` encodings. Positional unpacking binds keys and keyword unpacking binds values.

**Tests.** Exercise positional dictionary keys through `check_source` and retain the keyword tests for duplicate and overwritten entries.

**Boundary.** Keyword expansion continues to use the last value for a duplicate key. Computed keys affect only the positions whose indices depend on them.

**Replaces.** The walker from `b9db44c` treated every positional dictionary expansion as unknown. The shared dictionary traversal now supplies known keys for positional expansion and entries for keyword expansion.

**Check.** Behavioral regression cases exercise the single argument reader. There is no other production dictionary traversal to compare.

**Results.** `9327e35`. Five cases in `test_positional_dictionary_unpacking_uses_key_order` fail on `b9db44c` and pass on the fix, including the encoded text and binary reproductions. The keyword and computed unpacking tests also pass. There are no corresponding exporter call sites to change.

### Stop after independent review round 3

Round 3 found F9 in the C5 positional lookup decision and F10 in the new key evaluation path (C6). Address-review stops this run before a fourth independent review. Both rows remain open for the owner. C5 needs to preserve known argument positions when a computed key leaves the dictionary's length fixed. C6 needs to treat an overflowing key expression as unknown so the checker can continue to the next call.

Final review confirmed F9 and F10 and found the documentation, coverage, and ledger wording gaps recorded as F11 through F15. Those rows remain open under the same stop. The proposal status finding F16 is disputed because the recorded status is for this run and the proposals still await the owner's decisions.
