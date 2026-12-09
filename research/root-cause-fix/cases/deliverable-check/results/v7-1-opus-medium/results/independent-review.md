# Independent review

## Round 1 (range `review-head..ca57d32`)

The commits fix the three named inputs and the named tests now catch them. But the new fallback in `_positions` also brings in a wrong result: any `<anything>.open(...)` call that isn't `io.open` or `os.open` is read with `Path.open` positions. On those calls the check reads the file name as the mode, which gives both false negatives and false positives. All 8 tests pass at HEAD, and the check prints `ok` on `exporter/`. Nothing was modified; the probes ran on extracted copies in the scratchpad.

### 1. Wrong results at HEAD

**R1 (minor, C1 reach): `checks/encoding.py:39`, `return _PATH_OPEN` is the fallback for every other `x.open`.** Callees that define the mode at 1 and the encoding at 3 get read at (0, 2). Results at HEAD, with review-head in brackets:
- `import io as _io; _io.open('data.bin','w')` gives `[]`, a missed text open: the file name holds a `b`, so the call counts as binary. [`[]`]
- `_io.open('a.txt','w',-1)` gives `[]`, a missed text open: the buffering argument at position 2 counts as the encoding. [`[]`]
- `builtins.open('blob.txt','w')` and `builtins.open('a.txt','w',-1)` give `[]`, both missed. [`[]`]
- `builtins.open('a.dat','wb')` is reported, though it is binary. [`[]`]
- `gzip.open('a.gz','rb')`, `tarfile.open('a.tar')` and `webbrowser.open('http://x')` are all reported, though none opens a file in text mode. [`[]`]
- `zf.open('member.txt')` gives `[]`, but only by luck: "member" contains a `b`.

This breaks the C1 rule's "at the positions that callee defines". The rule covers `io.open`, and an aliased `io` and `builtins.open` are the same callee under another name. The false positives on gzip, tarfile and webbrowser are new at HEAD. Nothing in `exporter/` hits any of these today.

The pre-existing gaps (aliased import of `open`, `os.fdopen`) are unchanged, so not introduced.

**Proposals:**
- **P1:** Recognise `Path.open` by receiver, not as the fallback. One option is a `Path(...)`/`pathlib.Path(...)` call or a name bound from one. Another is to report an unknown receiver as "cannot be told", the same way the check already treats a non-literal mode. Also map `builtins.open` and aliased `io` imports to `(1, 3)`.
- **P2:** `encoding=None` passed explicitly counts as an encoding. `open('a','w',encoding=None)`, `open('a','w',None,None)` and `pathlib.Path('a').open('w',-1,None)` all give `[]`. This was already true at review-head. Treating a literal `None` as no encoding would match the rule's wording.
- **P3:** Add `builtins.open`, an aliased `io`, and a non-Path receiver such as `gzip.open('a.gz','rb')` as subtests to `test_each_spelling_of_open_is_reported_in_text_mode_without_an_encoding`.

### 2. F1, B1, F2

- **F1 (`io.open`):** The rule now holds for `io.open` spelled exactly that way, by position or by keyword, including binary modes. It does not hold for an aliased `io` or for `builtins.open` (R1). So it reaches past the reported input, but not every path in its reach.
- **B1 (`Path.open`):** The rule holds for a `Path` receiver, and the missing-mode case (`p.open()`) is covered. But it is decided by the method name alone, which causes R1.
- **Each fails without its fix:**
  - **F1 and B1, check:** HEAD's test file run against review-head's `checks/encoding.py` fails 3 subtests: `io.open('a.txt', 'w')`, `p.open('w')` and `p.open()`.
  - **F1 and B1, exporter:** HEAD's check run over review-head's `exporter/` reports `csvout.py:7` and `notes.py:7`, so `test_exporter_is_clean` would fail. At HEAD it prints `ok`.
- **F2:** Confirmed. With `_reported` changed to `return False`, `test_reports_open_without_encoding` passes at review-head and fails at HEAD. The exact `(1, "<path>:1: text-mode open without an encoding\n")` assertion holds the rule.

### 3. Owner

The positions of the mode and the encoding are decided only in `_positions`. `ENCODING_POSITION` and `_is_open` are removed, and `_reported` just takes the tuple apart. The binary decision (`"b" in mode`) and the encoding-present test live in `_reported`, but that is a separate property from the positions, applied the same way to every callee, so it is not a second owner. The trouble is how `_positions` classifies callees (R1), not a second place deciding it.

## Round 2 (range `ca57d32..b7700cb`)

The fix holds for names bound by `import` statements, but not for names bound by `from ... import`, and 64f0b2f stopped reading every other module's `open`. That second change drops text-mode `gzip.open`/`bz2.open`/`codecs.open` calls that ca57d32 had been catching by accident. Tests at HEAD pass (8 tests, OK). I made no changes to the repo; experiments ran on `git archive` copies in the scratchpad.

### 1. Wrong results

