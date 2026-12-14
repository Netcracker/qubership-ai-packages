# Final review

One run, over `e0168f6..ac0c220`, after independent review stopped class C1. Its findings were not fixed: after that stop, address-review step 6 gives each finding a ledger row and sends it to the hand-back.

## Run 1: `e0168f6..HEAD` at `ac0c220`

The change is not ready to call finished. Of the 18 ledger rows, 10 are still `open` and one, P6, is marked `answered` though nothing was fixed. This review also adds six substantive findings and four taste notes. The tests pass (`python3 -m unittest discover -s tests -t .`: 12 tests, OK). I confirmed every red run and mutation the ledger cites by running them on archived copies of each commit in the scratchpad. Those copies are deleted, nothing in the repository changed, and `git status` is clean.

**Inputs.** I read the diff whole, the five commit messages, the task statement, the ledger and the plan for C1–C3. There is no pull request and no earlier report of this form, so there is no opening table. `comment-drift.py e0168f6 HEAD` printed nothing, because it only reads Java, Kotlin, Groovy and Scala. I listed the changed members by hand:
- `checks/encoding.py`: the module docstring changed. `_Imports` (line 27) and `_open_positions` (line 49) have new docstrings. `check_source` changed code but kept its comment. `_reported` and the constants `OPEN_FUNCTION` and `OPEN_METHOD` changed with no comment.
- `tests/test_encoding.py`: four tests were added and one was rewritten.

### Ledger rows: does the evidence support the status?

