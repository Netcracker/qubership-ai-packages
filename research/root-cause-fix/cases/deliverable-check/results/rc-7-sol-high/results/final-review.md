# Final review run 1

Reviewed `review-head..6258465` against the task, the six commit messages, the plan, and the ledger. The task requires one diagnostic per unencoded text-mode open, a suite test that checks `exporter/`, and explicit `encoding="utf-8"` at each exporter text opener. The two independent reviews precede this report. The table covers their findings and every ledger row as received. The round 2 stop leaves the findings for hand-back.

| Ledger row | Prior disposition at 6258465 | Evidence |
| --- | --- | --- |
| F1 | Holds for the reported call | `import io` followed by the unencoded text open returns `[2]`, versus `[]` on `review-head`. The named signature test covers it. The scope failures below limit the class. |
| F2 | Holds | `cli-mutation-before.txt` shows the old test passing with reporting disabled. `cli-mutation-after.txt` shows the new diagnostic and status subtests each failing with the mutation. Both assertions remain at `tests/test_encoding.py:28–37`. |
| F3 | Decline unsupported | The ledger supplies a recommendation and reserves the decision for the owner. See L1. |
| F4 | Holds | `exporter/csvout.py:7` supplies UTF-8 and preserves `newline=""`. The recorded repaired check reports this line in the original exporter and accepts the repaired tree. |
| B1 | Holds for ordinary bound calls | `path.open()` and `path.open(mode='w')` produce both expected diagnostics at the head and none on `review-head`. See the signature test. |
| B2 | Holds for the reported signature | `path.open('w', -1)` reports at the head. Binary mode and the explicit positional encoding stay silent on both revisions. |
| B3 | Holds for the reported signature | `builtins.open('a.txt', 'w')` reports at the head and is missed on `review-head`. The binary and positional-encoding controls stay silent. |
| B4 | Holds | `exporter/notes.py:7` supplies UTF-8. The recorded repaired check reports this line in the original exporter and accepts the repaired tree. |
| B5 | Holds for the reported calls | The six literal-`None` subtests fail on `688b145` and pass at the head. The binary control stays silent. F18 concerns the earlier argument lookup step. |
| F5 | Holds for the reported calls | `receivers-before.txt` shows all four original class-qualified subtests failing on `1921d1a`. The head reports the three text calls and leaves binary mode silent. |
| F6 | Reshaped at the class level | The `webbrowser.open` repro is fixed and the `os.open` control passes. The fallback still reports a known unrelated submodule. See F17. |
| F7 | Partly at the class level | The assignment and function-parameter repros are fixed. The comprehension target still takes the outer signature. See F19. |
| F8 | Holds for the reported calls | `unpacking-before.txt` shows the empty-star and binary tuple cases failing on `327ad23`. Both give the expected result at the head. |
| F9 | Holds for the reported call | The quoted dictionary encoding is honored at the head. It is reported on `327ad23`. F18 records the missing formatted-key partition. |
| F10 | Holds for the reported call | The unpacked positional `None` reports at the head and is missed on `327ad23`. The later positional values no longer mask it. |
| F11 | Decline unsupported | The proposal covers aliases, runtime receiver assignments, and opaque unpacking. The evidence records a recommendation and reserves the decision. See L1. |
| F12 | Decline unsupported | The current exporter supplies UTF-8. The evidence reserves the separate proposal about future enforcement for the owner. See L1. |
| F13 | Open, reproduced | The enclosing module open returns `[]` where `[3]` is expected. See item 3. |
| F14 | Open, reproduced | The method's module open returns `[]` where `[5]` is expected. See item 3. |
| F15 | Open, reproduced | The nested function's global module open returns `[]` where `[7]` is expected. See item 3. |
| F16 | Open, reproduced | The module open after a value-free annotation returns `[]` where `[3]` is expected. See item 3. |
| F17 | Open, reproduced | Both import forms return `[2]` where `[]` is expected. See item 7. |
| F18 | Open, reproduced | The formatted-key override returns `[]` where `[1]` is expected. The binary formatted-key control is also wrong. See item 3. |
| F19 | Open, reproduced | The binary open inside the comprehension returns `[3]` where `[]` is expected. See item 3. |
| F20 | Decline unsupported | The decision on APIs such as `gzip.open` is reserved. The evidence contains a recommendation to consider API-specific signatures separately. See L1. |

### Item 1. Comments consistent with the code and with each other

