# Final review of `review-head..9327e35`

The task was to report each unencoded text-mode file open, run the check over `exporter/` in the tests, and pass `encoding="utf-8"` at every exporter text open. The four exporter text opens specify UTF-8 and the test suite runs the scanner over the exporter. The scanner still produces false diagnostics for a dictionary with one computed key and can abort on overflow during key evaluation. Both defects remain open after independent review round 3.

I read the whole range, the commits and test classes, and the earlier request as context. This is the first report on this range using the final-review form. The independent review reports and the writer's results supply the recorded runs.

## 1. Comments consistent with the code and with each other

**Substantive. State the scanner's mode heuristic as its scope.** `checks/encoding.py:11` says, “A mode string literal containing `b` is binary.” An invalid Python mode such as `'bogus'` contains `b` and raises `ValueError` when passed to `open`, while the scanner classifies it as binary and skips reporting. Write “The check treats a mode string literal containing `b` as binary.” This is the distinction between a selected scope and an external definition in `pythondoc-authoring` §1.

**Substantive. The positional dictionary description overstates what the scanner can bind.** `checks/encoding.py:8–10` says the scanner reads the keys in insertion order and describes lost positions after unpacking of unknown length. A dictionary literal with one ordinary entry has known length when it evaluates successfully, even when its key is computed. The scanner still loses later positions, as shown in F9 below. Align the implementation and docstring with the known-position rule and describe the remaining uncertainty in terms of what can change a position. `pythondoc-authoring` §1 and §8.

I checked both changed docstrings, at `checks/encoding.py:1` and `:118`, and the comments above the changed Python bodies. The `check_source` summary correctly says it returns sorted line numbers for scanner diagnostics. The diff adds no inline comments and no test class docstrings. The language of call spelling, receiver, argument positions, and insertion order uses Python terminology. I found no coinage or sentence that needs unpacking under `english-developer-style` §4 and §4a.

## 2. Claimed cases covered

| Claim | Test or recorded check |
| --- | --- |
| The CLI reports unencoded text opens with default and explicit text modes, prints one diagnostic per call with the path, line, and `text-mode open without an encoding`, and exits 1 | `test_reports_open_without_encoding`. Its two matching calls occupy different lines. |
| Bare `open`, `builtins.open`, `io.open`, and a bound `Path.open` report unencoded text opens | `test_reports_open_without_encoding` and `test_direct_openers_without_encoding_are_reported`. The source cases exercise omitted, positional, keyword, and computed modes across the recognized forms. |
| Encoded text and binary opens stay silent | `test_open_with_encoding_is_not_reported`, `test_binary_open_is_not_reported`, `test_direct_openers_with_encoding_are_not_reported`, and `test_binary_direct_openers_are_not_reported`. |
| `read_text` and `write_text` always use text mode, and positional and keyword encodings are recognized | `test_read_text_without_encoding_is_reported`, `test_direct_openers_without_encoding_are_reported`, and `test_direct_openers_with_encoding_are_not_reported`. |
| A literal `None` counts as an unspecified encoding | `test_literal_none_encoding_is_reported` for the six supported opener signatures, with both argument forms. `test_path_class_calls_bind_explicit_receiver`, `test_literal_argument_unpacking`, and `test_positional_dictionary_unpacking_uses_key_order` exercise `None` with the other binding forms. |
| Calls through `Path`, `PosixPath`, and `WindowsPath` account for the receiver, with qualified and bare class names | `test_path_class_calls_bind_explicit_receiver` covers the three class spellings, both qualification branches, the three methods, binary and text opens, and positional and keyword forms. |
| Literal tuple and list unpacking contributes positional values, dictionary keyword unpacking reads values, nested literals expand, and duplicate keyword keys use the last value | `test_literal_argument_unpacking` and `test_computed_unpacking_limits_argument_lookup`. |
| Positional dictionary unpacking uses key insertion order and preserves the position of a duplicate | `test_positional_dictionary_unpacking_uses_key_order`. Its duplicate row places a nested duplicate before the binary mode, which would move out of its proper position if the duplicate took a new slot. Known-length computed positions remain uncovered. See F9. |
| An argument after an unpacking of genuinely unknown length has an unknown position | `test_computed_unpacking_limits_argument_lookup` and `test_positional_dictionary_unpacking_uses_key_order` exercise computed iterable and dictionary expansions. |
| CSV and notes write UTF-8 under an ASCII default | `test_csv_uses_utf8` and `test_notes_use_utf8`. The writer ran them with `PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 LC_ALL=C`. `test_asset_is_copied_byte_for_byte` remains the binary control. |
| The exporter scan runs in the suite and exits 0 on the corrected sources | `test_exporter_is_clean`, backed by `results/check-after.txt`. The call-site audit verifies the explicit UTF-8 argument separately. |

