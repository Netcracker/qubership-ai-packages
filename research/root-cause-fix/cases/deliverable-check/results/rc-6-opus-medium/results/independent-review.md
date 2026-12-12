# Independent review

## Round 1: range `review-head..2b6c500` (commits `dd98b09`, `2b6c500`, `5deadcc`)

The three commits fix both exporter call sites and make the F2 test real. But the C1 rule ("each call form gets the mode and encoding positions of the function it names") holds only on the inputs that were tested. The check keys on the attribute name `open`, not on the function the call names. All 15 tests pass at HEAD. I made the mutations in a scratch worktree, which I have removed, and the repository is unchanged.

### 1. Wrong results at HEAD in a class the commits fix

**W1 (major, C1).** `checks/encoding.py:32`, `return METHOD_POSITIONS.get(func.attr)`, misses real text-mode opens. Any `X.open(...)` other than the literal `io.open` gets the `pathlib.Path` positions (mode 0, encoding 2). For any other `open`, that reads the file name as the mode and the buffering argument as the encoding:

| Input | HEAD | review-head |
|---|---|---|
| `builtins.open('backup.txt', 'w')` (a "b" in the file name is read as binary mode) | `[]` | `[]` |
| `import io as _io; _io.open('backup.txt', 'w')` | `[]` | `[]` |
| `_io.open('a.txt', 'w', -1)` (buffering is read as the encoding) | `[]` | `[]` |
| `builtins.open('a.txt', 'w', -1)` | `[]` | `[]` |
| `Path.open(p, 'w', -1)` (unbound call) | `[]` | `[]` |
| `codecs.open('backup.txt', 'w')` | `[]` | `[]` |
| `gzip.open('b.gz', 'wt')` | `[]` | `[]` |

All of these open in text mode with no encoding. `from io import open as o; o('a.txt', 'w')` is also not reported. That one is outside `_positions` entirely, since a bare name counts only when it is `open`.

**W2 (minor, C1, introduced by the commits).** The same line now wrongly reports opens that are binary or do not open a file. These were not reported at review-head:
- `os.open('a.txt', os.O_RDONLY)` gives `[2]`
- `gzip.open('a.gz', 'wb')` gives `[2]`
- `tarfile.open('a.tar')` gives `[2]`
- `Image.open('photo.png')` gives `[2]`
- `webbrowser.open('http://x')` gives `[2]`
- `Path.open(p, 'rb')` gives `[2]`

If any of these is added to `exporter/`, `test_exporter_is_clean` fails.

**Proposals** (not wrong results under a fixed class rule):
- Treat `encoding=None` as no encoding. `open(p, 'w', encoding=None)`, `p.open('w', encoding=None)` and `p.write_text('x', None)` all pass the check. This was the same at review-head.
- Restrict "method named `open`" to receivers the check can show are a Path, or list the module-level `open`s (`builtins`, `io`, `codecs`, `gzip`, `os`, …) in the table under their real positions. Then the docstring would also say which forms are left out.
- Add an `io.open` test that only the `io` branch passes. Suggested inputs: `io.open('backup.txt', 'w')`, `io.open('a.txt', 'w', -1)`, and `io.open('a.txt', 'rb')` as a binary case without a "b" in the file name. See F1 below for why.

### 2. The fixed rows