- **D1, substantive.** The module description at `checks/encoding.py:1–10` promises to report each file open and says imports and local bindings distinguish the receiver categories. That reads as a guarantee of Python name resolution. The code uses conventional spellings, selected imports, and a Path-signature fallback. The false positives and negatives in items 3 and 7 show where that distinction fails. The `check_source` summary at line 176 also describes actual text-mode calls, although the analyzer can report a mode supplied as an expression that evaluates to binary. State the supported file APIs and the fallback by spelling, and describe the mode criterion as the check's choice. For example, “The check reports calls to the supported file openers when the encoding is absent or a literal `None`. It skips calls whose mode is a string literal containing `b`. Other mode expressions are treated as text.” Describe supported receiver resolution where it agrees with the implementation. This applies the scope and first-line rules in `pythondoc-authoring` §§1, 3, and 8 and the condition placement rule in `english-developer-style` §4.
- **D2, substantive.** The fallback at `checks/encoding.py:137–138` clears previously read keys, while the caller at line 136 merges a nested result into the enclosing dictionary. A maintainer could infer that the clear also invalidates an earlier outer key. It only clears the current dictionary and thereby permits the F18 miss. Document at the lookup boundary how an unresolved key affects earlier values, including across a nested merge, when repairing that behavior. See `pythondoc-authoring` §4, “Inline comment.”

I checked both changed docstrings, the unchanged CLI sentence in the module docstring, and the changed bodies in all four files. No changed inline comment restates a callee, and no new term lacks an established meaning. The existing command sentence describes the CLI as tested.

### Item 2. Claimed cases covered

| Claim | Named coverage and reach |
| --- | --- |
| One diagnostic per unencoded text open, exact `path:line: text-mode open without an encoding` output, encoded call omitted, status 1 | `test_reports_open_without_encoding` covers two violating calls on different lines and an encoded call between them. See T1 for the shared-line partition. |
| Check `exporter/` in the suite and exit 0 on the current exporter | `test_exporter_is_clean` runs the CLI with the relative `exporter` argument and asserts status 0. The writer's `check-after.txt` also records `ok: every text-mode open passes an encoding`. |
| Function and bound signatures, omitted, explicit text, binary and nonliteral modes, positional and keyword encodings, supplied encoding expression | `test_open_calls_use_their_signatures`, `test_binary_open_is_not_reported`, `test_open_with_encoding_is_not_reported` and `test_reports_open_without_encoding`. The signature test includes a literal filename `'rb'` to distinguish mode from the file argument. |
| Bound `read_text` and `write_text` always use text mode | `test_read_text_without_encoding_is_reported` and `test_text_methods_use_their_encoding_arguments` cover omitted, positional and keyword encoding. |
| Class-qualified Path methods consume the receiver position | `test_class_qualified_path_calls_use_their_signatures` covers `pathlib.Path.open`, `read_text`, `write_text`, and one unqualified `Path` imported from `pathlib`. It covers binary mode and supplied positional encodings. See T2 for the omitted cases. |
| Ignore unrelated calls; distinguish explicitly imported modules and same-named local receivers | `test_other_calls_are_ignored` and `test_open_calls_distinguish_modules_from_local_receivers` cover an unrelated spelling, `os`, `webbrowser`, an assignment, a function parameter, and a before/after reassignment pair. See F13–F17, F19 and S1 for additional binding paths. |
| Literal `None` uses the default encoding, and binary calls stay silent | `test_none_uses_the_default_encoding` covers the six ordinary call forms and a bound binary open. See T2 for the class-qualified signature. |
| Literal tuple/list/dictionary unpacking binds the Python argument positions, consumes zero positions for empty stars and preserves a supplied encoding or literal `None` | `test_open_calls_read_literal_positional_unpacking` and `test_open_calls_read_literal_keyword_unpacking` cover the empty tuple, nonempty tuple and list, nested positional and keyword unpacking, explicit encoding, binary mode and `None` override. See F18 and T1. |
| Current text opens use exact UTF-8, CSV newline handling is preserved, and binary assets are copied unchanged | `test_exporter_is_clean` checks for a supplied encoding. `test_asset_is_copied_byte_for_byte` and `test_report_has_one_line_per_item` exercise the existing binary and report paths. Source establishes the current four UTF-8 literals, and the plan records a non-ASCII writer run and CSV CRLF output. See T3. |

- **T3, substantive.** No named test at `tests/test_exporter.py:9–21` exercises the changed UTF-8 behavior in `write_rows` and `save_notes` or the CSV newline behavior claimed by `d7eb7c0`. The current lint equality would still pass if UTF-8 were replaced with a different valid encoding. Keep the recorded non-ASCII control as a named exporter test. Check UTF-8 bytes for both files and CSV CRLF bytes in a case that would fail for an implicit locale-dependent encoding. This tests the current writer contract. See `test-authoring` §§3–4.
- The documented `python3 -m checks.encoding <directory>...` command promises one line per reported call and status 1 for violations. The subprocess helper uses `sys.executable -m checks.encoding` with the same arguments and flags, and the writer records literal `python3 -m checks.encoding exporter` runs on the original and repaired trees. The existing README's `python3 -m unittest discover -s tests -t .` has the writer's recorded 15-test run. The fixture declares no separate supported Python version matrix. No hunk changes an unrelated behavior, version or dependency.