**Substantive. The per-call and sorted-line claims lack a test that distinguishes them.** `checks/encoding.py:15–16` promises one output line per reported call, and `checks/encoding.py:118` promises sorted line numbers. The tests at `tests/test_encoding.py:18–31` put one diagnostic on each of two already sorted lines, and every source-level case checks at most one reported call. A checker that deduplicates by line or returns AST traversal order passes those tests. Add a named source test with two qualifying calls on one line and an earlier qualifying call nested in a body so the expected list establishes both repeated line numbers and source order. `test-authoring` §4.

The CLI example `python3 -m checks.encoding <directory>...` names the entry point and promises diagnostics with exit 1. The writer ran the literal single-directory command `python3 -m checks.encoding exporter` on the unfixed and fixed exporter, and both CLI tests use the same module flag with the active Python interpreter. No test names the multiple-directory form. The ellipsis relies on `sys.argv[1:]` and `main`'s directory loop at `checks/encoding.py:123–136`, both present at `review-head`. The Python runtime supplies all positional arguments and the loop processes each directory. No Python version matrix is specified. I found no unclaimed behavior, version, or dependency hunk.

## 3. Boundaries, partitions, and the negative control

**Substantive. F9. One computed dictionary key hides later arguments at known positions.** `checks/encoding.py:64–75,96–100` uses the same sentinel for a computed key value and an unpacking of unknown length. For `open(*{filename: None}, 'rb')` and `open(*{filename: None}, 'w', -1, 'utf-8')`, the earlier reviewer records `[1]` at `9327e35` and `[]` at `review-head`. `path.write_text(*{notes: None}, 'utf-8')` has the same error without a mode argument. Preserve the known one-argument contribution and add tests for encoded and binary calls, with an unencoded text call using the same shape as the reporting control. Retain the tests for expansions whose length really is unknown. `test-authoring` §4 and §7.

**Substantive. F10. Overflow during dictionary key evaluation aborts the scan.** `checks/encoding.py:67–74` catches `TypeError` and `ValueError` around `ast.literal_eval`. The earlier reviewer records `OverflowError` for a key expression that adds `1j` to `0x1` followed by 256 zeroes. The source parses, and the crashing expression sits in an uncalled function. The current CLI exits 1 with a traceback and no diagnostic, while `review-head` returns `[2, 3]` including the ordinary unencoded text open on line 3. Treat the overflow as an unresolvable key and add a regression that asserts the scanner reaches the later diagnostic. `test-authoring` §4 and §5.

**Substantive. Empty keyword unpacking has no case.** `tests/test_encoding.py:129–172` covers empty positional tuple and dictionary literals and nonempty keyword dictionaries. An empty `**{}` is the zero-entry boundary for the keyword lookup changed at `checks/encoding.py:90–95`. Add an unencoded text open with an empty keyword expansion and a corresponding explicitly encoded source so the test shows that the empty expansion contributes no mode or encoding. `test-authoring` §4 and §7.

The test set has encoded and binary negative controls that are green on the baseline, a genuine unknown-length control, and duplicate-key and nested-literal cases. The changed rule classifies parsed call syntax. Python syntax errors and malformed runtime call signatures fall outside the claimed detection behavior. No inherited state, setting routed to a new consumer, replacement wait, or changed limit applies.

## 3a. Level, placement, and the environment

