# Final review

One run, over `review-head..HEAD` (`dd98b09`, `2b6c500`, `5deadcc`, `da31b65`). It ran after independent review stopped
at round 2, so none of its findings was fixed: each one became a ledger row (B12, B13, B14), or corrected one (B4, B7),
and goes to the hand-back.

## Run 1

Everything ran in a scratch worktree at `/private/tmp/claude-501/fr-wt`, which has been removed. The repository is
unchanged. The suite passes at HEAD (22 tests, OK).

There is no earlier report of this form over this change, so there is no table of held or declined findings.
`results/independent-review.md` was read as context.

Skills: `test-authoring`, `pythondoc-authoring` and `english-developer-style` apply. The form's citations point to the
sections it names.

### Item 1: comments consistent with the code and with each other

`comment-drift.py` parses only Java, Kotlin, Groovy and Scala, so I listed the changed comments by hand:
- **Comment changed:** the module docstring.
- **Comments added:** the comment above `POSITIONS`, and the docstrings of `_imports`, `_function_name`,
  `run_in_ascii_locale` and four tests.
- **Code changed, comment unchanged:** `check_source`. Its sentence is still true.

What I found:
- **The module docstring's method sentence (`:3-5`) and the `_function_name` docstring are false for an object whose
  name an import binds.** That is B6, already open.
- **The comment above `POSITIONS` (`:19`) says "the name the function is imported under".** That is B11, already open.
- **The `_imports` docstring (`checks/encoding.py:35`) says it returns "each name that an import statement in tree
  binds".** The code skips relative imports (`not node.level`), which is the cause of B9. The B9 fix should make this
  sentence true, or the sentence should say that relative imports are skipped. I filed it under B9, not as a new row.
- **Finding 1-a (substantive): a sentence the reader has to parse twice, `checks/encoding.py:52`.** The sentence is
  "Return the full name of the function a call of func names, or None where func names none the check can tell." "a
  call of func names" reads at first as a noun phrase, and "where func names none the check can tell" has to be read
  twice (`english-developer-style` §4, *Unpack an over-compressed sentence*). Requested wording: "Return the full name
  of the function that a call of `func` calls, or None where the check cannot tell which function that is."
- **Terms:** the change coins none. "full name", "names" (a call names a function) and "unbound" are used in their
  ordinary or Python sense.
- No comment narrates the change.

### Item 2: claimed cases covered

**Task statement:**

| Claimed case | Test |
| --- | --- |
| The check reports a text-mode open with no encoding | `test_reports_open_without_encoding` (exit 1 and the line) |
| The check runs over `exporter/` | `test_exporter_is_clean` |
| Every exporter open passes `encoding="utf-8"` | `test_exporter_is_clean`, `test_csv_rows_are_written_as_utf8`, `test_notes_are_written_as_utf8` |

**Module docstring and commit messages:**

| Claimed case | Test |
| --- | --- |
| `open` | `test_reports_open_without_encoding` |
| `io.open` | `test_io_open_*` |
| `builtins.open` | `test_builtins_open_without_encoding_is_reported` |
| Any name an import binds | `test_aliased_io_open_*`, `test_open_imported_from_io_under_another_name_*` |
| Method `open` | `test_path_open_*`, `test_binary_path_open_*` |
| Method `read_text` | `test_read_text_without_encoding_is_reported` |
| `write_text`, as a method or on `Path` | none (B10, open) |
| `Path.open` called on the class | `test_unbound_*` |
| A function of another module is not read | `test_open_function_of_another_module_is_not_reported` |
| Encoding by keyword | `test_open_with_encoding_*`, `test_io_open_with_encoding_*` |
| Encoding by position, `Path.open` | `test_path_open_with_positional_encoding_*` |
| Exit status and output line | `test_reports_open_without_encoding`, `test_exporter_is_clean` |

