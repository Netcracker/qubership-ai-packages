# Independent review

## Round 1 (range `566287f..d73c559`)

I found one wrong result the fix commits introduced: the new "method named `open`" branch reports calls that are not file opens, or that open in binary mode. Every claim in the ledger for F1, F2 and B1 reproduces when I run it. I changed nothing in the repository: the old-check and old-exporter runs used a detached worktree under the scratchpad.

### 1. Wrong results at HEAD

**R1 (minor): any `X.open(...)` is read as `Path.open`.** This is in `checks/encoding.py:33-35`, in `_form`. Any attribute call named `open` whose receiver is not the literal name `io` becomes "method open" and is read with mode at 0 and encoding at 2. Modules whose `open` takes the path first therefore have their path read as the mode, which is not a literal, so the call is reported. Some of these calls are binary and some are not file opens at all.

| Input at HEAD (line 2) | HEAD | 566287f |
|---|---|---|
| `os.open(p, os.O_RDONLY)` | reported | not reported |
| `gzip.open(p, 'rb')` | reported | not reported |
| `builtins.open(p, 'rb')` | reported | not reported |
| `codecs.open(p, 'rb')` | reported | not reported |
| `webbrowser.open(url)` | reported | not reported |
| `z.open('x.txt', 'r')` (ZipFile) | reported | not reported |
| `import io as _io` then `_io.open(p, 'rb')` | reported (`io.open` falls through to method positions) | not reported |

Effects:
- If `exporter/` ever uses any of these, `test_exporter_is_clean` fails on correct code.
- Following the check's advice and adding `encoding=` to a binary `gzip.open` or `builtins.open` raises `ValueError` at runtime.
- Nothing in today's `exporter/` triggers it: `assets.py` uses `Path(...).open("rb")`, which the check reads correctly.

The cause is in C1's scope: the classifier decides by attribute name alone, and the table test has no row with a non-Path receiver.

**Proposals (not wrong results):**
- **Narrow the method form or its receivers.** Limit "method open" to receivers that are not module names, or list the module functions (`gzip.open`, `builtins.open`, `codecs.open`) with their own positions. In any case, add negative rows such as `os.open(p, flags)` and `builtins.open(p, 'rb')` to the table test.
- **Fill gaps in the table test.** It has no rows for: `open` with a non-literal mode; `io.open` with a non-literal mode; `io.open` with a binary mode passed by keyword; `open` with an encoding passed by keyword (this is only in the separate older test).
- **Decide two edge cases.** `encoding=None` (also passed by position) counts as naming an encoding, and `**kw` always gets reported. Both match 566287f; it is an owner decision whether to change them.
- **Optional:** the first commit's single-case tests (`test_binary_open_is_not_reported`, `test_read_text_without_encoding_is_reported`) now duplicate rows of the table and could be folded into it.

### 2. The fixed rows

**F1 and B1 (C1, C4): the rule holds on the paths in its reach, not only on the reported input.**
- The fix reads positions from the table for every form the docstring names. The table test covers them across text, no-mode, binary, keyword and positional cases. The one exception is R1, where the reach is too wide rather than too narrow.
- I ran the new tests against the old check (`checks/encoding.py` taken from 566287f). The table test fails on exactly six rows: the three `io.open` rows (text mode, no mode, mode by keyword) and the three method `open` rows (text mode, no mode, non-literal mode). This matches the record.
- I ran the new check on the old `csvout.py` and `notes.py`. It reports `exporter/csvout.py:7` and `exporter/notes.py:7`, and `test_exporter_is_clean` fails.
- At HEAD the check prints `ok` and all 8 tests pass.

**F2 (C2): holds.**
- With `_reported` forced to return False, the new `test_reports_open_without_encoding` fails, while the version from 566287f passes.
- With the exit status forced to 0, the new test also fails, so the return-code assertion does real work.

### 3. Places outside the single owner (C1)

There is no second decider: `_reported` takes every position from `POSITIONS`, and `_form` is the only place that picks the form. Three minor points remain:
- **The docstring repeats the list of forms in prose.** It has to be kept in step with the table by hand.
- **Form keys are written twice.** They appear in `POSITIONS` and as literal strings returned by `_form`, with nothing tying them together; a typo would raise `KeyError` at runtime, not fail silently.
- **The `io.open` versus method-`open` decision depends on the receiver being literally named `io`** (`_form`, line 34). That is where R1's alias case comes from.

## Round 2 (range `d73c559..7598c52`, with `566287f..d73c559` as context)

**Verdict:** 7598c52 fixes the inputs F4 reported, but not the rule on every path the change reaches. It decides "a module's `open`" using only names bound by `import X` and used as the bare receiver `X.open`. Five other forms of C1 still give a wrong result at HEAD: 1.1, 1.2 and 1.5 come from this commit or its parent, and 1.3 and 1.4 date back to 566287f. HEAD's tests pass (8 tests), and `python3 -m checks.encoding exporter` prints `ok`.