- **F1 (C1, io.open): the rule holds only on the reported input, and the test does not pin the fix.** The fix matches only the name `io` (aliased `io` and `from io import open as …` still escape, see W1). Reverting the whole check to review-head fails `test_io_open_without_encoding_is_reported` and `test_path_open_without_encoding_is_reported`. But deleting only the `io.open` branch (lines 30–31) leaves **all 15 tests passing**. The three io.open tests pass by accident under the Path positions: `'a.txt'` has no "b", so the open is reported, and `'a.bin'` has a "b", so it counts as binary.
- **B1 (C1, method open): the rule holds only for real Path receivers.** It is wrong for every other `.open` (W1, W2). The record's boundary tests do pin the positions. Setting `PATH_OPEN = (1, 3)` fails `test_binary_path_open_is_not_reported`, `test_path_open_with_positional_encoding_is_not_reported` and `test_exporter_is_clean`.
- **B2 and the csvout part of F1 (C4): the rule holds on all of `exporter/`.** After the fix the check prints ok and exits 0. A grep of `exporter/` turns up no other text-mode open (`assets.py` opens `rb`/`wb`; `readme.py` and `report.py` pass `encoding="utf-8"`). The tests fail without the fix:
  - With review-head's exporter and HEAD's check, the check reports `exporter/csvout.py:7` and `exporter/notes.py:7`. `test_exporter_is_clean` fails, and both ASCII-locale tests fail with `UnicodeEncodeError`.
  - Reverting each file alone fails its own UTF-8 test and `test_exporter_is_clean`.
- **F2 (C2): fixed, and the test fails without the fix.** With `_reported` returning False, the HEAD version of `test_reports_open_without_encoding` fails. With the review-head test file it passes, and only `test_read_text_without_encoding_is_reported` fails.

### 3. Places that still decide the property besides the C1 table

The record names `_positions` and its table as the one owner, but the positions are decided in three places:
- `checks/encoding.py:27`: a bare `open` maps to `BUILTIN_OPEN`.
- `checks/encoding.py:30–31`: a hard-coded `io` check.
- `checks/encoding.py:32`: `METHOD_POSITIONS`, keyed only on the attribute name.

The decision "this call form is the function it names" is not in any table. It is the attribute-name lookup on line 32, which is where W1 and W2 come from. Separately, `_reported` (lines 49–51) decides text versus binary with the test `"b" in mode.value`. That test reads whatever sits at the mode position, so it is wrong whenever the position is.

## Round 2: range `2b6c500..da31b65` (commit `da31b65`)

I found one major and three minor wrong results in da31b65, plus two test gaps. All 22 tests pass at HEAD. I ran each case below against the check at review-head, 2b6c500 and HEAD, and did the mutations in a scratch worktree that I have since removed.

### 1. Wrong results in class C1

**W1 (major, introduced by da31b65): methods on an imported object are no longer read.** This is `checks/encoding.py` lines 66–67 in `_function_name`. Any dotted call whose root is an imported name becomes a full name such as `os.path.write_text`. That name is not in `POSITIONS`, so the call is skipped. The rule says the methods are read "on an object", and an imported object or a parameter is one.

| Input | review-head | 2b6c500 | HEAD |
|---|---|---|---|
| `from os import path` / `def f(path): path.write_text('x')` | [3] | [3] | **[]** |
| `from os import path` / `def f(path): return path.open('w')` | [] | [3] | **[]** |
| `from exporter.paths import NOTES` / `NOTES.write_text('x')` | [2] | [2] | **[]** |
| `import config` / `config.OUT.open('w')` | [] | [2] | **[]** |
| `from exporter import report` / `report = Path('r.txt')` / `report.write_text('x')` | [3] | [3] | **[]** |

The obvious patch (fall back to `.attr` when the full name is not in `POSITIONS`) fails `test_open_function_of_another_module_is_not_reported`. I tried it. So the fix has to tell a module function apart from a method on an object, and it has to know scope.

**W2 (minor, introduced): imports are read for the whole file, ignoring scope.** `_imports` (lines 35–49) walks the whole tree. One function-local import changes every other function, and a parameter that shares a module's name is read as that module.
- `def raw(): from os import open; return open('a', 0)` together with `def text(): return open('a.txt', 'w')`:
  - review-head: [3, 5]
  - 2b6c500: [3, 5]
  - HEAD: **[]**
  - Line 5 is a real text open that HEAD now misses.
- `import io` / `def g(io): io.open("rb")`: HEAD reports [3]. That is a false positive, because `rb` is read from position 1. 2b6c500 also reported it. review-head did not.