**Finding 2-a (substantive): three mode cases the docstring claims have no test, and neither does an encoding by
position for `open` or `io.open`.** The claims are at `checks/encoding.py:5-8`; the code is at `:87-88`. I ran these
mutations and every test passed:
- A call with no mode treated as binary (`if mode is None: return False`). The docstring claims "a call with no mode
  reads text".
- The `mode` keyword ignored. The docstring claims "by position or by keyword".
- A mode that is not a literal treated as binary. The docstring claims "a mode that is not a string literal is
  reported".
- The encoding position of `builtins.open` and `io.open` moved from 3 to 4.

The C1 record names the non-literal mode and the positional encoding for `open` as untested, "covered by the code path
shared with `io.open`". That reason does not hold: no `io.open` test exercises either case either. The positions are
table values for each function, not a shared path.

Requested inputs: `open('a.txt')` gives `[1]`, `open('a.txt', mode='rb')` gives `[]`, `open('a.txt', m)` gives `[1]`,
and `io.open('a.txt', 'w', -1, 'utf-8')` gives `[]`.

**Commands:** the docstring's `python3 -m checks.encoding <directory>...` is the form that `run_check` runs
(`sys.executable -m checks.encoding`). Nothing is uncovered there.

**Hunks the claims do not cover:** none.

### Item 3: boundaries, partitions, and the negative control

- **Mode axis:** the gaps are in 2-a.
- **Encoding axis:** by keyword and by position (for `Path.open` only) are tested. `encoding=None` is the open P2.
- **Negative controls are present:** the binary opens, `exporter/assets.py` staying clean, and `os.open` and the other
  module functions.
- **Rule and axes of the bug fix:** the C1 record states them. The gaps beyond 2-a are B6–B10, which are open.
- **Pre-existing state:** not applicable. The check reads source code, and the exporter tests start from empty
  directories.

### Item 3a: level, placement, and the environment

- `check_source` is tested in-process.
- The exporter tests use a subprocess, which is needed because the locale encoding is fixed for each process.
- Both tests fail before `dd98b09` on this platform (macOS, Python 3.9) with `UnicodeEncodeError: 'ascii'`. I checked
  this.
- The new tests sit in the existing classes and share their helpers.

Nothing to report.

### Item 4: names by content, not by position

None. Test names describe their input. "second argument" in the test docstrings names an argument position, which is
the content being tested.

### Item 5: the failure report

None. Every assertion is `assertEqual` or `assertIn` with the operands. `run_in_ascii_locale` raises with the child's
stderr, and the exit-status assertions carry stdout as their message.

### Item 6: what the writer says it verified

The plan's Results paragraphs state the red runs for C1, C4 and C2, and the mutation for B5. I re-ran them and all hold
(see the ledger check below).

### Item 7: siblings of the change

- **Exporter:** a grep of `exporter/` for `open`, `read_text` and `write_text` finds every call. `assets.py` opens in
  binary; the others pass `encoding="utf-8"`.
- **Callers of `_imports`, `_function_name` and `_arg`:** `check_source` and `_reported` only.
- **Finding 7-a (substantive): a method named `open` on any non-`Path` object is reported, though it opens no text
  file.** This is a sibling of B4 that is not named anywhere.
  - Code: `checks/encoding.py:28` (`".open": (0, 2)`) and the fallback in `_function_name` at `:67-68`.
  - Input: `zipfile.ZipFile('a.zip').open('data.csv')` gives `[2]` at `2b6c500` and at HEAD, but `[]` at
    `review-head`. `ZipFile.open` opens a binary member stream, and its mode is the second argument.
  - B4 covers only module functions, and B9 only relative imports. Round 1 of the independent review raised "restrict
    method `open` to receivers the check can show are a Path" (its proposal 2), but P1 recorded only the other half of
    that proposal.
  - Request: add the row to the ledger as open, or narrow the docstring's "a method named `open`" and the table.

### Ledger rows this run wrote: does the evidence support the status?

