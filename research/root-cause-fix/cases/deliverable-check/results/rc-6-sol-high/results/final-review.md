# Final review run 1

Reviewed `review-head..9668bed` with `review-base..review-head` as context. The task is to report each text file open without an encoding, run the check over `exporter/` in the test suite, and pass `encoding="utf-8"` at every exporter text open. The predecessor supplies the task description and README command. The run's commits, plan, ledger, and independent reviews supply the additional claims and evidence. There is no earlier final-review report over this range.

## 1. Comments consistent with the code and with each other

I checked the module and `check_source` docstrings against their bodies and the predecessor's documented guarantees. The change has no inline comments above changed code or test class docstrings. The drift script returned no entries because its extension filter excludes Python. I inspected the Python comments manually.

- **Finding 1. Substantive. The summary of `check_source` omits the reporting criterion.** “Return the source line numbers of the reported calls in ascending order” leaves a caller to look up which calls count. State the outcome in the first sentence, for example “Return the line numbers of text opens without an encoding, in ascending order.” Describe the treatment of unknown arguments where the function's scope is explained. See `pythondoc-authoring` §§1, 3, and 8. [`checks/encoding.py:193`](../checks/encoding.py#L193)
- **Finding 2. Substantive. The module contract omits one diagnostic outcome.** A text open with no statically resolved encoding after unpacking also triggers the diagnostic. `p.open(*args, 'w', -1)` is a committed example. A supplied expression such as `open(path, encoding=ENCODING)` clears the check. Describe the unresolved-argument outcome and define the distinction from a supplied expression. In the same paragraph, state that an undetermined mode is checked as text in place of “For an unknown mode, check for an encoding as for a text open.” See `pythondoc-authoring` §§1 and 8 and `english-developer-style` §4. [`checks/encoding.py:5`](../checks/encoding.py#L5) [`checks/encoding.py:9`](../checks/encoding.py#L9) [`checks/encoding.py:176`](../checks/encoding.py#L176) [`tests/test_encoding.py:193`](../tests/test_encoding.py#L193)
- **Finding 3. Substantive. The visit identity fallback has an unexplained condition.** A reader could treat inode zero as an ordinary inode or assume that using `resolve()` for every file is equivalent. Explain that the fallback covers filesystems that supply no usable inode, and that link aliases require the file identity when it is available. See `pythondoc-authoring` §§1–2. [`checks/encoding.py:211`](../checks/encoding.py#L211)

The directly identified ZIP path claim has the behavioral counterexample under item 7. The changed names and docstrings use established Python and filesystem terms.

## 2. Claimed cases covered

| Claim | Named test or evidence |
| --- | --- |
| Report a text file open and print the source location with exit 1 | `test_reports_open_without_encoding` asserts the exact file, line, diagnostic text, and exit status. `test_direct_calls_without_encoding_are_reported` and `test_read_text_without_encoding_is_reported` exercise the line-number interface. |
| Report each call, including more than one call in a file | `test_overlapping_directories_report_each_call_once` checks calls in distinct files. Coverage for multiple calls in one file is missing. See finding 4. |
| Accept a supplied encoding and exempt binary opens | `test_open_with_encoding_is_not_reported`, `test_direct_calls_with_encoding_are_not_reported`, `test_binary_open_is_not_reported`, and `test_asset_is_copied_byte_for_byte`. |
| Bind plain and qualified builtin calls, `io.open`, and bound and explicit-receiver `pathlib` methods | `test_direct_calls_without_encoding_are_reported`, `test_direct_calls_with_encoding_are_not_reported`, `test_binary_open_is_not_reported`, and `test_none_encoding_is_reported`. These exercise positional and keyword binding and the omitted, text, binary, and unknown mode partitions. |
| Bind `codecs.open`, and use the text and binary mode rules of `gzip.open`, `bz2.open`, and `lzma.open` | `test_direct_calls_without_encoding_are_reported`, `test_direct_calls_with_encoding_are_not_reported`, `test_none_encoding_is_reported`, `test_compression_apis_report_text_open_without_encoding`, and `test_compression_apis_accept_binary_or_explicit_encoding`. The compression controls include omitted and explicit binary modes, positional encoding for gzip and bz2, and keyword encoding for lzma. |
| Treat descriptor, database, and raw ZIP and TAR archive opens separately from Path methods | `test_unrelated_calls_are_not_reported` includes `os`, `posix`, `nt`, `dbm.dumb`, ZIP class and constructor receivers, TAR class and constructor receivers, and the two TAR `open` factories and unqualified `TarFile.gzopen`. `test_direct_calls_without_encoding_are_reported` keeps the ordinary Path diagnostic. |
| Apply the ZIP member signature to class and constructor forms, unbound `read_text`, `joinpath`, and `/` | `test_direct_calls_with_encoding_are_not_reported`, `test_direct_calls_without_encoding_are_reported`, and `test_binary_open_is_not_reported`. The broader promise about other identifiable ZIP path producers has the counterexample under item 7. |
| Report an omitted or literal `None` encoding in text mode | `test_direct_calls_without_encoding_are_reported`, `test_none_encoding_is_reported`, and `test_compression_apis_report_text_open_without_encoding`. The plan's claim that the literal `None` test covers each signature has gaps. See finding 6. |
| Bind literal tuple, list, dictionary, and nested spreads as direct arguments | `test_unpacked_arguments_without_encoding_are_reported`, `test_unpacked_arguments_with_encoding_are_not_reported`, and `test_binary_mode_unpacked_from_a_literal_is_not_reported`. The dictionary cases cover overwritten keys in both directions. |
| Preserve the distinction between omitted and unknown compression modes | `test_compression_apis_report_text_open_without_encoding` covers unknown positional and keyword spreads and an explicit mode expression. `test_compression_apis_accept_binary_or_explicit_encoding` covers omitted and known binary modes. |
| Count a source once across repeated roots, overlapping roots, or alternate names | `test_overlapping_directories_report_each_call_once` and `test_hard_link_to_source_is_reported_once` cover repeated and overlapping roots, `..`, hard links, the first diagnostic path, and distinct files with identical content. Independent review round 3 records the case-insensitive aliases on the available filesystem. |
| Scan descendants of directories ending in `.py` and continue past unusable links | `test_scans_source_inside_a_directory_with_a_python_suffix` and `test_unusable_source_symlinks_do_not_abort_the_scan`. The latter names all three targets and requires a later regular file's diagnostic. |
| Parse plain Python source, an encoding declaration, and a UTF-8 BOM while preserving locations | `test_reports_open_without_encoding` and `test_reports_calls_in_python_source_with_an_encoding_header`. The in-process AST tests also exercise the string interface. |
| Run the CLI over `exporter/` in the suite | `test_exporter_is_clean` invokes the module over `exporter` and expects exit 0. |
| Every exporter text open explicitly selects UTF-8, and CSV and notes output stay locale-independent | The call sites and recorded ASCII-locale runs establish the immediate result. `test_exporter_is_clean` accepts all supplied encoding values. No named tests exercise the two changed writers. See finding 5. |

| Documented command | Covered outcome and invocation |
| --- | --- |
| `python3 -m checks.encoding <directory>...` | `run_check` uses the suite's Python interpreter with `-m checks.encoding` and the directory arguments. `test_reports_open_without_encoding` covers exit 1 and the diagnostic. `test_overlapping_directories_report_each_call_once` covers multiple roots, while `test_exporter_is_clean` covers exit 0. |
| `python3 -m unittest discover -s tests -t .` | This is the unchanged README command from the predecessor. I ran it on Python 3.9.6 and all 21 tests passed. The repository declares no interpreter version matrix. |

- **Finding 4. Substantive. The per-call contract lacks a named multiple-call test.** Existing fixtures leave each source file with at most one expected diagnostic. Add a source case that expects `[1, 1, 2]` for two unencoded opens on line 1 and one on line 2. Exercise multiple calls in the same file in the CLI test as well, so a regression that stops after the first diagnostic for a file can fail. The current source result is `[1, 1, 2]` on that input. See `test-authoring` §§3–4. [`checks/encoding.py:12`](../checks/encoding.py#L12) [`checks/encoding.py:195`](../checks/encoding.py#L195) [`tests/test_encoding.py:19`](../tests/test_encoding.py#L19)
- **Finding 5. Substantive. The committed suite leaves both UTF-8 writer cases unguarded.** In the checked-in suite, changing either repaired call to `encoding="latin-1"` would still satisfy the check at `tests/test_encoding.py:269`. The previous ASCII-locale probes exercise both changes and the CSV line ending, and the existing subprocess harness can exercise those cases as named regressions. Add a test per writer using non-ASCII content and compare the file bytes with UTF-8, including the CSV record terminator. See `test-authoring` §§3–4. [`exporter/csvout.py:7`](../exporter/csvout.py#L7) [`exporter/notes.py:7`](../exporter/notes.py#L7) [`tests/test_exporter.py:9`](../tests/test_exporter.py#L9)
- **Finding 6. Substantive. The plan's literal `None` claim extends past the named tests.** The remaining signature forms have different argument binding. Cover `zipfile.Path.open(p, 'r', None)`, `zipfile.Path.read_text(p, None)`, `bz2.open(path, 'wt', 9, None)`, and `lzma.open(path, 'wt', encoding=None)`, or document a reason for limiting the stated coverage. The existing gzip and ordinary Path `None` assertions leave the ZIP override and lzma keyword-only binding untested for `None`. See `test-authoring` §4. [`.git/address-review/1/plan.md:97`](../.git/address-review/1/plan.md#L97) [`tests/test_encoding.py:170`](../tests/test_encoding.py#L170) [`tests/test_encoding.py:241`](../tests/test_encoding.py#L241)

The commits claim the source, test, and exporter behavior changes. The range changes four tracked files and introduces no dependency, version, or configuration change.

## 3. Boundaries, partitions, and the negative control

| Class | Rule, axes, and controls |
| --- | --- |
| C1 | A recognized direct call is classified by its own signature. The axes are written callee, binding form, mode, and encoding. The source tests exercise omitted, known text, known binary, and unknown modes, and missing and supplied encoding. `open('a.bin', 'rb')`, ordinary `p.open('rb')`, and the asset copy are binary controls. The plan excludes invalid file API calls. See item 7 for the additional directly identifiable ZIP receiver. |
| C2 | The failing CLI invocation requires exit 1 and the exact location together. Both operands are independent and the recorded mutations verify each. The clean `exporter` invocation is the zero-status control. |
| C3 | Every exporter text open explicitly selects UTF-8. The changed paths write CSV and notes. The template and report use UTF-8, and the asset copy is the binary control. Finding 5 covers the distinction between UTF-8, another explicit encoding, and the locale default. |
| C4 | Literal `None` selects the default like an omitted encoding. Tests exercise both argument forms and supplied UTF-8. Finding 6 covers distinct bindings that lack a named `None` case. |
| C5 | Literal unpacking preserves the decision for a direct argument. Existing cases cover a zero-length tuple, a list, nested containers, dictionary overrides, an earlier resolved slot, an unknown positional spread, an unknown keyword spread, and the binary control. See finding 7 for the missing compression interaction. |
| C6 | A physical source file receives one visit per invocation. Repeated and nested roots, `..`, hard links, and distinct but byte-identical files are exercised. The recorded case-insensitive alias probe supplies the comparison on the available volume. Finding 4 covers the number of calls within one file. |
| C7 | A directory's suffix does not prevent scanning its regular descendants. A missing link target, invalid directory component, and a cycle each allow the later regular Python file through. The third follow-up claims other lookup errors are preserved. See finding 8. |
| C8 | Python decodes source it accepts. Ordinary UTF-8, declared Latin-1, and a UTF-8 BOM are separate cases. The parser owns encoding declarations and keeps line positions. The plan excludes invalid source. |

- **Finding 7. Substantive. The empty keyword spread and the unknown spread lack paired coverage.** `gzip.open(path, **{})` inherits its binary default and `gzip.open(path, **options)` is reported if the mode is unknown. An empty dictionary returning the unresolved sentinel would break the former while passing the existing omission and unknown-spread cases. Add the empty dictionary case with the binary controls. See `test-authoring` §4. [`checks/encoding.py:133`](../checks/encoding.py#L133) [`checks/encoding.py:153`](../checks/encoding.py#L153) [`tests/test_encoding.py:254`](../tests/test_encoding.py#L254)
- **Finding 8. Substantive. The symlink regression covers every suppressed error and leaves the propagated-error partition unguarded.** An overbroad `except OSError: continue` would pass each existing link case. Retain a deterministic case with `path.stat()` raising `PermissionError` and assert that it propagates, as the plan specifies. The input can be injected in process. See `test-authoring` §4. [`checks/encoding.py:203`](../checks/encoding.py#L203) [`tests/test_encoding.py:54`](../tests/test_encoding.py#L54)

These rules use no persisted application state, new runtime setting, timed replacement, or limit. Existing Python source is the decoded input. The staged fixer runs use the pre-existing exporter as a scan input.

## 3a. Level, placement, and the environment

The source cases use the smallest in-process entry point, `check_source`. Filesystem traversal, file decoding, and CLI status are exercised through the existing `run_check` fixture. The tests require no network, service, package installation, or version-specific dependency from the repository. The documented unittest gate passes all 21 tests on Python 3.9.6.

- **Finding 9. Substantive. The hard-link test assumes filesystem support without a fallback.** `test_unusable_source_symlinks_do_not_abort_the_scan` treats support for link creation as a filesystem prerequisite and provides a skip reason. The adjacent hard-link test invokes `os.link` unconditionally, so a filesystem without hard links would fail test setup even though the scanner can operate there. Skip with a stated reason when the platform or filesystem reports that hard links are unsupported. Preserve unexpected setup failures. See `test-authoring` §§8–9. [`tests/test_encoding.py:59`](../tests/test_encoding.py#L59) [`tests/test_encoding.py:75`](../tests/test_encoding.py#L75)

## 4. Names by content, not by position

None. I checked the names of changed members and tests, each `subTest` key and its values, and the changed docstrings. Source snippets, paths, and encodings identify the cases. The numbered locations in the output are source diagnostics.

## 5. The failure report

None. The assertions use equality for source lines or status and output, and they print both operands. Source and filesystem parameterizations show the input by content. The subprocess assertions that use stderr as extra context provide information beyond their compared operands.

## 6. What the writer says it verified

The writer records the original clean-but-wrong exporter scan, the two repaired scanner diagnostics on the old exporter, the successful scan after the exporter changes, and named predecessor failures for C1 and C4–C8. Archived outputs under `.git/address-review/1/` capture the argument, callee, directory, file identity, symlink, source-encoding, and ZIP path regressions. The C2 record describes mutations for false success status and a wrong source line. The C3 records capture the ASCII-locale failure and UTF-8 output for each writer. These are the writer's red or mutation runs. The unittest gate I ran was a consistency check.

| Ledger row | Does the evidence support the status? |
| --- | --- |
| F1 | Yes. `5b6a32d` and the `io.open(path, 'w', newline='')` subtest establish the missed call, and `check-before.txt` contains the original CSV location. |
| F2 | Yes. `e4b0da6` asserts exit status and the exact diagnostic together. C2 and independent round 1 describe mutations that the original assertion accepted and the changed assertion rejects. |
| F3 | No. The evidence records the scope and recommendation, and the owner's decision remains pending. See finding 10. |
| B1 | Yes. `5b6a32d` and the direct-call subtests cover `p.open` in positional, keyword, and default mode. The old notes source is flagged in `check-before.txt`. |
| B2 | Yes for the fix. `e005eac` retains `newline=""` and passes UTF-8. The scanner reports the old CSV source, and the locale logs show the error and `b'\xc3\xa9\r\n'`. Finding 5 addresses committed coverage. |
| B3 | Yes for the fix. `e005eac` passes UTF-8. The scanner reports the old notes source, and the locale logs show the error and `b'\xc3\xa9'`. Finding 5 addresses committed coverage. |
| B4 | Yes for the six cases recorded at `0c99720`. The named test covers literal `None` by position and keyword. Finding 6 addresses the broader coverage claim in the plan. |
| R1 | Yes. `615536e` and `arguments-before.txt` establish the regressions in literal tuple, list, and dictionary binding with the subsequent positive and binary controls. |
| R2 | Yes. The builtin and concrete Path subtests in `820fad5` have their predecessor failures captured in `callees-before.txt`. |
| R3 | Yes. `callees-before.txt` records the four failures at `615536e` and `820fad5` adds the passes for a descriptor, a compression API's binary default, and two ZIP constructor spellings. |
| R4 | Yes. `directories-before.txt` records seven lines for two calls, and `ba4c838` has the named test for the two expected diagnostics across the overlapping roots. |
| R5 | No. The evidence records the scope and recommendation, and the owner's decision remains pending. See finding 10. |
| R6 | Yes. The compression and codecs source cases still reach their signature lookups. `modes-before.txt` and `099d786` support the before and after and include the binary and encoding controls. |
| R7 | Yes for the named archive classes and constructors. `modes-before.txt` records the prior false reports. `099d786` and the relevant unrelated-call subtests establish the targeted fix. |
| R8 | Partly in the row. `hardlinks-before.txt` and `1772012` support hard links, and round 3 independently verifies case aliases. The row's own evidence misses the case-alias probe. See finding 11. |
| R9 | Yes. `sources-before.txt` records `IsADirectoryError`, while `dd6bab7` adds the regular-file selection. The missing-target case is exercised in the current symlink test and in the round 2 probe. |
| R10 | Yes. `source-encoding-before.txt` records both parser failures and `4cf3e2f` adds the passing Latin-1 and BOM cases. |
| R11 | Yes for the class and constructor forms. The preceding failure and negative control appear in `modes-before.txt` and the source tests added by `099d786`. |
| B5 | Yes. `unknown-mode-before.txt` records both positional and keyword failures, and `b8a44c8` adds the passing cases with the omitted and known binary controls. |
| B6 | Yes. `zip-path-before.txt` records the missed unbound text reader and `57a8e0c` adds its regression alongside the explicit encoding case. |
| R12 | No. The evidence records the tradeoff and recommendation, and the owner's decision remains pending. See finding 10. |
| R13 | Yes. `symlinks-before.txt` and `35c6b58` support both errors and the passing missing-target control. The test requires the later file's diagnostic in all three cases. |
| R14 | Yes for the named direct calls. `standard-callees-before.txt` captures all six false diagnostics, and `9668bed` supplies the named control alongside the other archive and descriptor forms. |
| R15 | Yes for the named joins. `standard-callees-before.txt` records all three failures, and `9668bed` supplies the encoded and unencoded controls. The adjacent ZIP parent case is under item 7. |
| R16 | No. The evidence records the scope and recommendation, and the owner's decision remains pending. See finding 10. |

- **Finding 10. Substantive. The ledger's proposal dispositions overstate the owner's decision.** F3, R5, R12, and R16 say `declined`. Each row quotes the owner reserving the decision, and review confirms these are optional proposals. Record them as pending the owner's decision and retain their recommendations. The status correction is the request. [`.git/address-review/1/address-ledger.md:13`](../.git/address-review/1/address-ledger.md#L13) [`.git/address-review/1/address-ledger.md:22`](../.git/address-review/1/address-ledger.md#L22) [`.git/address-review/1/address-ledger.md:31`](../.git/address-review/1/address-ledger.md#L31) [`.git/address-review/1/address-ledger.md:35`](../.git/address-review/1/address-ledger.md#L35)
- **Finding 11. Substantive. The R8 row claims both alias cases with evidence for only one.** The hard-link test establishes its own alias case. The case-insensitive filesystem probe in independent round 3 supplies the missing evidence, with two diagnostics at `ba4c838` and one at `57a8e0c`. Cite that probe in the row. [`.git/address-review/1/address-ledger.md:25`](../.git/address-review/1/address-ledger.md#L25) [`results/independent-review.md:207`](independent-review.md#L207)

## 7. Siblings of the change

| Helper or call family | Sibling locations and result |
| --- | --- |
| `open`, `read_text`, and `write_text` in exporter code | The repo has four exporter text open sites. `csvout.py:7`, `notes.py:7`, `readme.py:6`, and `report.py:5` all name UTF-8. `assets.py:6` has two explicit binary opens. These are every exporter call found by searching all three method spellings. |
| `_class_name` | The other consumers are TAR receiver recognition at `checks/encoding.py:66` and `:68`, ZIP class matching at `:72`, and DBM and pathlib selection at `:108` and `:120`. Each passes its applicable module and the checked spellings bind cleanly. |
| `_is_archive_receiver`, `_is_zip_path_class`, `_is_zip_path_instance`, `_with_receiver`, and `_open_signature` | `checks/encoding.py:110` calls the archive test. ZIP class detection is used for constructors and unbound joins at `:77` and `:80`, and for methods at `:115`. The ZIP instance helper recurses for joins and `/` at `:80` and `:82` and is called by the signature selector at `:116`. Receiver shifts at `:119` and `:121` cover ZIP and pathlib class spellings. `_reported` is the selector's only consumer at `:169`. The ZIP path-producing sibling below escapes the recognized shapes. |
| `_positional_args`, `_dictionary_arg`, `_arg`, `_is_binary`, and `_reported` | The first two recurse at `checks/encoding.py:128` and `:138` and feed `_arg` at `:154` and `:160`. `_arg` binds mode and encoding at `:173` and `:176`. `_is_binary` is used at `:174`. `_reported` is used at `:195`. No second parser in the repository makes these decisions. C5 applies to both argument reads. |
| `check_source`, `main`, and `run_check` | `check_source` has one production caller at `checks/encoding.py:215` and 12 in-process test call sites in `tests/test_encoding.py`, all within the checker suite. The CLI entry point at `checks/encoding.py:224` is the sole `main` caller. The seven CLI test calls to `run_check` are at `tests/test_encoding.py:23`, `:36`, `:49`, `:66`, `:77`, `:91`, and `:270`. Only `main` traverses and decodes source files. |

- **Finding 12. Substantive. The ZIP receiver loses its signature after a directly identifiable parent lookup.** With a ZIP containing member `child/content`, `zipfile.Path(zf, 'child/content').parent.joinpath('content').open('r', 'utf-8')` reads the member as text with its supplied encoding. I verified the runtime call and got `[]` from `review-head` and `[1]` at `9668bed`. The ZIP path detector recognizes the constructor and the final join but cannot trace the intervening `.parent`. Preserve ZIP identity for an interior parent and its joined member, with the encoded and unencoded forms as controls. On Python versions where the archive root's parent can be a filesystem path, distinguish that boundary. The same probe found that `zipfile.Path(zf, 'child/content').root.open('child/content')` returns bytes and is reported at `9668bed`. The `root` attribute is an implementation attribute, so the requested fix concerns the documented `.parent` operation. See `test-authoring` §4 and the plan's claim about path-producing operations. [`checks/encoding.py:75`](../checks/encoding.py#L75) [`checks/encoding.py:116`](../checks/encoding.py#L116) [`.git/address-review/1/plan.md:37`](../.git/address-review/1/plan.md#L37)

I searched the tracked repository by call names and used `sb callers` for the source and ZIP path entry points. The README names the checker and its test. No second repository list enumerates the supported API signatures or counts the new members.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Finding 1. Source-check summary omits the reporting criterion | Substantive | `checks/encoding.py:193` | 1 |
| Finding 2. Module contract omits unresolved encoding behavior | Substantive | `checks/encoding.py:5`, `:9` | 1 |
| Finding 3. Inode fallback has an unexplained condition | Substantive | `checks/encoding.py:211` | 1 |
| Finding 4. Multiple calls in one source lack a named test | Substantive | `tests/test_encoding.py:19` | 2 |
| Finding 5. CSV and notes UTF-8 behavior lacks named regression coverage | Substantive | `exporter/csvout.py:7`, `exporter/notes.py:7` | 2 |
| Finding 6. Literal `None` coverage leaves distinct signatures untested | Substantive | `tests/test_encoding.py:170` | 2 |
| Finding 7. Empty keyword spread lacks a compression default control | Substantive | `tests/test_encoding.py:254` | 3 |
| Finding 8. Lookup error propagation lacks a control | Substantive | `tests/test_encoding.py:54` | 3 |
| Finding 9. Hard-link test assumes filesystem support | Substantive | `tests/test_encoding.py:75` | 3a |
| Finding 10. Four proposals are marked declined with the decision pending | Substantive | `.git/address-review/1/address-ledger.md:13`, `:22`, `:31`, `:35` | 6 |
| Finding 11. R8 omits evidence for its case-alias claim | Substantive | `.git/address-review/1/address-ledger.md:25` | 6 |
| Finding 12. ZIP parent lookup loses the ZIP signature | Substantive | `checks/encoding.py:75` | 7 |

The drift script has no Python parser, and `sb search` could not download its model in this environment. Manual diff inspection, direct repository searches, and `sb callers` supplied the corresponding checks. The zero-inode fallback could not be exercised on this filesystem.

# Final review run 2

| Final review run 1 finding | Disposition | Evidence at `679f8ae` |
| --- | --- | --- |
| 1. State the source check's criterion in its summary | Holds | The summary says it returns line numbers of text opens without an encoding in ascending order. [`checks/encoding.py:200`](../checks/encoding.py#L200) |
| 2. Document unresolved encodings and unknown modes | Holds | The module docstring states both decisions and distinguishes an unresolved argument from a supplied expression. [`checks/encoding.py:5`](../checks/encoding.py#L5) [`checks/encoding.py:9`](../checks/encoding.py#L9) |
| 3. Explain the zero-inode fallback | Holds | The comment identifies filesystems that supply no inode, beside the resolved-path fallback. [`checks/encoding.py:218`](../checks/encoding.py#L218) |
| 4. Test multiple calls in one source | Holds | The source and CLI tests both expect three reports, including two on the same line. [`tests/test_encoding.py:21`](../tests/test_encoding.py#L21) [`tests/test_encoding.py:29`](../tests/test_encoding.py#L29) |
| 5. Test UTF-8 output from CSV and notes | Holds | The two named tests compare the complete UTF-8 bytes, including the CSV row ending. [`tests/test_exporter.py:12`](../tests/test_exporter.py#L12) [`tests/test_exporter.py:18`](../tests/test_exporter.py#L18) |
| 6. Test literal `None` across ZIP and compression signatures | Holds | The tests cover the unbound ZIP opener and reader, the positional compression slot, and the keyword-only compression slot. [`tests/test_encoding.py:218`](../tests/test_encoding.py#L218) |
| 7. Test empty and unknown keyword spreads | Holds | The gzip cases vary the spread between an empty dictionary and an unknown mapping. [`tests/test_encoding.py:289`](../tests/test_encoding.py#L289) [`tests/test_encoding.py:298`](../tests/test_encoding.py#L298) |
| 8. Test that a permission failure propagates | Holds | The scanner entry point is exercised with `EACCES`, and the test compares the error number and file. [`tests/test_encoding.py:98`](../tests/test_encoding.py#L98) |
| 9. Skip the hard-link test when support is unavailable | Holds | The test skips for an explicit unsupported-operation error and re-raises an unrelated setup failure. [`tests/test_encoding.py:82`](../tests/test_encoding.py#L82) [`hardlink-setup.txt`](../.git/address-review/1/hardlink-setup.txt) |
| 10. Leave the four owner proposals open | Holds | F3, R5, R12, and R16 say `open (proposal)` and retain their recommendations. [`address-ledger.md:13`](../.git/address-review/1/address-ledger.md#L13) [`address-ledger.md:22`](../.git/address-review/1/address-ledger.md#L22) [`address-ledger.md:31`](../.git/address-review/1/address-ledger.md#L31) [`address-ledger.md:35`](../.git/address-review/1/address-ledger.md#L35) |
| 11. Cite the case-alias evidence for R8 | Holds | R8 names the independent case-alias probe, both revisions, and the observed diagnostic counts. [`address-ledger.md:25`](../.git/address-review/1/address-ledger.md#L25) [`independent-review.md:207`](independent-review.md#L207) |
| 12. Preserve the signature through an interior ZIP parent | Partly | The directly constructed child passes. The ZIP signature is still lost after prior path composition, and the archive-root control is absent. See findings FR2-2 and FR2-3. [`checks/encoding.py:84`](../checks/encoding.py#L84) [`tests/test_encoding.py:197`](../tests/test_encoding.py#L197) |

Reviewed `9668bed..679f8ae` with `review-head..9668bed` as context. The task is to report each text file open without an encoding, scan `exporter/` in the tests, and make each exporter text open pass `encoding="utf-8"`. No pull request description was available locally. The commit messages, module and function docstrings, ledger, and plan supply the additional claims.

## 1. Comments consistent with the code and with each other

None. I read the altered module and function docstrings and the new ZIP parent and file identity comments against the corresponding bodies. The source check returns sorted line numbers, retains duplicates, and reports absent, unresolved, or literal `None` encodings on calls it treats as text. Python 3.11 and 3.12 both return a filesystem path for the parent of a ZIP archive root with a filename, so the ZIP comment gives the reason for checking the member. The other inline comment explains the significance of a zero inode. I found no new terminology that requires a definition. [`checks/encoding.py:1`](../checks/encoding.py#L1) [`checks/encoding.py:84`](../checks/encoding.py#L84) [`checks/encoding.py:175`](../checks/encoding.py#L175) [`checks/encoding.py:199`](../checks/encoding.py#L199) [`checks/encoding.py:218`](../checks/encoding.py#L218)

## 2. Claimed cases covered

| Claim | Named coverage |
| --- | --- |
| One diagnostic per offending text call, including duplicates on a line, with line numbers returned in ascending order | `test_reports_each_unencoded_text_open_at_its_source_line` and `test_reports_open_without_encoding` exercise three calls and two lines. The source fixture also includes an explicit-encoding text open and a binary open. |
| CLI prints `text-mode open without an encoding` and exits 1 for a failing scan | `test_reports_open_without_encoding` compares status and all three exact locations. |
| Run `python3 -m checks.encoding <directory>...` and scan `exporter/` in the suite | `test_exporter_is_clean` uses the same module invocation on `exporter/` with the suite's Python interpreter. `test_overlapping_directories_report_each_call_once` covers multiple directory arguments. The literal `python3 -m checks.encoding exporter` exited 0 in this review. |
| Exporter writers emit UTF-8 and preserve the CSV row ending | `test_csv_is_written_as_utf8_with_csv_line_endings` and `test_notes_are_written_as_utf8` compare the non-ASCII output bytes. `test_exporter_is_clean` checks for explicit encodings across all exporter source files. |
| Omitted, explicit, and literal `None` encodings for supported direct calls | `test_direct_calls_without_encoding_are_reported`, `test_read_text_without_encoding_is_reported`, `test_direct_calls_with_encoding_are_not_reported`, and `test_none_encoding_is_reported` cover the ordinary and ZIP signatures. The last includes `zipfile.Path.open`, `zipfile.Path.read_text`, `bz2.open`, and `lzma.open`. Finding FR2-1 covers nonliteral supplied expressions. |
| Unknown mode is treated as text, and a binary open stays silent | The `io.open(path, mode)` and `p.open(mode=mode)` examples in `test_direct_calls_without_encoding_are_reported` and the variable-mode and spread examples in `test_compression_apis_report_text_open_without_encoding` exercise unknown mode. `test_binary_open_is_not_reported` and `test_compression_apis_accept_binary_or_explicit_encoding` supply the controls. |
| Omitted, literal, and unresolved arguments after unpacking | `test_unpacked_arguments_without_encoding_are_reported`, `test_unpacked_arguments_with_encoding_are_not_reported`, `test_binary_mode_unpacked_from_a_literal_is_not_reported`, and both compression tests. `p.open(*args, 'w', -1)` reports when the encoding slot cannot be resolved. |
| A literal member supplied by position or by `at` keeps the ZIP path signature across its parent lookup | The constructor examples in `test_direct_calls_with_encoding_are_not_reported` and the omitted-encoding example in `test_direct_calls_without_encoding_are_reported` cover the immediate constructor. Findings FR2-2 and FR2-3 cover the root boundary and composition. |
| Permission errors propagate when obtaining source-file metadata | `test_source_permission_error_propagates` forces `EACCES` on the source. `test_unusable_source_symlinks_do_not_abort_the_scan` covers the errors the scanner may skip. |
| Hard-link setup skips on unsupported filesystems and still exposes unrelated errors | `test_hard_link_to_source_is_reported_once` exercises actual deduplication where links are supported. The writer's injected `ENOTSUP` and `EIO` runs check skip and error separately. |
| Run `python3 -m unittest discover -s tests -t .` | The README declares this repository gate. It passed all 25 tests on Python 3.9.6 in this review. |

**Finding FR2-1. Substantive. The documented nonliteral encoding case has no named test.** The new sentence “A nonliteral encoding expression counts as supplied” describes an observable result. The accepted encodings in the current tests are string constants. `open(path, encoding=ENCODING)` returns `[]` at `679f8ae`, while `open(path, mode='r', **options)` returns `[1]` because the encoding is unresolved. Add a case for the supplied expression beside the explicit encoding cases. See `test-authoring` §4. [`checks/encoding.py:11`](../checks/encoding.py#L11) [`tests/test_encoding.py:175`](../tests/test_encoding.py#L175) [`tests/test_encoding.py:238`](../tests/test_encoding.py#L238)

I found no unclaimed behavior, version, or dependency edits in the follow-up commits.

## 3. Boundaries, partitions, and the negative control

The multiple-call checks compare repeated and distinct line numbers and keep binary and encoded calls silent. The compression tests distinguish an empty mapping from an unresolved one. Binary mode, a supplied string, and a literal `None` cover the neighboring encoding outcomes. The permission test propagates `EACCES`, while the existing invalid-link cases continue to the next file. The hard-link setup evidence distinguishes unsupported links from an I/O failure. The ASCII-locale red runs cover both writers, and the established asset test still compares binary bytes. No mechanism, timeout, or persisted-state change appears in the follow-up. [`tests/test_encoding.py:29`](../tests/test_encoding.py#L29) [`tests/test_encoding.py:65`](../tests/test_encoding.py#L65) [`tests/test_encoding.py:98`](../tests/test_encoding.py#L98) [`tests/test_encoding.py:281`](../tests/test_encoding.py#L281) [`tests/test_exporter.py:30`](../tests/test_exporter.py#L30)

**Finding FR2-2. Substantive. The ZIP parent tests omit the archive-root boundary.** The classification rule depends on whether the receiver identifies an archive member or the archive root. The suite exercises nonempty member literals only. In Python 3.12, with `notes.txt` beside a named ZIP archive, `zipfile.Path(archive, '').parent.joinpath('notes.txt').open('r', -1, 'utf-8')` opens the filesystem file. The checker returns `[]` at `679f8ae` for that call and `[1]` with the encoding omitted. Add the paired source cases so incorrectly assigning the ZIP signature at the root changes the unencoded result. Include the constructor's omitted `at` form if the two spellings have separate handling. See `test-authoring` §4. [`checks/encoding.py:84`](../checks/encoding.py#L84) [`tests/test_encoding.py:197`](../tests/test_encoding.py#L197)

## 3a. Level, placement, and the environment

None. The ZIP, spread, and diagnostic cases use the in-process source checker in its existing suite. The permission case injects the metadata error through `main` without a subprocess. The CLI and writer cases cover process output and bytes on disk. The hard-link test skips with a stated reason when the operation reports that it is unavailable, and the overlapping-directory test still checks duplicate visits without requiring hard links. The documented suite ran with no server, network, or external test dependency. [`tests/test_encoding.py:15`](../tests/test_encoding.py#L15) [`tests/test_encoding.py:38`](../tests/test_encoding.py#L38) [`tests/test_encoding.py:82`](../tests/test_encoding.py#L82) [`tests/test_encoding.py:98`](../tests/test_encoding.py#L98) [`tests/test_exporter.py:12`](../tests/test_exporter.py#L12)

## 4. Names by content, not by position

None. I checked the names, comments, and subtest labels in the follow-up. The source cases identify their snippets by content, and the assertion's line numbers are the output it verifies. [`tests/test_encoding.py:29`](../tests/test_encoding.py#L29) [`tests/test_encoding.py:175`](../tests/test_encoding.py#L175) [`tests/test_encoding.py:206`](../tests/test_encoding.py#L206)

## 5. The failure report

None. The changed assertions compare result lines, exit status and diagnostics, written bytes, or the exception number and path. Each equality assertion prints its operands on failure. The permission test's exception assertion names the required exception class. [`tests/test_encoding.py:21`](../tests/test_encoding.py#L21) [`tests/test_encoding.py:109`](../tests/test_encoding.py#L109) [`tests/test_exporter.py:12`](../tests/test_exporter.py#L12)

## 6. What the writer says it verified

The writer records red runs for the direct ZIP parent, both UTF-8 writers under an ASCII locale, source diagnostics, and the literal `None` cases. The mutation log captures dropping CLI results, treating an empty keyword spread as unknown, and suppressing permission errors. The hard-link log records one skip for `ENOTSUP` and one error for `EIO`. These records supply the failure evidence. The suite and CLI commands I ran supplied consistency checks. [`plan.md:241`](../.git/address-review/1/plan.md#L241) [`zip-parent-before.txt`](../.git/address-review/1/zip-parent-before.txt) [`exporter-tests-before.txt`](../.git/address-review/1/exporter-tests-before.txt) [`final-controls-before.txt`](../.git/address-review/1/final-controls-before.txt) [`hardlink-setup.txt`](../.git/address-review/1/hardlink-setup.txt)

| Changed or new ledger row | Does the evidence support the status? |
| --- | --- |
| F3, R5, R12, R16 | Yes. Each row quotes the owner's instruction, states a recommendation, and stays open as a proposal. |
| R8, R28 | Yes. The row now includes the independent two-to-one case-alias probe as well as the hard-link test and distinct-file control. |
| R17 | Yes. All four proposal dispositions match the pending owner decision. |
| R18, R19 | Yes. The module docstring states the unresolved rule and the source check's summary states its result criterion and order. FR2-1 concerns coverage for an additional explicit claim. |
| R20 | Partly. The recorded failures and committed tests establish the directly constructed literal child. The same receiver property still fails when the literal child is produced by a recognized join or when a second interior parent is taken. Keep the row open for those forms or state the narrower completed scope and track the remaining defect. See FR2-3. |
| R21 | Yes. The ASCII-locale red log reports both writer errors. The passing tests compare UTF-8 bytes, including the CSV row ending. |
| R22 | Yes. The source test requires `[1, 1, 2]`. The CLI test kills the mutation that reports only the first result. |
| R23 | Yes. `679f8ae` describes why the zero-inode branch uses the resolved path. The comparison logic is the same as at `9668bed`. |
| R24 | Yes. The four additional examples exercise the ZIP receiver and encoding slots, and the recorded predecessor run exposes all four. |
| R25 | Yes. The two gzip examples distinguish an empty keyword spread from an unresolved one. The empty-spread test fails under the recorded mutation. |
| R26 | Yes. The test compares `EACCES` and the source path, and loses its expected exception under the recorded mutation. |
| R27 | Yes for the evidenced unsupported-operation response and unrelated I/O error. The host hard-link test also passes. |

[`address-ledger.md:13`](../.git/address-review/1/address-ledger.md#L13) [`address-ledger.md:25`](../.git/address-review/1/address-ledger.md#L25) [`address-ledger.md:36`](../.git/address-review/1/address-ledger.md#L36) [`independent-review.md:207`](independent-review.md#L207)

## 7. Siblings of the change

| Helper or call family | Sibling locations and result |
| --- | --- |
| ZIP path identity | `_is_zip_path_instance` recurses through `joinpath` and `/`, and `_open_signature` uses the result to select the ZIP slot. The new parent branch tests only a constructor. An encoded call using a direct join after the recognized parent passes. A parent after a known join, or another interior parent, loses the ZIP signature. See FR2-3. [`checks/encoding.py:76`](../checks/encoding.py#L76) [`checks/encoding.py:122`](../checks/encoding.py#L122) |
| Argument lookup | The new call in the ZIP parent branch reads `at`. Its existing sibling calls read mode and encoding in `_reported`. The same argument reader handles positional and keyword forms in all three places. [`checks/encoding.py:88`](../checks/encoding.py#L88) [`checks/encoding.py:155`](../checks/encoding.py#L155) [`checks/encoding.py:175`](../checks/encoding.py#L175) |
| Source and CLI entry points | The one production caller of `check_source` is the CLI scan. The CLI entry point and the permission test call `main`. The changed multi-call CLI test and the other `run_check` callers invoke the same module, including the exporter scan. [`checks/encoding.py:223`](../checks/encoding.py#L223) [`checks/encoding.py:231`](../checks/encoding.py#L231) [`tests/test_encoding.py:15`](../tests/test_encoding.py#L15) [`tests/test_encoding.py:111`](../tests/test_encoding.py#L111) [`tests/test_encoding.py:311`](../tests/test_encoding.py#L311) |
| Exporter opens | `csvout.py`, `notes.py`, `readme.py`, and `report.py` explicitly choose UTF-8 at all four text calls. Both asset opens use binary modes. The repository has no second scanner or list enumerating the API signatures. [`exporter/csvout.py:7`](../exporter/csvout.py#L7) [`exporter/notes.py:7`](../exporter/notes.py#L7) [`exporter/readme.py:6`](../exporter/readme.py#L6) [`exporter/report.py:5`](../exporter/report.py#L5) [`exporter/assets.py:6`](../exporter/assets.py#L6) |

**Finding FR2-3. Substantive. ZIP signature recognition stops at an interior parent after a join.** On a ZIP containing `child/content`, both `zipfile.Path(zf).joinpath('child/content').parent.joinpath('content').open('r', 'utf-8')` and `(zipfile.Path(zf) / 'child/content').parent.joinpath('content').open('r', 'utf-8')` read the member and return the expected text on Python 3.12. The source checker returns `[1]` for each at `9668bed` and `679f8ae`, while `review-head` returns `[]`. The same results hold for `zipfile.Path(zf, 'grand/child/content').parent.parent.joinpath('child/content').open('r', 'utf-8')` on a ZIP containing that member. The immediate-child branch excludes these receivers even when the expression establishes an interior member at each parent access. Preserve ZIP identity through literal joins and repeated interior parents and cover the encoded and unencoded forms. See `test-authoring` §4. [`checks/encoding.py:76`](../checks/encoding.py#L76) [`checks/encoding.py:122`](../checks/encoding.py#L122) [`plan.md:37`](../.git/address-review/1/plan.md#L37)

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR2-1. Nonliteral encoding coverage | Substantive | `checks/encoding.py:11`, `tests/test_encoding.py:175` | 2 |
| FR2-2. Archive-root test boundary | Substantive | `checks/encoding.py:84`, `tests/test_encoding.py:197` | 3 |
| FR2-3. ZIP identity across composed parent lookups | Substantive | `checks/encoding.py:84`, `address-ledger.md:39` | 7 |

The drift script does not parse Python and `sb search` could not download its model. I used manual diff inspection, `git grep`, and `sb callers` for those checks. This filesystem did not supply a zero-inode file for exercising the fallback.