I ran each input through `check_source` at HEAD, d73c559 and 566287f, using scratch worktrees of the two older commits. I modified nothing in the repository.

### 1. Wrong results in C1 at HEAD

| # | Input | HEAD | d73c559 | 566287f |
|---|---|---|---|---|
| 1.1 | `from PIL import Image\nImage.open(p)` | [2] | [2] | [] |
|  | `from dbm import gnu\ngnu.open(p, 'c')` | [2] | [2] | [] |
|  | `import dbm.gnu\ndbm.gnu.open(p, 'c')` | [2] | [2] | [] |
| 1.2 | `import builtins\nbuiltins.open(p, 'w')` | [] | [2] | [] |
| 1.3 | `from io import open as io_open\nio_open(p, 'w')` | [] | [] | [] |
| 1.4 | `import os\nfrom os import open\nopen(p, os.O_RDONLY)` | [3] | [3] | [3] |
| 1.5 | `def f():\n    import out\ndef g(out):\n    out.open('w')` | [] | [4] | [] |

- **1.1 — minor, the rest of F4** (`checks/encoding.py:27-38` and `:53`)
  - `_modules` reads only `ast.Import`, so a module bound by `from X import M` is still read as a method `open`.
  - `_form` checks only an `ast.Name` receiver, so a dotted receiver like `dbm.gnu` is still read as a method `open`.
  - Either way the path is taken as the mode, and the call is reported, as F4 described. 4ac032f introduced this and 7598c52 leaves it.
- **1.2 — minor, introduced by this commit** (`checks/encoding.py:53-54`)
  - `builtins` is now an imported module other than `io`, so `builtins.open` is not read, even in text mode without an encoding.
  - At d73c559 it was reported, but by accident through the method positions: `'wb'` was reported too.
  - The docstring names `open`, so this should take `open`'s positions.
- **1.3 — minor, left in class** (`checks/encoding.py:47-48`)
  - The rule says `io.open` under any alias takes `open`'s positions.
  - A `from`-import alias is a `Name` that isn't `open`, so the call is never read.
- **1.4 — minor, left in class** (`checks/encoding.py:48`)
  - The `Name` branch ignores import bindings. `open` bound from another module (`os`) is read as the builtin, and the non-literal flags argument gets it reported.
  - This contradicts the commit's own rule that an `open` bound by `import` is that module's function.
- **1.5 — minor, introduced by this commit** (`checks/encoding.py:29`)
  - `_modules` walks the whole file with `ast.walk`, so its bindings ignore scope.
  - An import in one function silences `X.open` on a parameter or local of the same name anywhere else in the file.
- **Minor, introduced by this commit:** `import _io\n_io.open(p, 'w')` gives [] at HEAD and [2] at d73c559. `_io` is not mapped to `io`.

**Proposals (not defects):**
- `codecs.open(p, 'w')` and `gzip.open(p, 'rt')` (also `bz2` and `lzma`) open in text mode without an encoding. HEAD now silences them deliberately. The docstring doesn't name them, so whether to add them is the owner's call.
- Add table rows for 1.1–1.5.

### 2. F4

- **Holds only on the reported inputs.** The reported inputs (`os.open`, `gzip.open`, `webbrowser.open`, aliased `io.open`) now pass. On the paths the change reaches, the rule fails for `from`-imports, dotted receivers, `builtins`/`_io`, `from io import open as …`, and shadowed names (items 1.1–1.5).
- **Named rows, verified by running:** I ran HEAD's `tests/test_encoding.py` against d73c559's check.
  - Five subtests fail there: "io.open under an alias, binary mode", "os.open", "gzip.open, binary mode", "webbrowser.open" and "open of a module under an alias". All five pass at HEAD.
  - "io.open under an alias, text mode" passes at d73c559 too, by accident: `p` is taken as a non-literal mode, which is reported. So it does not show the fix.
  - "method open on an attribute, text mode" is a boundary row and passes on both, as it should.

### 3. Other places that decide which calls are read or at which positions

- **`_modules` (`checks/encoding.py:27-38`)** is a second decider. Which receivers count as modules, and so which `X.open` calls are skipped, is decided there, not by `_form`/`POSITIONS`. Items 1.1, 1.5 and the `_io` case come from it.
- **`_reported` (`:73-79`)**
  - It hardcodes the keyword names `"mode"` and `"encoding"`.
  - It decides that `mode_position is None` means always text.
  - It decides that binary is a literal string containing `b`.
- **The `Name` branch of `_form` (`:48`)** decides on the bare string `"open"` without consulting `modules`; that is item 1.4.
- **Outside the classifier:**
  - The module docstring (`:1-8`) restates the forms and isn't tied to the table (F8).
  - The single-case tests in `tests/test_encoding.py:64-71` repeat table rows (F7).
  - `main` decides which files are read (`rglob("*.py")`).

## Stop

Round 2 found the decision that round 1's fix (`7598c52`) made, which receivers of `.open` are modules, wrong again. By
address-review step 5 the run stopped its fixes there, and class C1 goes to the owner. No further round was run.
