# Independent review

## Round 1 (reviewed `05a77de..8b691b3`: `923bffd`, `e112adb`, `8b691b3`)

The reviewer's findings, as given:

### 1. Wrong results

**W1 (minor, introduced).** A module-level `open` that takes the file name first is read with `Path.open` positions, so the check reads the file name as the mode. It now reports calls that open bytes or are not file opens at all. In each case below, a file holding only that call makes the check report it and exit 1. At 05a77de each returned `[]`.
- `zipfile.ZipFile(z).open('data.csv')`
- `webbrowser.open('http://x')`
- `wave.open('a.wav', 'rb')`
- `tarfile.open('a.tar')`
- `gzip.open('a.gz')`, which opens in `rb` by default

**W2 (minor, introduced).** `Path.open` called through the class (the method the docstring names) has every position shifted by one.
- `Path.open(p, 'rb')` is reported at HEAD (`[1]`) but is a binary open. 05a77de: `[]`.
- `Path.open(p, 'w', -1)` is not reported, because the check reads `-1` as the encoding. 05a77de: `[]`.

**W3 (minor, left in the class C1 fixes).** `io.open` or `open` spelled any way other than the bare name `io` gets `Path.open` positions. The check then reads the file name as the mode, so a name that contains `b` counts as binary and the text open goes silently unreported.
- `import io as _io; _io.open('b.txt', 'w')` returns `[]`. Same at 05a77de.
- `builtins.open('b.txt', 'w')` returns `[]`. Same at 05a77de.
- `gzip.open('a.gz', 'rt', 9)` returns `[]`, because the check reads compresslevel 9 as the encoding.

The C1 rule says to read `io.open` with its own signature, so this case is in its reach.

**Proposals (no wrong result requires them):**
- Make `METHOD_OPEN` apply only to a receiver that is plausibly a `Path`, rather than to "anything except `io`/`os`". Alternatively, narrow the docstring to say what is actually read.
- Add a case that pins the `io` arm, for example `io.open('b.txt', 'w')` → `[1]` (see section 2).
- `encoding=None` counts as an encoding, for example `open('a', 'w', encoding=None)` → `[]`. This predates the commits; consider reporting it.
- `review.json` numbers its classes differently from the brief: its C2 is the test finding, and its C3 ("other spellings of open") holds F3. B1 (method `open`) arguably belongs under review C3 rather than being "found here".

### 2. Ledger rows

**F1 (C1 check part, C2 `csvout`).**
- **Rule coverage:** only partial. Bare `io.open` holds, but an aliased `io`, `builtins.open`, and calls through the class do not (W2, W3).
- **Runs:** the new tests against the check at 05a77de: exactly the 5 named subtests fail and the controls pass, as the record says. `review.json`'s retest returns `[]` at 05a77de, as the finding says.
- **Gap:** I deleted the `io` arm (lines 29-30) and the whole suite stayed green. Every `io.open` test case gives the same result under `Path.open` positions (`'a.bin'` contains `b`; `-1` at index 2 counts as an encoding). So the tests fail without the commit, but they do not pin the `io` signature that the fix is about.
- **C2:** the HEAD check run over the 05a77de exporter reports `csvout.py:7` and `notes.py:7` and exits 1. `test_exporter_is_clean` fails, and still fails with only `notes.py` reverted. Confirmed.

**B1 (method `open`).** Holds for `p.open(...)` on an instance. It does not hold for `Path.open(p, ...)` (W2), and the same arm over-reaches to non-`Path` receivers (W1). The 3 `p.open` subtests fail at 05a77de; with `notes.py` reverted, the HEAD check reports `notes.py:7` and exits 1. Confirmed.

**F2 (C3).** Holds: the test now asserts the exit status and the exact output line. With `_reported` forced to return `False`, the old test passes and the new test fails; on the real check it passes. Confirmed.

**F3:** still open as a proposal. Declining it is consistent with the docstring.

### 3. The single-owner claim

The C1 record says `_open_positions` is the only place that decides which calls are opens. It is not: `_reported` lines 47-48 decide the `read_text`/`write_text` case separately, through `ENCODING_POSITION`, before `_open_positions` runs; `_reported` lines 53-55 still decide whether a mode is binary. This split is minor, but the record's "one owner" overstates it.

## Round 2 (reviewed `8b691b3..a13f9a6`)

The reviewer's findings, as given:

I reviewed a13f9a6 (`8b691b3..HEAD`) and ran every probe against copies of both versions. The suite passes at HEAD (12 tests) and the check prints `ok` over `exporter/`, exit 0. None of the problems below show up in `exporter/`, but each one affects how the check reads other code.

### 1. Wrong results

**Introduced by a13f9a6**

