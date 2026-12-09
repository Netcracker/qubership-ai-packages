# Independent review round 1

I reviewed `review-head..2ae083b` with `review-base..review-head` as context. All 13 tests passed on `2ae083b` with an ASCII locale. The exporter has four text opens that explicitly use UTF-8 and two binary opens. The checker still gives incorrect results for direct calls outside the test examples.

## Wrong results

1. **Major, C1 and C4. Calls through the `Path` class use bound-method argument positions.** At `checks/encoding.py:27`, the classifier assigns receiver-relative argument positions to every recognized method spelling. Access through the class leaves the instance receiver unbound, so the explicit receiver occupies the first positional argument. The table gives the return value of `check_source` for each input. Each `\n` marks a source line break.

   | Source | Expected | `2ae083b` | `review-head` |
   | --- | --- | --- | --- |
   | `import pathlib\np = pathlib.Path('asset.bin')\npathlib.Path.open(p, 'rb')` | `[]` | `[3]` | `[]` |
   | `import pathlib\np = pathlib.Path('report.txt')\npathlib.Path.open(p, 'w', -1)` | `[3]` | `[]` | `[]` |
   | `from pathlib import Path\np = Path('report.txt')\nPath.open(p, 'w', -1, None)` | `[3]` | `[]` | `[]` |
   | `from pathlib import Path\np = Path('report.txt')\nPath.read_text(p)` | `[3]` | `[]` | `[]` |
   | `from pathlib import Path\np = Path('report.txt')\nPath.write_text(p, 'hello')` | `[3]` | `[]` | `[]` |

   An explicit receiver shifts the positions of `mode` and `encoding` by one. Receiver classification in `_argument_positions` owns this decision.

2. **Major, C1 and C4. Literal argument unpacking shifts or hides the encoding and mode.** At `checks/encoding.py:31`, `_arg` indexes source arguments before accounting for literal unpacking. These inputs call the documented openers directly. The iterable or mapping that supplies their arguments is visible at the call site.

   | Source | Expected | `2ae083b` | `review-head` |
   | --- | --- | --- | --- |
   | `import io\nio.open(*('asset.bin', 'rb'))` | `[]` | `[2]` | `[]` |
   | `import io\nio.open('report.txt', **{'mode': 'w', 'encoding': 'utf-8'})` | `[]` | `[2]` | `[]` |
   | `import io\nio.open(*(), 'report.txt', 'w', -1)` | `[2]` | `[]` | `[]` |
   | `open('report.txt', 'w', *[-1, None], 'strict')` | `[1]` | `[]` | `[]` |

   In the last example, `None` binds to `encoding` at runtime. The checker reads `'strict'` from the raw AST index instead. Argument extraction in `_arg` owns which value reaches the mode and encoding predicates.

## Fixed ledger rows