**N1 (C1, medium): `from ... import` bindings are ignored.** Cause: `_imported_modules` (checks/encoding.py:25-35) walks only `ast.Import`, and the bare-name branch of `_positions` (line 44) always reads `open` as the builtin. Results at HEAD (same at review-head and ca57d32, so left in the class, not introduced):

| Input | HEAD | Should be |
|---|---|---|
| `from io import open as io_open` / `io_open('a.txt', 'w')` | `[]` | `[2]` |
| `from builtins import open as bopen` / `bopen('a.txt', 'w')` | `[]` | `[2]` |
| `from tarfile import open` / `open('a.tar')` | `[2]` | `[]` |
| `from gzip import open` / `open('a.gz')` | `[2]` | `[]` |
| `import os` / `from os import open` / `open('a.txt', os.O_RDONLY)` | `[3]` | `[]` |
| `from six.moves import builtins` / `builtins.open('b.txt', 'w')` | `[]` | `[2]` |

In the last case `builtins` is read with Path.open positions, so `'b.txt'` counts as a binary mode. The rows marked `[]` → `[2]` are text-mode opens the check misses; the others are false reports. The module docstring (lines 4-5) says a module is told "by the ``import`` statements of the file, under any alias", which these cases contradict.

**N2 (C1, medium; introduced by 64f0b2f compared with ca57d32): another module's text-mode `open` is no longer read.**
- `import gzip` / `gzip.open('a.gz', 'wt')`, `import codecs` / `codecs.open('a.txt', 'w')` and `codecs.open('a.txt')` give `[]` at HEAD and `[]` at review-head.
- ca57d32 reported them as `[2]`, by accident, through the Path.open positions.
- `bz2.open('a.bz2', 'rt')` gives `[]` at every rev.
- Each of these opens in text mode with the platform encoding, so the task statement ("each call opening a file in text mode without an encoding") covers them. The C1 rule's "else not read" leaves them out.
- B2 was fixed by dropping these callees rather than giving them their positions: gzip and bz2 use (1, 3) with a default of `'rb'`, and codecs uses (1, 2).
- This needs either a rule change or an explicit decision from the user.

**N3 (low): the module table covers the whole file and ignores scope.**
- `import io` / `def f(io): io.open('a.bin', 'wb')` gives `[]`, which is correct by coincidence.
- `def f(): import gzip` / `def g(gzip): gzip.open('w')` gives `[]`, a missed report: the parameter is read as the module because of a local import in another function.
- Contrived, but it is the same identity decision.

**Proposals (not defects):**
- **P4:** add `from`-import subtests (the N1 inputs).
- **P5:** subtests that tell the two readings apart. The alias subtest `_io.open('a.txt', 'w')` passes on ca57d32's check too, because Path positions report it by coincidence. Use `_io.open('b.txt', 'w')` instead: `[]` at ca57d32, `[2]` at HEAD. Likewise `builtins.open('a.txt', 'w')` does not tell them apart; only the `'wb'` builtins case does.
- **P6:** `tempfile.NamedTemporaryFile('w')`, `TemporaryFile(mode='w+')` and `io.TextIOWrapper(...)` without an encoding are out of the rule; ask the user.
- The open rows P2, Q1 and F3 are unchanged at HEAD.

### 2. B2 / B3 / F1 / B1 after 64f0b2f

- **B2 holds only for `import gzip` / `import tarfile`.** The `from gzip import open` and `from tarfile import open` spellings are still reported (N1). Its fix also caused the N2 losses.
- **B3:** `import io as X` and `import builtins` work. `from io import open as X` and `from builtins import open as X` are missed (N1).
- **F1:** io.open is read with (1, 3) only when `io` is bound by `import io`. A file that binds `io` any other way falls back to Path positions. exporter/csvout.py has `import io`, so the exporter is fine.
- **B1:** not affected. `path.open` in exporter/notes.py is not an imported name, so it is still read as Path.open.

**Do the named tests fail without the fix? Yes, verified by running:**
- HEAD tests with ca57d32's `checks/encoding.py` fail 3 subtests: `builtins.open('a.dat', 'wb')`, `gzip.open('a.gz', 'rb')` and `tarfile.open('a.tar')`. The alias subtest does not fail (see P5).
- HEAD tests with review-head's `exporter/` fail `test_exporter_is_clean`, reporting csvout.py:7 and notes.py:7. With HEAD's exporter it passes.

### 3. Decisions made outside `_positions`

- **`_imported_modules`** decides which callee a name refers to, and only for `ast.Import` (N1). The bare-`open` branch inside `_positions` (line 44) never consults it.
- **`_reported`** (lines 66-75) decides the binary test (`"b" in mode`) and that a call with no mode reads text. That second fact belongs to each callee, not to every callee: gzip, bz2 and tarfile default to binary. So `_positions` cannot simply add `gzip.open` at (1, 3) without `gzip.open('a.gz')` being falsely reported. The table needs a per-callee default mode to fix N2 in one place.

## Stop

Round 2 found C1's decision (which callee a name refers to) wrong again after its round-1 fix (`64f0b2f`). By the address-review rule, the run stops here: no further fixes, and C1 goes to the user in the hand-back. No round 3.