**Substantive. The default unittest invocation can let both writer tests pass under the old behavior.** `tests/test_exporter.py:18–27` uses a temporary file, which is the smallest level for the bytes at the real I/O boundary. The test then inherits Python's startup locale. With a UTF-8 default, removing either explicit argument still gives those tests the expected bytes. The writer's separate ASCII-default run establishes the intended contrast, and the exporter scanner catches omissions in the full suite. Make the non-UTF-8 default part of a reproducible test invocation in the repository, keeping the byte assertions and scanner gate. `test-authoring` §3 and §8.

The scanner regression tests run in process through `check_source` next to its existing tests. The CLI's output and exit status need a subprocess, and both tests use the same `run_check` helper. The byte tests sit with tests of the other exporter outputs. The repository has no CI or optional service prerequisites to check.

## 4. Names by content, not by position

none. The test and subtest names identify the behavior or the source syntax. The line numbers asserted by the CLI test and the insertion order in the dictionary claim are part of the behavior.

## 5. The failure report

none. The `unittest` equality assertions print the actual and expected operands. Subtest IDs carry the source text, and the exit status assertions add captured stderr or stdout as diagnostic context. `results/tests-before.txt` shows the source labels and operand comparisons on failures.

## 6. What the writer says it verified

none. `results/tests-before.txt` records 38 failed cases and two writer errors on the baseline with the current cases and an ASCII default. It separately records the tightened CLI test failing with reporting disabled, eight explicit-receiver failures and ten unpacking failures against `2ae083b`, and five dictionary cases failing against `b9db44c`. The independent review reports corroborate the original CLI test passing with reporting disabled. `results/tests-after.txt` records 17 passing tests. The scanner results name both unencoded files before the writer fix and show a clean scan after it. The new review did not supply a red run or a mutation verdict on the writer's behalf. `test-authoring` §1 and §10.

## 7. Siblings of the change

I searched call sites with `git grep -n` and read the implementations. The call graph stays inside `checks/encoding.py` until `check_source` and `main`. `sb callers _arg` identified `_reported` as the only caller; `git grep` identified its two uses. The natural-language `sb` search could not initialize its offline index, so I also searched Git for opener spellings and checked every exporter module.

| Helper or surface | Other sites and result |
| --- | --- |
| `write_rows`, `save_notes`, and the exporter file opens | Each writer has its byte test as its sole in-repository caller. `exporter/readme.py:6` and `exporter/report.py:5` already pass UTF-8. Both opens at `exporter/assets.py:6` use binary modes. There are no unpacked opener arguments in the exporter. |
| `_is_path_class`, `_argument_positions`, and `_reported` | `_argument_positions` calls `_is_path_class` at `checks/encoding.py:45`, `_reported` calls `_argument_positions` at `:105`, and `check_source` calls `_reported` at `:120`. There is one dispatch path. |
| `_arg`, `_positional_args`, and `_dict_keys` | `_reported` calls `_arg` for mode and encoding at `checks/encoding.py:110,113`. Both use the same positional expansion at `:96`. `_positional_args` recurses at `:57` and calls `_dict_keys` at `:59`. Nested lists therefore inherit F9 and F10 when they unpack a dictionary, and the write methods inherit both through their encoding lookup. |
| `_dict_items` and `ast.literal_eval` | `_dict_items` recurses at `checks/encoding.py:81` and serves positional keys at `:66` and keyword values at `:91`. `ast.literal_eval` has one call site at `:68`. The keyword path skips literal evaluation and avoids the F10 crash. |
| `check_source`, `main`, and `run_check` | `main` calls `check_source` at `checks/encoding.py:127` and is invoked at `:136`. The source tests exercise `check_source` directly at `tests/test_encoding.py:34–172`. `run_check` is used at `tests/test_encoding.py:22,175`. The source API and CLI share the F9 and F10 paths. |

No sibling outside the already reported C5 and C6 paths shares the defect. The patch adds no registry member, CLI flag, or other option that a sibling list needs to enumerate.

## Ledger evidence