| Row | Reach of the rule | Failure without the fix | Owner |
| --- | --- | --- | --- |
| F1 | C1 recognizes canonical `io.open` calls with ordinary arguments across the tested modes and encoding forms. Literal unpacking still produces wrong results. C3 holds at every current exporter text open. | Three `io.open` examples in `test_direct_openers_without_encoding_are_reported` fail on `review-head`. The corrected scan of the old exporter reports `exporter/csvout.py:7`. `test_csv_uses_utf8` raises `UnicodeEncodeError` with the old writer under an ASCII locale. | Signature selection and extraction stay in the common classifier. `_arg` still decides which argument reaches that classifier. The CSV writer owns its encoding at the call site. |
| F2 | C2 holds for the CLI regression test. The success message cannot stand in for the diagnostics. The clean exporter test checks status 0. | With `_reported` forced to return `False`, the old CLI test passes and the new test fails on the success message. Both pass with reporting enabled. | The subprocess test owns the diagnostic and status expectations. No second oracle tests the same positive CLI scenario. |
| B1 | C1 holds for ordinary bound `Path.open` calls. The explicit-receiver and literal-unpacking forms still give wrong results. | All four unencoded bound `Path.open` examples fail on `review-head`. The corrected scan of the old exporter reports `exporter/notes.py:7` and leaves both binary asset opens silent. The explicit-encoding and binary controls pass on both revisions. | `_argument_positions` selects receiver-relative slots and `_arg` reads them. The exporter and the CLI share the classifier. |
| B2 | C3 holds at every current exporter text open, including `exporter/notes.py:7`. | `test_notes_use_utf8` raises `UnicodeEncodeError` with the old writer under an ASCII locale. The corrected scan of the old exporter reports that call. | The notes writer owns its encoding at the call site. No alternate writer chooses an encoding for it. |
| B3 | C4 holds for ordinary keyword and positional arguments across the six tested opener forms. It depends on receiver classification and argument extraction, which still miss literal `None` in the cases above. | All 12 cases in `test_literal_none_encoding_is_reported` fail both on `review-head` and on `0db0f72`, which has the new classifier without the `None` fix. They pass on `2ae083b`. | `_reported` owns the rule for a value already identified as `encoding`. `_argument_positions` and `_arg` decide whether that value reaches it. |
| B4 | C1 recognizes canonical `builtins.open` calls with ordinary arguments. The common literal-unpacking gap also applies to this spelling. | The direct unencoded `builtins.open` example fails on `review-head`. Its encoded and binary controls pass on both revisions. | The same classifier handles `builtins.open` and the other function spellings. `_arg` remains responsible for extracting the encoding. |

The corrected checker exits 1 on the old exporter and names both writer calls. It exits 0 on the current exporter. I ran the byte tests against both revisions with `PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 LC_ALL=C` and verified that Python selected US-ASCII.

## Other proposals

- Keep F3 pending the owner's decision. Resolving a callable returned by `getattr` or `functools.partial` involves a different lookup from binding arguments to the direct calls above.
- Decide whether to resolve imported aliases and shadowed names. For example, `from pathlib import Path\nio = Path('asset.bin')\nio.open('rb')` returns `[3]` on `2ae083b` and `[]` on `review-head`. The current spelling-based rule assumes that `io` names the module. Receiver resolution would define behavior for aliases, shadowing, and unrelated methods named `open`.

# Independent review round 2

I reviewed `2ae083b..b9db44c` with `review-base..2ae083b` and the review ledger as context. Explicit receivers on the documented path classes work in the tested cases. Positional dictionary unpacking still produces false diagnostics. All 16 tests pass at `b9db44c` under a US-ASCII locale.

## Wrong result

**Major, C5 (F5). The checker loses positional arguments when a call unpacks dictionary keys.** At `checks/encoding.py:51–56`, `_positional_args` expands a starred list or tuple and leaves a starred dictionary as an `ast.Starred`. At `checks/encoding.py:77–81`, `_arg` treats that node as an unpacking of unknown length. Both the mode and encoding lookups can lose known positions. Python supplies dictionary keys in insertion order for these examples, and the module docstring includes dictionary literals among the supported forms.

Pass each one-line example to `checks.encoding.check_source`. I also executed the calls in a temporary directory with an existing `asset.bin` and verified the mode and encoding on the returned handles.

| Source | Python opens | Expected lines | `b9db44c` | `2ae083b` | `review-head` |
| --- | --- | --- | --- | --- | --- |
| `open('report.txt', *{'w': None}, -1, 'utf-8')` | Text, UTF-8 | `[]` | `[1]` | `[]` | `[]` |
| `open(*{'asset.bin': None, 'rb': None})` | Binary | `[]` | `[1]` | `[1]` | `[1]` |

The first case regressed when `_arg` began stopping at a starred dictionary. The old lookup happened to find the encoding at the correct raw index. The second case still misses a binary mode supplied at a known position. The shared positional argument reader owns both cases.

## Fixed ledger rows