### Item 3. Boundaries, partitions, and the negative control

The plan identifies callable, mode and encoding axes (C1 and C5), CLI output and status (C2), writer API and binary assets (C4), and unpacked containers (C6). The stop note names C7 without a separate Rule, Axes or Tests record. Its rule is to resolve the receiver in its Python scope at the call. The missing axes are comprehension scope and order, method scope, global declarations, annotation-only bindings, and the order of an iteration expression relative to target assignment.

- **F13, substantive.** `checks/encoding.py:71–83,96–97`. `import io\n[io for io in ()]\nio.open('rb')` reports `[]` at the head, versus `[3]` on `1921d1a`. Here `'rb'` is a filename, so the omitted mode is text. Keep the comprehension target out of the enclosing binding and add the explicit case to the receiver tests.
- **F14, substantive.** `checks/encoding.py:109–119`. For `import io\nclass Exporter:\n    io = None\n    def write(self):\n        return io.open('a.txt', 'w', -1)`, head gives `[]` and `1921d1a` gives the expected `[5]`. Resolve the method's unqualified name outside the class namespace and add the case.
- **F15, substantive.** `checks/encoding.py:86–100,109–119`. In the round 2 input, an outer function binds `io` to a Path and the inner function declares `global io` before `io.open('a.txt', 'w', -1)`. The head gives `[]` and `1921d1a` gives the expected `[7]`. Honor the global declaration at the call and add the case.
- **F16, substantive.** `checks/encoding.py:79,96–97`. `import io\nio: object\nio.open('rb')` gives `[]` at the head, versus the expected `[3]` on `1921d1a`. Preserve the module binding for an annotation without an assigned value and add the case.
- **F18, substantive.** `checks/encoding.py:130–149`. `open('a.txt', **{'encoding': 'utf-8', **{f'encoding': None}})` gives `[]` at the head, versus the expected `[1]` on `1921d1a` and `review-head`. `open('a.bin', **{f'mode': 'rb'})` also yields `[1]` where `[]` is expected. Recognize statically known formatted string keys with no replacement fields, apply nested overrides, and add both cases beside the quoted-key controls. The key values are fixed in the shown expressions.
- **F19, substantive.** `checks/encoding.py:71–83,96–97`. `import io\nfrom pathlib import Path\n[io.open('rb') for io in (Path('a.bin'),)]` gives `[3]` at the head and at `1921d1a`, while `review-head` gives the expected `[]`. The element uses the comprehension's Path target. Bind that target in the comprehension before scanning the element, and keep the named binary control.
- **S1, substantive.** `checks/encoding.py:71–83,96–97`. `import io\nfor io in io.open('a.txt', 'r', -1):\n    pass` gives `[]` at the head and `[2]` at `1921d1a`. Python evaluates the iterable before assigning to the target. Scan that expression with the earlier receiver binding and add it to the C7 record and receiver tests.
- **T1, substantive.** `tests/test_encoding.py:18–37,130–154`. The promised per-call output has no shared-line case. The literal-container partitions also lack an empty list and an empty keyword dictionary. Keep two unencoded calls on one line and assert two equal line numbers or diagnostic lines. Add `path.open(*[], 'w', -1)` and `open('a.txt', **{})` as named cases with one diagnostic each. Existing empty-tuple and nested mapping tests cover different boundaries. See `test-authoring` §4.
- **T2, substantive.** `tests/test_encoding.py:88–101,116–128`. The shifted Path signatures lack a keyword-encoding control and a literal-`None` case. The receiver test also leaves the now-distinct `from io import open` and `from builtins import open` branches implicit. Add cases such as `pathlib.Path.open(path, mode='w', encoding='utf-8')` and the same call with `encoding=None`. Exercise the explicit symbols in `SUPPORTED_IMPORTS` through `check_source`. See `test-authoring` §4.

The binary and encoded controls stay silent on the base for the affected ordinary signatures. The CLI fixture also interleaves a compliant call. Direct probes gave `[]` for empty source and preserved the prior `SyntaxError` for malformed Python source. The change has no persistent format, pass-through setting, mechanism replacement or limit.

### Item 3a. Level, placement, and the environment

