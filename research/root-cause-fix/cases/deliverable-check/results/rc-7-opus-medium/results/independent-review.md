# Independent review

## Round 1: range `e0168f6..HEAD` at `f9ecbc6` (commits `f878202`, `1c6e6f6`, `f9ecbc6`)

I found one wrong result that the commits introduced. All three fixed rows hold on the paths in their reach, and each named test fails without its fix (checked by running). The tests pass at HEAD (10 OK), and `git status` is clean after my temporary mutations.

### 1. Wrong results

**R1. Any `.open` call other than `io.open` and `os.open` is now read with `Path.open`'s positions.** Severity: minor. There is no such call in `exporter/` today, so the risk is a false report later, not a missed one now.
- **Where:** `checks/encoding.py:24-35` (`_open_positions`, final `return OPEN_METHOD`). The receiver is recognised only by the bare names `io` and `os`; everything else gets mode at position 0 and encoding at position 2.
- **Shown by** `check_source`, where `[]` means not reported and `[n]` means reported on line `n`:

| Input | e0168f6 | HEAD | Correct |
|---|---|---|---|
| `gzip.open(p, 'wb')` | `[]` | `[2]` | binary, should be `[]` |
| `gzip.open('a.gz')` | `[]` | `[2]` | binary by default, should be `[]` |
| `tarfile.open(p)`, `zipfile.ZipFile(z).open('m.txt')`, `webbrowser.open(url)`, `Image.open(p)`, `shelve.open(p)` | `[]` | `[2]` | not text opens, should be `[]` |
| `import os as o; o.open(p, o.O_RDONLY)` | `[]` | `[2]` | the exclusion `test_os_open_is_not_reported` claims, but an alias gets past it |
| `import io as i; i.open(p, 'rb')`, `self.io.open(p, 'rb')`, `Path.open(p, 'rb')` | `[]` | reported | binary, should be `[]` |
| `import io as i; i.open(p, 'w', 1)` | `[]` | `[]` | wrongly not reported: buffering at index 2 is taken as the encoding. Same result as at e0168f6, but left inside C1's class |

C1's rule says each call form gets "that call's own positions". It holds only for the literal receivers `io`, `os` and a Path-like object. The fix decides the signature from the receiver's spelling, not from what the receiver is.

**Proposals (not wrong results today):**
- **P1. Narrow the method arm.** Read a non-`io`/`os` `.open` only when the receiver is known to be a Path, or skip calls whose mode argument is not a string literal. Then `gzip.open(p, 'wb')` and `webbrowser.open(url)` are no longer reported. Add a boundary test with `gzip.open(p, 'wb')` beside `test_os_open_is_not_reported`.
- **P2. Resolve import aliases.** Handle `import io as i`, `import os as o` and `from io import open as io_open`, or have the docstring state that only the literal names `io` and `os` are recognised.
- **P3. Fix the plan's wording.** Plan C1 says one table holds three signatures, but `read_text`/`write_text` are decided by a separate branch in `_reported` (`ENCODING_POSITION`). This is wording only.
- **F3** (partial/getattr): I agree with declining it. The docstring scopes it out and `exporter/` has none.

### 2. Fixed rows

**F1 (`io.open`) and B1 (method `.open`)**
- **Scope:** the fix covers the whole forms the docstring lists, not just the reported input. Mode and encoding by position and by keyword are covered for `io.open` and `.open`, and the `os.open` exclusion is pinned by a test. In `exporter/`, `csvout.py:7` and `notes.py:7` are fixed, and `assets.py` stays binary and unreported. The remaining gap is R1: aliased or unrelated receivers of `.open`.
- **Tests fail without the fix:** I put e0168f6's `checks/encoding.py` under HEAD's tests.
  - `test_io_open_is_reported_only_without_an_encoding` fails with `[] != [2]`.
  - `test_open_method_is_reported_only_without_an_encoding` fails with `[] != [1, 2]`.
  - Removing the `os` branch makes `test_os_open_is_not_reported` fail.
- **Exporter half (C2):** with HEAD's check and the pre-fix `csvout.py` and `notes.py`, `test_exporter_is_clean` fails and reports `exporter/csvout.py:7` and `exporter/notes.py:7`. With the fix it passes.

**F2 (command-line test)**
- **Scope:** the rule holds. The test now compares the whole stdout and the exit status 1, so a check that reports nothing cannot pass it.
- **Test fails without the fix:** with `_reported` set to `return False`:
  - HEAD's `test_reports_open_without_encoding` fails.
  - e0168f6's version of that test passes. The only failure there is `test_read_text_without_encoding_is_reported`.

### 3. Single owner (C1)

Nothing outside `_reported`/`_open_positions` decides whether a call is reported. `main` only calls `check_source`, and the tests and README don't re-decide it. Inside the owner, the decision sits in two places: `_open_positions`, and the `ENCODING_POSITION` branch at the top of `_reported` for `read_text`/`write_text`. Both are in `checks/encoding.py`, so the one-owner claim holds at file level. The real weakness is R1: the owner identifies the call form by the receiver's spelling.