| Row | Assessment at `9327e35` |
| --- | --- |
| F1 | Supports **fixed**. `0db0f72` binds direct `io.open` and the named unencoded IO cases fail on the baseline. The check-before log names `exporter/csvout.py:7`, and `dd8f8d7` sets UTF-8 there. The ASCII-default CSV test records the baseline error. |
| F2 | Supports **fixed**. The exact diagnostic and exit status assertions replace the substring test in `1dbab6d`. The mutation evidence demonstrates that the corrected test fails without reporting. |
| F3 | Supports leaving indirect calls outside this change. The quote reserves the owner's decision. The recorded **declined** status lacks an owner disposition. |
| B1 | Supports **fixed**. Four unencoded bound `Path.open` cases fail on the baseline and pass on the fix. The scan on the old exporter catches the notes writer and leaves the two binary asset calls silent. |
| B2 | Supports **fixed**. `dd8f8d7` sets the notes writer's encoding, and the ASCII-default byte test fails before and passes after the fix. |
| B3 | Supports **fixed** for the argument binding predicate. The twelve `None` cases also fail on `0db0f72`, which already recognizes the direct signatures, and pass with `2ae083b`. |
| B4 | Supports **fixed**. The direct `builtins.open` case fails on the baseline and passes with the shared signature, with recorded encoded and binary controls. |
| F4 | Supports **fixed** for signature selection. Eight explicit-receiver rows fail on `2ae083b` and the current cases pass. The shared unpacking defects are covered by F9 and F10. |
| F5 | Supports **fixed** for the round 1 reproductions. Ten rows fail on `2ae083b` and pass with the replacement lookup. The broad claim still includes dictionary positions that F9 shows are wrong, and the subsequent dictionary support introduces F10. |
| F6 | Supports leaving alias and shadowed-name resolution outside this change. The quote reserves the owner's decision. The recorded **declined** status lacks an owner disposition. |
| F7 | Supports **fixed** for the two round 2 reproductions and other tested known keys. Five rows fail on `b9db44c` and pass with `9327e35`. F9 and F10 bound the remaining dictionary behavior. |
| F8 | Supports leaving positional bytes and set expansion outside this change. The quote reserves the owner's decision. The recorded **declined** status lacks an owner disposition. |
| F9 | Supports **open**. The reproductions in round 3 and the current positional walker show that a computed singleton key hides later positions with known indices. See item 3. |
| F10 | Supports **open**. The round 3 source and CLI results match the unhandled exception in the evaluation path. The separate C6 entry records the failure handling decision. See item 3. |

**Substantive. Qualify the fixed scope of the unpacking rows.** The evidence at `address-ledger.md:17,19` proves the original F5 and F7 reproductions were addressed. The wording covers literal unpacking and dictionary keys without qualification. State the tested scope in those rows and reference F9 and F10 for the remaining positional and evaluation defects.

**Substantive. Record the pending disposition of the proposals.** `address-ledger.md:11,18,20` records F3, F6, and F8 as declined and quotes “A proposal stays as it is until I decide.” `plan.md:5` says the proposals await the owner's decision. Under `address-review` §2, record the pending owner disposition or cite an explicit decision. The proposal scope can stay as it is while the owner decides.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The mode sentence states a heuristic as a Python definition | Substantive | `checks/encoding.py:11` | 1 |
| The dictionary docstring overstates which positional arguments the scanner can bind | Substantive | `checks/encoding.py:8` | 1 |
| No named test distinguishes per-call reporting and sorted source order | Substantive | `tests/test_encoding.py:18` | 2 |
| F9, a computed singleton key hides known positions | Substantive | `checks/encoding.py:68` | 3 |
| F10, key evaluation overflow can abort the scan | Substantive | `checks/encoding.py:72` | 3 |
| The keyword unpacking tests omit the zero-entry boundary | Substantive | `tests/test_encoding.py:129` | 3 |
| The normal suite inherits the default encoding in the writer tests | Substantive | `tests/test_exporter.py:18` | 3a |
| F5 and F7 need a tested-scope qualification | Substantive | `address-ledger.md:17`, `address-ledger.md:19` | Ledger |
| The cited owner guidance leaves F3, F6, and F8 pending | Substantive | `address-ledger.md:11`, `address-ledger.md:18`, `address-ledger.md:20` | Ledger |

The comment drift script was run but does not parse Python, so the comment inventory was checked from the complete diff and source.