- **A1, major: `checks/encoding.py:32` (`_bindings`).** Imports are collected from the whole file with `ast.walk`, ignoring scope and order. So an import inside one function changes how every other function in the file is read, and plain `open` calls elsewhere stop being reported.
  - Input: `def a():\n    from gzip import open\n    return open('x.gz')\ndef b():\n    open('notes.txt', 'w')\n`
  - HEAD: `[]`. At 8b691b3: `[3, 5]`, so line 5 was reported correctly.
  - This silently misses the main thing the check exists to catch.
  - The same cause makes `import json` followed by `def f(json): json.open('w')` return `[]` (8b691b3: `[3]`).
- **A2, minor: `checks/encoding.py:90`.** The new rule that a mode string with a character outside `rwxabt+` means "not an open" also applies to built-in `open` and `io.open`, whose signature is already known. `open('a.txt', 'rU')` gives HEAD `[]`, 8b691b3 `[1]`. On the Python here (3.9.12), `'rU'` is valid: it only raises a DeprecationWarning and opens in text mode with the default encoding. The rule is only needed for the method form.

**Left in place in the class a13f9a6 fixes (F4)**, each giving the same result at HEAD as at 8b691b3:

- **A3, minor: `checks/encoding.py:65`.** A module's `open` is skipped only when the module is a bare name bound by `import X`. Modules reached any other way are still read as `Path.open`, and a variable argument is then taken for an unreadable mode and reported: `from PIL import Image\nImage.open(fp)` → `[2]`; `import PIL.Image\nPIL.Image.open(fp)` → `[2]`; `from compression import gzip\ngzip.open(f, 'wt')` → `[2]`; `import tarfile\ntarfile.TarFile.open(fileobj=f)` → `[2]`; `from tarfile import TarFile\nTarFile.open(name)` → `[2]`.
- **A4, minor: `checks/encoding.py:90`.** The file-name rule works only when the name is a literal containing a non-mode character: `with zipfile.ZipFile(z) as zf: zf.open(member)` → `[3]`; `zf.open('a')` and `zf.open('raw')` → `[1]`. The F4 row lists `ZipFile(z).open('data.csv')` as fixed, but only the literal-name form is.

**Proposals**

- **P1.** `import codecs\ncodecs.open('a.txt', 'w')` was reported at 8b691b3 (`[2]`) and is not at HEAD (`[]`). With no encoding, `codecs.open` calls built-in `open` in text mode, so this is a call the task statement asks to report. It belongs to the open row F7.
- **P2.** `from .io import open` and `from .pathlib import Path` drop the leading dot (`node.level`), so a local `.io` module is read as the standard `io`. Edge case.
- **P3.** Pin the check that skips modules bound by `import` (see section 2).

### 2. C1 rows

| Run | Result |
| --- | --- |
| Tests at 8b691b3 against the check at review-head | 5 subtests fail, as the record says |
| Tests at HEAD against the check at 8b691b3 | 10 subtests fail, the exact ten listed |
| Resolution of `io.open`/`builtins.open` removed | 6 subtests fail, as claimed |
| Import resolution removed | 5 subtests fail |
| Shift for calls through a `pathlib` class removed | 3 subtests fail |
| File-name rule removed | 2 subtests fail |
| Check that skips modules bound by `import` removed | **all tests pass** |

The F4 tests use `gzip.open('a.gz')` and `tarfile.open('a.tar')`, which the file-name rule already filters, so they pass with or without the module check; `import gzip\ngzip.open(fname)` would pin it.

| Row | Holds on all paths? | Named test fails without the fix? |
| --- | --- | --- |
| F1, B1 (check part) | Yes for the docstring's forms; A1 breaks it for plain `open` when a `from X import open` sits elsewhere in the file. | Yes |
| F4 | No: only for modules bound by `import X` and literal file names (A3, A4). | Not for the module half; yes for the file-name half |
| F5 | Yes | Yes |
| F6 | Yes for module-level imports; bindings ignore scope (A1). | Yes |
| F8 | Fixed | Yes |
| F9 | See section 3 | Not a test claim |

C2: the check at HEAD over the exporter at 923bffd reports `csvout.py:7` and `notes.py:7` and exits 1; over HEAD's `exporter/` it prints `ok`, exit 0.

### 3. The one-owner claim

`_reported` at `checks/encoding.py:90` decides that a call is "not an open" from its mode literal, outside `_signature`; `_bindings` at lines 29-41 builds the module set `_signature` relies on (source of A1), and `"os"` hard-coded at line 65 is a second source for that set. The positions come only from `OPEN`/`METHODS` plus the `pathlib` shift at line 68.

## Stop

Round 2 found the decision that round 1's fix (`a13f9a6`) made, how the check tells which attribute `open` is a file open, wrong again. By the skill's rule the class C1 goes to the user; no third round and no final review ran. Commits no round reviewed: none (round 1 reviewed `923bffd`, `e112adb`, `8b691b3`; round 2 reviewed `a13f9a6`).