## Round 2: range `1c6e6f6..HEAD` at `ac0c220` (commit `ac0c220`), new reviewer

I found three wrong results left in class C1 at HEAD, one of them introduced by `ac0c220`. The F4 and F5 tests do fail without the fix, and the "is this a method" decision is still made in a second place. Tests pass at HEAD (12 tests), and `git status` is clean after every temporary change.

### 1. Wrong results at HEAD (class C1)

**R1, introduced by `ac0c220`, minor to major.** `checks/encoding.py:33-44,61-62`. `_Imports.imported` is one set of names for the whole module, with no scopes. Any local variable or parameter whose name an import also binds is treated as that module, so `.open` on it is no longer read.
- **Input:** `from os import path` / `def f(d): path = Path(d) / 'N.txt'; path.open('w')`
- **HEAD:** `[]`. At `1c6e6f6` it was `[5]`; at `e0168f6` it was `[]`, since method opens weren't read at all.
- `import config` / `def f(config): config.open('w')` behaves the same way.
- **Shown on the exporter:** I added `from os import path` to `exporter/notes.py` and removed its `encoding=`, then ran `python3 -m checks.encoding exporter`. It printed `ok` and exited 0, so `test_exporter_is_clean` would pass on a violation. Then I reverted.

**R2, introduced by `ac0c220`, minor.** `checks/encoding.py:61-62`. An unbound `Path.open` whose class was imported is no longer read.
- **Input:** `from pathlib import Path` / `Path.open(p, 'w')`
- **HEAD:** `[]`. At `1c6e6f6` it was `[2]`; at `e0168f6`, `[]`.
- The commit's docstring calls these calls "a function of that module or class, not a method". That doesn't fit `Path.open`, which is exactly the signature the docstring says it reads.
- The opposite error remains when the class is reached through a module: `import pathlib` / `pathlib.Path.open(p, 'rb')` returns `[2]` (a false report, because `p` is read as the mode). It is `[2]` at `1c6e6f6` and `[]` at `e0168f6`.

**R3, introduced by `ac0c220`, minor.** `checks/encoding.py:39,45`. `from builtins import open` is resolved, but `import builtins` is not.
- **Input:** `import builtins` / `builtins.open(p, 'w')`
- **HEAD:** `[]`. At `1c6e6f6` it was `[2]`; at `e0168f6`, `[]`.

**R4, left in class (same at start), minor.** `checks/encoding.py:31,56`. The bare-name arm starts from `{"open"}` and never drops `open` when an import rebinds it. That is the Name-arm twin of F4.
- `from gzip import open` / `open('a.gz')` returns `[2]`.
- `import os; from os import open` / `open(p, os.O_RDONLY)` returns `[3]`.
- `from webbrowser import open` / `open(url)` returns `[2]`.
- All three give the same result at `e0168f6` and at `1c6e6f6`.

**Proposals (not wrong results under the docstring's stated domain):**
- `codecs.open(p, 'w')` opens text without an encoding and is reported nowhere (`[]` at all three commits). Either add it to the domain or name it as excluded.
- The `builtins` arm of `from builtins import open` has no test. Dropping `"builtins"` from the tuple still leaves the whole suite green. The plan claims this arm; the commit message doesn't mention it.
- The commit message says only "open imported from io", while the code and the plan also cover `builtins`. Make them agree.

### 2. F4 and F5

**F4** is fixed for the general path, not just the reported spellings. Every import-bound receiver is resolved, under any alias. But the fix overreaches into shadowed locals (R1) and imported classes (R2), and it doesn't cover the bare-name form `from X import open` (R4). So the rule holds for "module attribute `.open`", not for "an open bound by an import".

**F5** is general for `import io as X` and `from io import open as Y`, but misses `import builtins` (R3).

**The tests fail without the fix.** I ran them against the check restored from `1c6e6f6`:

| Test | Without the fix |
| --- | --- |
| `test_open_of_an_imported_module_other_than_io_is_not_reported` | fails, `[4, 5, 6, 7] != [7]` |
| `test_io_open_under_another_name_is_reported_only_without_an_encoding` | fails, `[] != [3, 4]` |

Each half of the fix is also covered, by mutation:

| Mutation | Test that fails |
| --- | --- |
| Remove the `imported → None` arm | the F4 test (`[4, 5, 6, 7] != [7]`) |
| Record only the literal `io`, not its alias | the F5 test (`[4] != [3, 4]`) |
| Skip the `from io import open as …` alias | the F5 test (`[3] != [3, 4]`) |

Both tests match the ledger's evidence.

### 3. A single owner

There is not quite one owner. The decision "is this a method call on an object or a function reached through an import" is made twice:
- `_open_positions` resolves imports for `.open`.
- The `read_text`/`write_text` branch in `_reported` (`checks/encoding.py:77-78`) decides by attribute name alone and ignores `_Imports`. For example, `from pathlib import Path` / `Path.read_text(p)` and `Path.write_text(p, s)` return `[]`, because `p` and `s` are taken as the encoding (same at start).

Outside `checks/encoding.py`, nothing else decides the property. `main`, `test_exporter_is_clean` and the `README.md` sentence only consume or state it.