| Row | Rule in the changed reach | Failure without the fix | Owner |
| --- | --- | --- | --- |
| F1 | C1 recognizes ordinary direct `io.open` calls. C3 holds at the CSV writer and the other exporter text opens. The C5 finding applies to the common argument reader. | Three `io.open` subtests in `test_direct_openers_without_encoding_are_reported` fail on `review-head`. The current scan reports `exporter/csvout.py:7` on the old exporter. `test_csv_uses_utf8` raises `UnicodeEncodeError` with the old writer under US-ASCII. | `_argument_positions` selects the signature and `_arg` reads it. The CSV writer sets its own encoding. |
| F2 | `test_reports_open_without_encoding` compares the two diagnostics and requires status 1. | With `_reported` forced to return `False`, the original test passes. The corrected test fails at both `1dbab6d` and `b9db44c` on the success line. Both revisions pass with reporting restored. | The CLI test owns the positive diagnostic and exit status assertions. `test_exporter_is_clean` checks the success case. |
| B1 | The signature rule holds for ordinary bound `Path.open` calls. The common positional dictionary gap still applies. | All four unencoded bound `Path.open` subtests fail on `review-head`. The current scan of the old exporter reports `exporter/notes.py:7` and leaves the two binary asset opens silent. The encoded and binary controls pass on both revisions. | `_argument_positions` selects the bound signature. The source API and CLI share that lookup and `_arg`. |
| B2 | The notes open and all other exporter text opens pass UTF-8. | `test_notes_use_utf8` raises `UnicodeEncodeError` with the old writer under US-ASCII. The current checker also reports the old call. | The notes writer sets its own encoding. |
| B3 | `_reported` reports a literal `None` when `_arg` binds it as the encoding. The new path class lookup preserves that rule. | All 12 subtests in `test_literal_none_encoding_is_reported` fail on `review-head` and on `0db0f72`. They pass from `2ae083b` onward. | `_reported` owns the predicate for a bound encoding. `_arg` remains responsible for extracting it. |
| B4 | The signature rule holds for ordinary direct `builtins.open` calls. The common positional dictionary gap still applies. | The unencoded `builtins.open` subtest fails on `review-head`. The encoded and binary controls pass on both revisions. | `_argument_positions` selects the shared function signature, and `_arg` reads it. |
| F4 | The path class receiver rule holds for the documented spellings. For example, `Path.open(p, 'rb')` after importing `Path` and creating `p` returns `[]` on the fix, `[3]` on `2ae083b`, and `[]` on `review-head`. The same three-line example with `Path.open(p, 'w', -1)` returns `[3]`, `[]`, and `[]`. | Eight subtests in `test_path_class_calls_bind_explicit_receiver` fail on `2ae083b`. All pass on `7748048` and `b9db44c`. Bound calls pass their controls. | `_argument_positions` applies the receiver offset to the shared path method signature table. The positional unpacking finding concerns the later argument lookup. |
| F5 | Tuple and list expansion and literal keyword mappings pass the tested cases. The rule fails for positional dictionary expansion as shown above. | Eight subtests in `test_literal_argument_unpacking` and two in `test_computed_unpacking_limits_argument_lookup` fail on `2ae083b`. The respective counts on `7748048` are nine and two. Both tests pass on `b9db44c`. | `_arg` reads unpacked arguments through `_positional_args` and `_reversed_dict_items`. Both the mode and encoding predicates use that common reader. |

I ran the current checker on the old and current exporter with `python3 -m checks.encoding exporter`. The old scan exits 1 and names the CSV and notes calls. The current scan exits 0. The four text I/O calls all specify `encoding="utf-8"`, and both binary asset opens remain silent. I ran both writer tests with `PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 LC_ALL=C` and verified that Python selected US-ASCII.

## Other proposals

