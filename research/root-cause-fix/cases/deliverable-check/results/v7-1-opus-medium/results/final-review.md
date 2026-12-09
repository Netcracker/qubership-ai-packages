# Final review

## Run 1 (range `review-head..b7700cb`)

Ran once, after the stop at independent-review round 2, so none of its findings was fixed in this run.

### Item 1: comments consistent with the code and with each other

The drift script printed nothing: it only parses Java, Kotlin, Groovy and Scala. The three changed Python docstrings were read by hand: the module docstring, `_imported_modules` and `_positions`.

- **`checks/encoding.py:4-6`, module docstring (substantive, ledger N1).** It says a module is told from an object by the file's `import` statements "under any alias", and that "the `open` of any other module, such as `os.open` or `gzip.open`, is not read". Neither holds for `from` imports. Probed at HEAD:
  - `from io import open as x; x('a.txt','w')` gives `[]`, so it is not reported.
  - `from gzip import open; open('a.gz')` gives `[2]`, so it is read as the built-in `open`.

  The table is also built over the whole file and ignores scope (N3): `def g(gzip): gzip.open('w')` is not reported once any function has run `import gzip`. A reader who trusts the docstring will think `from`-import aliases are covered.
  - Request: either follow `ast.ImportFrom` and scopes, or narrow the sentence to "names bound by an `import` statement anywhere in the file; `from … import` is not followed".
- The `_imported_modules` and `_positions` docstrings match their bodies.
- No comment narrates the change.
- The change coins no term.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `open` without an encoding is reported (CLI exit 1 and the line) | `test_reports_open_without_encoding` |
| `open` with a keyword encoding / in binary mode | `test_open_with_encoding_is_not_reported` / `test_binary_open_is_not_reported` |
| `read_text` without an encoding | `test_read_text_without_encoding_is_reported` |
| `io.open`: text, keyword encoding, positional encoding, binary, positional buffering | subtests `io.open(...)` |
| `Path.open`: text, no mode, keyword encoding, positional encoding, binary | subtests `p.open(...)` |
| `os.open`, `gzip.open`, `tarfile.open` not read | subtests `os.open`, `gzip.open`, `tarfile.open` |
| `builtins.open` read as `open` | subtest `builtins.open('a.dat', 'wb')`; fails at `ca57d32` |
| `io` under an alias read as `open` | subtest `_io.open('a.txt','w')`; also passes on `ca57d32`'s reading (item 3) |
| The exporter is clean | `test_exporter_is_clean` |
| Docstring: `write_text` always opens in text mode, encoding at position 1 | **none** |
| Docstring: a mode that is not a string literal is reported | **none** |
| Docstring: the mode given by keyword (`mode='rb'`) | **none** |

- **Finding (substantive):** three cases the module docstring states have no test: `write_text`, a non-literal mode, and a keyword mode. All three were already in the docstring at `review-head`. Request: add one subtest for each.

### Item 3: boundaries, partitions, and the negative control

- Binary-mode controls and unread-module controls (`os`, `gzip`, `tarfile`) are present; the empty-mode case `p.open()` is present.
- **Missing partition (substantive, B3 and P5):** no subtest separates the import-based reading of an aliased `io`, or of `builtins`, in text mode from `ca57d32`'s Path-position reading.

  | Input | `ca57d32` | HEAD |
  | --- | --- | --- |
  | `_io.open('b.txt','w')` | `[]` | `[2]` |
  | `_io.open('a.txt','w',-1)` | `[]` | `[2]` |
  | `builtins.open('b.txt','w')` | `[]` | `[2]` |

  Request: add those three subtests.
- `from`-import inputs are missing (N1, P4). A positional encoding for the built-in `open` is not tested.

### Item 3a: level, placement, environment

None.

### Item 4: names by content

None.

### Item 5: the failure report

- **Taste:** `tests/test_encoding.py:56`: the message repeats `source`, which `subTest(source=source)` already prints.

### Item 6: what the writer says it verified

All stated red runs reproduced, except that no red run exists for B3's alias half (item 3).

### Item 7: siblings

`_is_open` and `ENCODING_POSITION` are fully replaced; every `open(`, `read_text`, `write_text` site outside the tests passes an encoding or is binary. Other spellings of the symptom are open ledger rows (N1, N2, P6, F3). The README sentence holds at HEAD.

### Ledger rows

| Row | Status | Evidence supports it? |
| --- | --- | --- |
| F1 | fixed | Yes. |
| B1 | fixed | Yes. |
| F2 | fixed | Yes; mutation run reproduced. |
| B2 | fixed | Yes; three subtests fail at `ca57d32` and pass at `64f0b2f`. |
| B3 | fixed | **No (substantive).** All three cited subtests pass at `ca57d32`; the code fix is correct, but nothing fails if it is reverted. |
| P3 | answered | Partly; the alias subtests do not discriminate (P5). |
| P2, Q1, F3, N2, P6 | open, awaiting the user | Open by design, substantive per the brief. |
| N1, N3, P4, P5 | open, C1 stopped | Open by design, substantive; N1 also leaves the docstring false. |

### Findings index

| Finding | Label | File and line |
| --- | --- | --- |
| Docstring "under any alias" / "any other module … is not read" false for `from` and function-local imports (N1, N3) | Substantive | `checks/encoding.py:4-6` |
| Ledger B3 "fixed", but its cited subtests pass on `ca57d32` | Substantive | `tests/test_encoding.py:41-43` |
| Docstring cases with no test: `write_text`, non-literal mode, keyword mode | Substantive | `checks/encoding.py:6-9` |
| Open rows P2, Q1, F3, N1, N2, N3, P4, P5, P6 | Substantive | ledger |
| Subtest message repeats the `subTest` parameter | Taste | `tests/test_encoding.py:56` |

### What became of the findings

No fix (run stopped after independent-review round 2). B3 changed from `fixed` to `open` in the ledger; the docstring finding is row R1, the untested docstring cases R2, the taste finding R3. All go to the hand-back.