| Row | Verdict |
| --- | --- |
| F1 fixed | Supported. With `review-head`'s check, both `io.open` tests fail. With the `io.open` entry deleted, 4 tests fail, both of those included. Without `csvout.py`'s fix, `test_csv_rows_are_written_as_utf8` and `test_exporter_is_clean` fail. `results/check-before.txt` and `results/check-after.txt` match. |
| F2 fixed | Supported. With `_reported` returning False, the test fails with `0 != 1 : ok: ...`. The `review-head` version of the test passes under that mutation. |
| F3 open | Accurate. Its list of call forms omits `builtins.open`, which the HEAD docstring adds, but that is minor. |
| B1 fixed | Supported. `test_path_open_without_encoding_is_reported` is red with `review-head`'s check. |
| B2 fixed | Supported. `test_notes_are_written_as_utf8` is red before the fix, and the check no longer reports `notes.py:7`. |
| B3 fixed | Supported. With `2b6c500`'s check, the five named tests fail, plus `test_open_function_of_another_module` (6 in total, as the plan says). |
| **B4 fixed** | **Not fully supported (substantive).** The test is red before the fix, but the finding covers module functions in general, and B9 records that a module reached by a relative import (`from . import archive; archive.open(...)` gives `[2]` at HEAD) is still reported. The status should read "fixed in part; remainder B9". |
| B5 fixed | Supported: exactly the 4 `io` tests fail with the entry deleted. |
| P1, P2 | Accurate. `codecs.open` gives `[]` at `review-head` and at HEAD. `encoding=None` gives `[]` at every revision checked. |
| B6 | Evidence accurate: `[3]`, `[3]`, `[]`. |
| B7 | Evidence accurate for the hidden-`open` half (`[3, 5]` at `review-head`, `[]` at HEAD). But the parameter-`io` half (`io.open('rb')` gives `[3]`) was introduced by `2b6c500`, not `da31b65`: it gives `[3]` there and `[]` at `review-head`. The "Introduced by `da31b65`" attribution is only half right (taste-level, since the row is open). |
| B8, B9 | Evidence accurate. B8: `[]`, `[2]`, `[]` and `[]` throughout. B9: `[]` at `review-head`, `[2]` at HEAD. |
| B10 | Accurate. Deleting `.write_text`, `pathlib.Path.read_text` and `pathlib.Path.write_text` leaves all tests passing. |
| B11, P3, P4 | Accurate. Docstring line 5 is 196 columns. |

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A mode that is absent, given by keyword, or not a literal, and an encoding by position for `open`/`io.open`, have no test; mutations of each pass. The C1 record's reason for leaving two of them untested does not hold. | Substantive | `checks/encoding.py:5-8`, `:87-88` | 2 |
| `ZipFile(...).open('data.csv')` is reported since `2b6c500`; it is a sibling of B4 that no ledger row names | Substantive | `checks/encoding.py:28`, `:67-68` | 7 |
| Ledger B4 says "fixed" while B9 shows its finding only partly fixed | Substantive | ledger row B4 | ledger |
| The `_function_name` first sentence has to be read twice ("a call of func names", "names none the check can tell") | Substantive | `checks/encoding.py:52` | 1 |
| Ledger B7 says "introduced by `da31b65`"; the parameter-`io` half dates from `2b6c500` | Taste | ledger row B7 | ledger |
| The `da31b65` commit message says the `io.open` tests use a "b" in the file name "so they fail without the `io.open` entry". At HEAD they fail without the entry whatever the input. The "b" guards against the entry being given the `.open` positions. The test docstring states this correctly. | Taste | commit `da31b65` | 1 |
| Line of 123 columns (the file wraps at 120) | Taste | `tests/test_exporter.py:40` | 1 |

The drift script could not be run on this change because it does not parse Python, so I listed the changed comments by
hand.

### What became of the findings

- 2-a: ledger row B12, open.
- 7-a: ledger row B13, open.
- B4's evidence: status changed to "fixed in part; remainder B9 and B13".
- 1-a: ledger row B14, open.
- B7 attribution (taste): row corrected.
- The `da31b65` message and the 123-column line (taste): left as they are and named in the hand-back.