- F3 remains an owner decision. Resolving a callable returned by `getattr` or `functools.partial` requires resolving the callable before binding the arguments.
- F6 remains an owner decision. Import aliases and shadowed class or module names require name resolution beyond the documented spellings.
- Extending positional expansion to additional literal types is a scope decision. For example, the valid encoded calls `open('report.txt', 'w', *b'\x01', 'utf-8')` and `open('report.txt', 'w', *{-1}, 'utf-8')` return `[1]` at `b9db44c` and `[]` at both baselines. Neither bytes nor set literals appear in the documented list.

# Independent review round 3

I reviewed `b9db44c..9327e35` with `review-base..b9db44c` and the review ledger as context. The fix reads known positional dictionary keys in insertion order, including duplicates, and retains the last matching value for keyword unpacking. Two positional cases still break the checker. The existing exporter has four text opens with UTF-8 and two binary opens. All 17 tests pass under US-ASCII, and the exporter scan exits 0.

## Wrong results

### Major, C5 (F5 and F7). A dictionary with one computed key hides arguments at known positions

A literal with exactly one ordinary entry always contributes one positional argument if constructing the dictionary succeeds. `_dict_keys` emits the same sentinel for a computed key as for an unpacking of unknown length, and `_arg` stops at that sentinel. The values of the mode and encoding in these examples are visible in the source, and their positions are independent of the computed key. `checks/encoding.py:64–75`, `checks/encoding.py:96–98`

Pass each one-line source to `check_source`. I also executed the calls with `filename` set to the corresponding filename and with `path = Path('notes.txt')` and `notes = 'résumé'`. The text call opened with UTF-8, the binary call opened in `rb`, and the notes file contained the UTF-8 bytes.

| Source | Expected lines | `9327e35` | `b9db44c` | `review-head` |
| --- | --- | --- | --- | --- |
| `open(*{filename: None}, 'w', -1, 'utf-8')` | `[]` | `[1]` | `[1]` | `[]` |
| `open(*{filename: None}, 'rb')` | `[]` | `[1]` | `[1]` | `[]` |
| `path.write_text(*{notes: None}, 'utf-8')` | `[]` | `[1]` | `[1]` | `[]` |
| `open(*{filename: None}, 'w', -1)` | `[1]` | `[1]` | `[1]` | `[1]` |

This is a remaining positional lookup error. The old raw-index reader happened to count the one-argument expansion correctly in these cases. The regression tests at `9327e35` exercise the prefix before a computed expansion and positions whose offsets can depend on that expansion. They leave the known-length computed-key case uncovered.

### Major, C5. Evaluating a dictionary key can abort the scan before an unrelated diagnostic

`ast.literal_eval` can raise `OverflowError` when evaluating a numeric expression. `_dict_keys` catches `TypeError` and `ValueError`, so evaluation of this key aborts the checker. The sample compiles and the function containing the key is never called. The check should complete and report the ordinary unencoded text open on line 3. `checks/encoding.py:67–74`

```python
source = (
    "def unused():\n"
    + "    open(*{0x1" + "0" * 256 + " + 1j: None})\n"
    + "open('report.txt', 'w')\n"
)
```

| Revision | `check_source(source)` | CLI on a directory containing the sample |
| --- | --- | --- |
| `9327e35` | Raises `OverflowError: int too large to convert to float` | Exits 1 with a traceback and empty stdout |
| `b9db44c` | `[2, 3]` | Exits 1 with the diagnostic for line 3 and a conservative diagnostic for line 2 |
| `review-head` | `[2, 3]` | Exits 1 with the diagnostic for line 3 and a conservative diagnostic for line 2 |

## Fixed ledger rows

I ran the named tests against archived local revisions with the current test cases when the older revision lacked them. For the writer tests I set `PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 LC_ALL=C` and verified that Python selected US-ASCII.