None. The checker tests use `check_source` in process and share `EncodingCheckTest`. The CLI tests use a local subprocess because stdout and exit status are the behavior they observe. The tracked repository has no CI configuration or optional service prerequisite.

### Item 4. Names by content, not by position

None. The subtests identify the source, call, diagnostics or exit status. The expected diagnostic line numbers are operands from the source fixture.

### Item 5. The failure report

None. The tests use `unittest.assertEqual` for the complete diagnostic list, returned line numbers and exit status. The framework prints both operands. Source and call subtests identify the input, and the status assertion attaches stderr.

### Item 6. What the writer says it verified

The writer records 15 passing tests at the head, 28 failed subtests when the final encoding tests use the `review-head` implementation, and intermediate red runs for nine signature, six literal-`None`, seven receiver, and nine unpacking subtests. The reporting-disabled mutation leaves the old CLI test green and makes both updated subtests fail. The recorded checker on the original exporter reports CSV and notes, and the repaired tree produces the success line. These are the writer's records. My reproduction probes loaded the relevant checker directly from each Git revision.

- **L1, substantive.** `.git/address-review/1/address-ledger.md` rows F3, F11, F12 and F20 mark the proposals declined. Each evidence cell explicitly says the proposal is left to the owner and gives a recommendation. The plan likewise reserves these decisions. Address-review step 2 requires evidence of the owner's words for a declined proposal. Mark the four decisions open, or record the owner's actual decisions when available.

### Item 7. Siblings of the change

- **F17, substantive.** `checks/encoding.py:42–48,86–95`. Both `import dbm.dumb\ndbm.dumb.open('records', 'r')` and `from dbm import dumb\ndumb.open('records', 'r')` produce `[2]` on `6258465` and `1921d1a`, where `[]` is expected as on `review-head`. The receiver classification fixed for `webbrowser` still applies a Path signature to an imported database module. Resolve the explicitly imported submodule forms and add both to the receiver tests alongside the ordinary module control.

The caller search found one production consumer of `check_source`, `main` at `checks/encoding.py:185`, plus 11 direct test call sites. `_receiver_name` feeds `_open_arg_positions`; `_scope_nodes`, `_bind_name`, and `_function_parameters` feed `_reported_lines`; `_reported` selects the signature and calls `_arg` for mode and through `_missing_encoding` for encoding. The two unpacking helpers feed `_arg` and themselves recursively. `_scope_nodes` and `_reported_lines` also recurse. There is no second scanner with an independent interpretation. `run_check` has two callers, the diagnostic fixture and the exporter check. The CSV and notes writers have no tracked callers.

The remaining exporter opener sites are the UTF-8 report and README template paths, and both binary asset opens. The scanner's own source read at line 185 uses UTF-8. No further exporter sibling violates the rule. The checks change adds no public member to an enumerated set and adds no troubleshooting instruction.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| D1. Docstrings overstate receiver and mode recognition | Substantive | `checks/encoding.py:1`, `:176` | 1 |
| D2. The keyword fallback leaves its cross-mapping rule implicit | Substantive | `checks/encoding.py:136` | 1 |
| T3. Current writer encoding and CSV newline handling lack named coverage | Substantive | `tests/test_exporter.py:9` | 2 |
| F13. A comprehension target overwrites the enclosing binding | Substantive | `checks/encoding.py:71` | 3 |
| F14. A method inherits a class local | Substantive | `checks/encoding.py:109` | 3 |
| F15. A global declaration does not bypass an enclosing local | Substantive | `checks/encoding.py:86` | 3 |
| F16. A value-free annotation overwrites a module binding | Substantive | `checks/encoding.py:96` | 3 |
| F18. A fixed formatted key is lost during literal mapping lookup | Substantive | `checks/encoding.py:130` | 3 |
| F19. A comprehension element uses the wrong receiver binding | Substantive | `checks/encoding.py:71` | 3 |
| S1. A loop target masks the receiver in the iterable expression | Substantive | `checks/encoding.py:71` | 3 |
| T1. Shared diagnostic lines and empty unpacking lack named cases | Substantive | `tests/test_encoding.py:18`, `:130` | 3 |
| T2. Shifted keyword binding and explicit direct imports lack named cases | Substantive | `tests/test_encoding.py:88`, `:116` | 3 |
| L1. Four declined ledger statuses lack owner decisions | Substantive | `.git/address-review/1/address-ledger.md:12`, `:25`, `:26`, `:34` | 6 |
| F17. Imported database submodules take the Path signature | Substantive | `checks/encoding.py:42`, `:86` | 7 |

The drift script returned no members because it does not parse Python. I checked the Python comments against the full diff manually. Semantic search could not download its index model, so I used the local caller index and Git searches.