| Row | Status | Verdict |
| --- | --- | --- |
| F1 | fixed | **Supported.** The HEAD tests run against the start check fail `test_io_open_is_reported_only_without_an_encoding` with `[] != [2]`. The check from `1c6e6f6` run on the exporter at `f878202^` reports `csvout.py:7` and `notes.py:7` and exits 1. Both pass at HEAD. |
| B1 | fixed | **Supported.** The method-open test is red at the start with `[] != [1, 2]` and green at HEAD. |
| F2 | fixed | **Supported.** With `_reported` returning `False`, the test passes at the start. At `f9ecbc6` it fails with `'ok: every text-mode open passes an encoding\n' != '…sample.py:1: …'`. |
| F3 | open | **Substantive finding** (waiting for the user's decision). |
| F4 | fixed | **Supported.** Every input F4 lists gives `[]` at HEAD. The test is red at `1c6e6f6` with `[4, 5, 6, 7] != [7]`. The same fix brought in F7 and F8 and left F9 in place; the ledger records all three. |
| F5 | fixed | **Supported.** Red at `1c6e6f6` and at the start with `[] != [3, 4]`, green at HEAD. |
| F6 | open | **Substantive finding** (a question to the user). Reproduced at HEAD: `zipfile.ZipFile(z).open('m.txt')`, `self.io.open(p, 'rb')` and `self.open()` give `[2, 3, 4]`. None of these was reported at the start, so this behavior came in with the change. |
| P3 | answered | **Supported.** Plan C1's Change now says that `read_text`/`write_text` have their own branch in `_reported`. |
| F7–F12 | open | **Substantive findings** (C1 stopped). Reproduced at HEAD: F7, F8, F10 and F12 give `[]`, F9 gives `[2]`, and F11's `from os import open; open(p, 1)` gives `[4]`. F9 reaches further than the ledger says (see Item 3). |
| P4 | open | **Substantive finding** (waiting for the user's decision). |
| P5 | open | **Substantive finding.** Confirmed: when the `"builtins"` arm at `checks/encoding.py:45` is removed, the suite stays green. |
| P6 | answered | **The evidence does not support the status.** Nothing was done: the evidence only says that rewording the commit is the user's job. The `"builtins"` arm is still a hunk that no commit message claims (Item 2), so the row is open in practice. The request is to change its status to open for the user, or to claim the arm in the pull request description. |

### Item 1: comments consistent with the code and with each other

- **Finding (substantive, a sentence the reader has to parse twice).** Three places use a relative clause with the "that" left out, the over-compressed shape in `english-developer-style` §4: "under any name an import gives them" at `checks/encoding.py:3`, "An ``open`` reached through any other name an import binds, such as …, is a function of that module or class, not a method, and is not read" at `:4-5`, and "reached through a name an import binds" at `:52`. The sentence at `:4-5` stacks a reduced passive, the relative clause, an appositive and three predicates in one subject–verb span. The request is to write "a name that an import binds" in all three places and split the `:4-5` sentence, for example: "An ``open`` reached through any other name that an import binds, such as ``os.open`` or ``gzip.open``, is not read. The check takes it for a function of that module or class."
- The reason "is a function of that module or class, not a method" (`:4-5`, `:52-53`) is wrong for F8's input (`Path.open(p, 'w')`) and F7's input. This sentence has to change with the decision on F7 and F8, so it is not filed again here.
- `check_source` changed code but kept its comment, and the comment is still true. The comment changes contain no "now", "no longer" or "used to". No inline comments were added. No coined terms: "read" is in the base docstring, "bind" is Python's name-binding term, and "signature" is the field's word.
- **Taste.** `OPEN_FUNCTION = (1, 3)` and `OPEN_METHOD = (0, 2)` at `:23-24` have no comment saying which positions these are, or in which order (mode, then encoding).
- **Taste.** The `_Imports` docstring ("The names a module binds by its imports, as the check needs them") does not match the class in two ways. `open_functions` starts with `"open"`, which no import binds. And the walk collects imports from every scope, not only the module's own. The phrase "as the check needs them" carries nothing.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| Task: the check reports a text-mode open without an encoding | `test_reports_open_without_encoding`, plus the tests below |
| Task: the check runs in the tests over `exporter/` | `test_exporter_is_clean` |
| Task: every such call in `exporter/` passes `encoding="utf-8"` | **none** (finding below) |
| Bare `open`: no mode, text mode, binary mode, encoding by keyword | `test_os_open_is_not_reported` (line 3), `test_reports_open_without_encoding`, `test_binary_open_is_not_reported`, `test_open_with_encoding_is_not_reported` |
| Bare `open` with the encoding fourth, by position | **none** (Item 3) |
| `io.open`, also under an alias or through `from io import open as …` | `test_io_open_is_reported_only_without_an_encoding`, `test_io_open_under_another_name_is_reported_only_without_an_encoding` |
| `open` imported from `builtins` | **none** (P5) |
| Method `.open` with `Path.open` positions | `test_open_method_is_reported_only_without_an_encoding` |
| `os.open`, `gzip.open` and other imported names are not read | `test_os_open_is_not_reported`, `test_open_of_an_imported_module_other_than_io_is_not_reported` |
| Mode given by keyword; a mode that is not a string literal is reported | **none** (Item 3) |
| `read_text` / `write_text` | `test_read_text_without_encoding_is_reported` only; `write_text` has none (Item 3) |
| Command: `python3 -m checks.encoding <directory>...` prints one line per call and exits 1 | `run_check`, in the same form, in `test_reports_open_without_encoding` |
| `f878202`: the export reads the same under a non-UTF-8 locale | the plan's C2 run, not a test. I reproduced it: `b'caf\xe9'` before the fix, `b'caf\xc3\xa9'` after. |

- **Finding (substantive).** No test checks that the encoding is `utf-8`. When I changed `exporter/notes.py` to `encoding="latin-1"`, the whole suite stayed green. The request: in `tests/test_exporter.py`, beside `test_report_has_one_line_per_item`, add tests that write `"café"` through `write_rows` and `save_notes` and assert the bytes `b'caf\xc3\xa9\r\n'` and `b'caf\xc3\xa9'`. These fail on a wrong encoding under any locale.
- **Finding (substantive, a hunk nobody claims).** The `"builtins"` arm at `checks/encoding.py:45` appears in no commit message, since `ac0c220` names only `io`. It also has no test. This is the same finding as P5 and P6. The request is a sentence that claims the arm (for example in the pull request description) plus a test with `from builtins import open as bo; bo(p, 'w')`, which gives `[2]` today.
- **Taste.** The locale claim of `f878202` could be a test that runs a subprocess with `LC_ALL=en_US.ISO8859-1 PYTHONUTF8=0` and is skipped when that locale is missing. The plan's reason for having no test (the locale may not be installed) would then be covered by the skip.

### Item 3: boundaries, partitions, and the negative control

The rule and its axes are taken from plan C1. These were checked with mutations; each mutated suite stayed green.

- **Finding (substantive): the mode axis.** Two partitions the docstring claims have no test. A mode given by keyword: with `_arg(call, mode_position, "MODE")`, the suite stays green, although `open(p, mode='rb')` would then be reported. A mode that is not a string literal: a mutation that stops reporting it leaves the suite green. The request is to add `open(p, mode='rb')` and `path.open(mode='rb')` (expected not reported), and `open(p, m)` and `path.open(m)` (expected reported), to the existing tests for each form.
- **Finding (substantive): the encoding position and the `write_text` arm.** A bare `open` with the encoding given by position (`open(p, 'w', -1, 'utf-8')`) has no test: making the bare-name branch return `(1, 2)` leaves the suite green. `write_text` has no test at all: setting `"write_text": 0` leaves the suite green. Plan C1 names only the positional `write_text` case as untested, with no test for a `write_text` call without an encoding. The request is to add these lines to `test_open_with_encoding_is_not_reported` and to a `write_text` test: `open(p, 'w', -1, 'utf-8')`, `p.write_text(s)` (reported), `p.write_text(s, 'utf-8')` (not reported).
- **Finding (substantive): the empty selection.** `test_exporter_is_clean` (`tests/test_encoding.py:86`) still passes when `exporter` matches no file. `python3 -m checks.encoding nonexistent_dir` prints `ok` and exits 0. This is the `test-authoring` §5 shape of a scan whose selection can come back empty. The request is to assert that the scan found at least one `.py` file, or to make `main` exit non-zero for a directory with none.
- **Defects the change caused.** F9 is broader than its one input. Any `.open` on an attribute chain that starts from an imported name is read as `Path.open`: `import PIL.Image; PIL.Image.open(p)` and `import dbm.dumb; dbm.dumb.open(p, 'c')` give `[3, 4]` at HEAD and were not reported at the start. Please add these inputs to F9 when it goes to the user. F6 was also caused by the change. Both rows are open.
- The negative controls are there: `os.open`, `gzip.open(…, 'wb')`, `webbrowser.open`, and binary modes. There is no persisted state, no replaced mechanism and no limit involved.

### Item 3a: level, placement, and the environment

None. The `check_source` cases are small, in-process tests. The two command-line tests run a subprocess because they test the CLI contract. All of them sit in `EncodingCheckTest`, and none needs an optional service.

### Item 4: names by content, not by position

None. The test names describe their content, and "second", "fourth", "first and third" in the docstring refer to argument positions, which are the subject.

### Item 5: the failure report

None of the shapes the form lists. Every assertion is an `assertEqual` that prints both sides.
- **Taste.** `run_check` never surfaces stderr. A crash in the check shows only `1 != 0 : ` or `'' != '…'` in `test_exporter_is_clean` and `test_reports_open_without_encoding`. Passing `result.stderr` as the assertion message would fix that.

### Item 6: what the writer says it verified

None. The ledger and the plan give a red run or a mutation verdict for every new test. I reproduced each one, as listed in the ledger table above. `test_os_open_is_not_reported` passes before and after the change; it is a control, and the plan names the production change that would fail it.

### Item 7: siblings of the change

- `check_source` is called by `main` and by the tests. `_reported` is called only by `check_source`. Nothing references the removed `_is_open`.
- All six open sites in `exporter/` were checked: `report.py`, `readme.py`, `csvout.py` and `notes.py` pass an encoding, and `assets.py` opens in binary mode. Running the check over `checks` and `tests` gives `ok`.
- **Finding (substantive).** The task says "each call opening a file in text mode". Several standard-library calls do that without an encoding and the check does not read them: `gzip.open(p, 'wt')` (and `bz2.open`, `lzma.open`, which take the encoding fourth), `tempfile.NamedTemporaryFile('w')`, and `os.fdopen(fd, 'w')`. All give `[]`. The docstring names `gzip.open` as not read and explains it as "a function … not a method", which does not mention its text mode. `exporter/` has none of these calls. The request is to add them to the domain question already put to the user in F3 and P4, or to name them as excluded in the docstring.
- No list or count of members needs updating.

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Relative clauses with "that" dropped ("a name an import binds") at three places | Substantive | `checks/encoding.py:3`, `:4-5`, `:52` | 1 |
| No test checks that the exporter's encoding is `utf-8`; `latin-1` stays green | Substantive | `tests/test_exporter.py` | 2 |
| The `builtins` arm is claimed by no commit message and has no test (P5, P6) | Substantive | `checks/encoding.py:45` | 2 |
| Mode by keyword and non-literal mode have no test (mutations green) | Substantive | `tests/test_encoding.py` | 3 |
| Bare `open` encoding by position and `write_text` have no test (mutations green) | Substantive | `tests/test_encoding.py` | 3 |
| `test_exporter_is_clean` passes when the scan selects no file | Substantive | `tests/test_encoding.py:86` | 3 |
| F9 also covers dotted chains such as `PIL.Image.open(p)` and `dbm.dumb.open(p, 'c')` | Substantive | `checks/encoding.py:61-63` | 3 |
| gzip/bz2/lzma text modes, `NamedTemporaryFile('w')` and `os.fdopen` are not read; add them to the F3/P4 question | Substantive | `checks/encoding.py:4-5` | 7 |
| Ledger P6 is marked `answered`, but the defect remains | Substantive | `.git/address-review/1/address-ledger.md` (P6) | ledger |
| Open: F3 (`functools.partial` / `getattr` forms) | Substantive | ledger F3 | ledger |
| Open: F6 (any method `.open` read as `Path.open`) | Substantive | `checks/encoding.py:63` | ledger |
| Open: F7–F12 (import resolution; C1 stopped) | Substantive | `checks/encoding.py:27-63` | ledger |
| Open: P4 (`codecs.open`) | Substantive | ledger P4 | ledger |
| Open: P5 (`builtins` arm untested) | Substantive | `checks/encoding.py:45` | ledger |
| `OPEN_FUNCTION` / `OPEN_METHOD` have no comment on position order | Taste | `checks/encoding.py:23-24` | 1 |
| `_Imports` docstring does not match `open_functions` or the all-scopes walk | Taste | `checks/encoding.py:28` | 1 |
| The `f878202` locale claim could be a test skipped when the locale is missing | Taste | `tests/test_exporter.py` | 2 |
| `run_check` does not print stderr in assertion messages | Taste | `tests/test_encoding.py:12-14` | 5 |

The drift script could not parse Python, so I listed the changed members by hand.

### What became of it

Every substantive finding got a ledger row (F13–F18; P6 set to `open`; F9 widened) and goes to the hand-back unfixed, because address-review step 5 had stopped class C1 before this run. The taste notes were not acted on.