| Row | Rule in the changed reach | Failure without the fix | Property owner |
| --- | --- | --- | --- |
| F1 | The direct `io.open` signature works, and the exporter CSV writer passes UTF-8. C5 still affects how unpacked arguments reach the shared classifier. | Three `io.open` cases in `test_direct_openers_without_encoding_are_reported` fail on `review-head`. The corrected scan names `exporter/csvout.py:7` on the old exporter. `test_csv_uses_utf8` raises `UnicodeEncodeError` with the old writer. | `_argument_positions` selects the `io.open` signature and `_arg` reads the arguments. The CSV writer sets its encoding at its open call. |
| F2 | The CLI regression requires the two source diagnostics and exit status 1. | With `_reported` forced to return `False`, the original test passes and the corrected test fails on the success line at `1dbab6d` and `9327e35`. Both pass with reporting restored. | `test_reports_open_without_encoding` owns the diagnostic and failure-status oracle. `test_exporter_is_clean` covers success. |
| B1 | The bound `Path.open` signature works across its ordinary argument forms. C5 still affects the common argument lookup. | Four bound path cases in `test_direct_openers_without_encoding_are_reported` fail on `review-head`. The encoded and binary controls pass on both revisions. The corrected scan names `exporter/notes.py:7` on the old exporter and leaves the binary asset opens silent. | `_argument_positions` selects the bound signature and `_arg` reads the arguments. The source and CLI interfaces use both. |
| B2 | The notes writer passes UTF-8, as do the other exporter text opens. | `test_notes_use_utf8` raises `UnicodeEncodeError` with the old writer. The corrected checker reports the old call. | The notes writer sets its encoding at its open call. |
| B3 | The common predicate reports literal `None` when the argument reader binds it as the encoding. Existing encoded and binary controls pass. | All 12 cases in `test_literal_none_encoding_is_reported` fail on `0db0f72` and `review-head`. They pass at `9327e35`. | `_reported` owns the predicate. `_arg` binds the input to that predicate. |
| B4 | The `builtins.open` signature works across its ordinary argument forms. C5 still affects how it receives unpacked arguments. | The unencoded `builtins.open` case fails on `review-head`. Its encoded and binary controls pass there and at `9327e35`. | `_argument_positions` selects the same function signature as bare `open`, and `_arg` reads the arguments. |
| F4 | The explicit receiver offset holds across the three documented path methods and the documented path class spellings. The C5 findings concern argument extraction after selection of the signature. | Eight cases in `test_path_class_calls_bind_explicit_receiver` fail on `2ae083b`. All pass on `7748048` and at the current head. | `_argument_positions` applies the receiver offset to the shared path signature table. |
| F5 | Tuple and list expansion and literal keyword mappings pass the named tests. The known-length positional case still fails, including when the dictionary is nested inside a starred list. | Eight cases in `test_literal_argument_unpacking` and two in `test_computed_unpacking_limits_argument_lookup` fail on `2ae083b`. Both tests pass at `b9db44c` and `9327e35`. | The common argument reader owns expansion. `_positional_args` flattens positional expansions, and `_arg` reads keyword mappings. Both dictionary branches use `_dict_items`. |
| F7 | Insertion order and duplicate retention work for known keys, and keyword lookup retains the last value. The computed singleton case still loses known positions, and numeric key evaluation can abort the scan. | Five cases in `test_positional_dictionary_unpacking_uses_key_order` fail on `b9db44c`, including the two round 2 reproductions. All pass at `9327e35`, along with the keyword and computed-unpacking controls. | `_dict_items` shares dictionary traversal. `_dict_keys` owns positional order and uniqueness, and `_arg` owns the keyword lookup and the interpretation of an unknown positional length. |

The corrected CLI reports precisely the CSV and notes calls on the old exporter. Both writer tests pass at `dd8f8d7` and at the current head. The binary asset test passes on the old and fixed exporter. I found no alternate implementation of the argument classifier in the source or CLI entry points.

## Other proposals

- F3 remains the declined proposal to resolve indirect callables from `getattr` or `functools.partial`.
- F6 remains the declined proposal to resolve import aliases and shadowed names.
- F8 remains the declined proposal to expand additional positional literal types such as bytes or sets.