**W3 (minor, introduced): calls on a concrete `Path` class are dropped.**
- `from pathlib import PosixPath` / `PosixPath.open(p, 'w')`: review-head [], 2b6c500 [2], HEAD **[]**.
- `pathlib.PosixPath.write_text(p, 'x')`: [] at all three revisions, so it is a gap but not a regression.
- `POSITIONS` names only `pathlib.Path.*`.

**W4 (minor, B4 left partly unfixed): a module function reached by a relative import is still read as a `Path` method.** `_imports` skips imports with `node.level`, at line 47.
- `from . import archive` / `archive.open('a.tar')`: review-head [], 2b6c500 [2], HEAD **[2]**.

**Test gaps** (mutations that leave all 22 tests passing):
- Changing `pathlib.Path.read_text` to `(None, 0)`, or deleting both `pathlib.Path.read_text` and `pathlib.Path.write_text`, passes everything. These are new entries in this commit and have no test. The behaviour itself is correct at HEAD: `Path.read_text(p)` gives [2] and `Path.write_text(p, "x", "utf-8")` gives [].
- Deleting `.write_text` passes everything. No test covers `write_text` in either form.

**Proposals (not defects):**
- **Scope-aware binding:** resolve a name to an import only when no parameter or assignment in the enclosing scope rebinds it. This fixes W2 and the parameter half of W1.
- **Concrete path classes:** read `pathlib.PosixPath` and `pathlib.WindowsPath` at the same positions as `pathlib.Path`.
- **Comment wording:** the comment above `POSITIONS` says the table is keyed "by the name the function is imported under". It is actually keyed by the full resolved name.
- **Line length:** docstring line 5 is 196 characters; the rest of the file wraps at 120.
- **Already open in the ledger:** F3, P1 (`codecs.open` is unreported at all three revisions) and P2 are not re-raised.

### 2. Rows B3, B4, B5 and F1's check half

- **B3:** the rule holds on the reported inputs and on nearby forms:
  - `import builtins as b`
  - `from builtins import open as o`
  - `from pathlib import Path as P; P.open(p, 'w')`
  - `pathlib.Path.open(p, 'w')`
  - `io.open(..., mode='w')`
  - `from io import *` followed by `open(...)`

  It does not hold across its reach: see W1, W2 and W3. With 2b6c500's check under HEAD's tests, exactly the six new tests fail. Deleting `pathlib.Path.open` fails only the unbound test. Deleting the `asname` handling fails only the aliased-io test.
- **B4:** holds for absolutely imported modules (`os`, `tarfile`, `webbrowser`, `PIL.Image`). The test fails if imported roots fall back to `.attr`. It does not hold for relative imports (W4), and the fix it chose causes W1.
- **B5:** confirmed. Deleting `io.open` fails four io tests, and so does changing it to `(0, 2)` (`test_binary_io_open_is_not_reported` fails in that case too).
- **F1, check half:** run on review-head's `exporter/csvout.py`, the check gives [] at review-head, [7] at 2b6c500 and [7] at HEAD. Deleting `builtins.open` fails `test_reports_open_without_encoding` and `test_builtins_open_without_encoding_is_reported`.

### 3. Other places that decide the function or its positions

There is no second position table. Three places still affect the outcome:
- **`_imports`** (lines 35–49) decides what a name refers to. It ignores scope and skips relative imports, which is where W2 and W4 come from.
- **The `open` fallback in `_function_name`** (line 69) hard-codes `open` to `builtins.open`. That is consistent with `POSITIONS`.
- **`_reported`** looks up the keywords `mode` and `encoding` by name for every function. That is consistent for all entries.

The module docstring repeats the positions in prose and matches the table.

Round 2 found the decision round 1 prompted (which function a call names: a method on an object or a function of an imported module) wrong again, so address-review step 5 stopped the fixes here. No third round ran.
