# Independent review

## Round 1

Range reviewed: `5eef048..75c66f8` (commits `640fba5`, `b4ff63f`, `75c66f8`), with `review-base..review-head` as context.
Findings as the reviewer gave them:

The three commits fix the ledger's reported inputs, and every test passes at 640fba5, b4ff63f and HEAD. Two things are weaker than the ledger records. First, the commits make the check report some binary opens that it ignored at 5eef048. Second, no test fails if `io.open` is read with the wrong signature, so C1's "Results" overstate what its table proves.

### 1. Wrong results at HEAD

**W1 (minor, C1, introduced by b4ff63f). The check now reports binary opens of modules imported with `from` or with a dotted `import`.** At `checks/encoding.py:31-46`, `_imported_modules` records only the first name of a plain `import`. `_open_signature` then treats every other `X.open` as `pathlib.Path.open`. C1's Change says the `open` of any module the source imports is not read, but these inputs are still read as Path.open:

| Input | HEAD | 5eef048 |
|---|---|---|
| `from PIL import Image` / `Image.open('logo.png')` | `[2]` | `[]` |
| `import PIL.Image` / `PIL.Image.open('logo.png')` | `[2]` | `[]` |
| `from tarfile import TarFile` / `TarFile.open('a.tar')` | `[2]` | `[]` |
| `from pathlib import Path` / `Path.open(p, 'rb')` (unbound call; the mode is read from `p`) | `[2]` | `[]` |

**W2 (minor, C1, introduced). Methods named `open` that open in binary are reported as text opens.** Any method called `open` is read with the Path.open signature, so a binary method is reported.
- `zipfile.ZipFile('a.zip').open('data.csv')`: `[3]` at HEAD, `[]` at 5eef048.

C1's own rule ("a method named `open` ... read with the Path.open signature") allows this. The task statement, which asks only for text-mode opens, does not.

**W3 (minor, C1). Import names are collected for the whole file, ignoring scope.** A parameter that shares a name with an imported module is classified by that module.
- `import io` followed by `def f(io): return io.open("rb")` gives `[3]`, a false report of a binary Path.open.
- `def f(): import gzip as p` followed by `def g(p): p.open('w')` gives `[]`, a missed text open.

At 5eef048 both results were `[]`, so the first is new and the second was already missed.

**W4 (minor, C1, left unfixed). Some spellings of `open` are still missed, and one alias reads the wrong signature.**
- `from io import open as iopen` / `iopen('a.txt', 'w')`: `[]` at both commits. This is `io.open` under another name.
- `import builtins` / `builtins.open('a.txt', 'w')`: `[]` at both commits, because only module `io` is read.
- `from gzip import open` / `open('a.gz')`: `[2]` at both commits. The call is read with the built-in signature, but gzip opens in binary by default.

#### Proposals
- **P1.** Resolve `from X import Y [as Z]` and dotted imports in `_imported_modules`, so that `Image.open` and `PIL.Image.open` count as module calls. This fixes W1.
- **P2.** Decide whether a method `open` that is not Path's (such as `ZipFile.open`) should be reported. If not, read only receivers that are known to be paths. Otherwise, write the false positive into C1's rule as an accepted cost.
- **P3.** Add `builtins.open` and `from io import open as x` to the spellings read as built-in `open`.
- **P4.** Add a table row that pins `io.open`'s signature (see C1 below). Note that the `io.open in binary mode` row passes under either signature only because the filename `'a.bin'` happens to contain a `b`.

### 2. The classes

**C1 holds only for the tested spellings, and its signature claim is unproven.**
- The new table run against the 5eef048 check fails exactly 5 rows: io.open in text mode, io imported under another name, and method open with no mode, in text mode, and with a non-literal mode. They all pass at HEAD, as recorded.
- Two mutants back up the method side. Reading method `open` with the built-in signature fails 2 table rows plus `test_exporter_is_clean`.
- The built-in side is not backed up. Reading `io.open` with the method signature (`OPEN_METHOD` in `_open_signature`) still passes every test. So does setting `OPEN_FUNCTION = (0, 2)` for `open` and `io.open` together.
- Two inputs would tell the signatures apart: `import io\nio.open('a.txt', 'w', 1)` (HEAD gives `[2]`) and `io.open('data.txt', 'rb')` (HEAD gives `[]`). Neither is in the table.
- The rule also fails on the paths in W1–W4.

**C2 holds and its test does its job.**
- With `_reported` returning False, the old test passes and the new one fails, as recorded.
- The other tests of the check either assert exact lines from `check_source` or are about calls that should not be reported.

**C4 holds for every call in `exporter/`.**
- The 5eef048 check on the 5eef048 exporter prints `ok` and exits 0.
- The HEAD check on the 5eef048 exporter reports `csvout.py:7` and `notes.py:7` and exits 1.
- The HEAD check on the HEAD exporter prints `ok` and exits 0.
- The other opens in the exporter are already fine: `assets.py` uses `rb`/`wb`, and `report.py` and `readme.py` pass `encoding="utf-8"`. So `test_exporter_is_clean` covers all of `exporter/`, but only through the check, which still has the gaps in W4. None of those spellings occurs in the exporter.

### 3. Where the "one owner" claim does not quite hold

C1 names `_reported` as the one owner, but the decision is split across three places, all in `checks/encoding.py`:
- **`check_source`** builds the module map once for the whole file through `_imported_modules`, which is where the scope problem in W3 comes from.
- **`_open_signature`** decides what kind of call it is.
- **The `read_text`/`write_text` branch** in `_reported` decides by method name alone and never looks at the module map. So the "an imported module's attribute is not read" rule applies to `open` but not to `read_text` or `write_text`.

The module docstring and `README.md` restate the rule but don't make the decision. No other code decides it.

## Round 2

Range reviewed: `75c66f8..2bdd0a6` (commit `2bdd0a6`), with `5eef048..75c66f8` and the request as context.
Findings as the reviewer gave them:

I found five wrong results in class C1 at HEAD: three introduced by 2bdd0a6 and two carried over from 5eef048. The repo is unmodified. All probes ran on copies of HEAD, 75c66f8 and 5eef048 in `/private/tmp/claude-501/-private-var-folders-hq-dhvxggnd1gv0fpmt8lg8xzkc0000gn-T-run-skill-case-e1xga8c3-session/ba574749-29e6-4175-9a4b-db6983466399/scratchpad/review2`, using `probe.py`, `rows.py` and mutant copies there. The suite passes at HEAD (8 tests).

### 1. Wrong results in class C1

**R1 (minor, but it brings back B3's false positive, so major is arguable). `checks/encoding.py:81`. Introduced by 2bdd0a6.**
- **Cause:** when a scope binds a name more than once with different values, `values.pop() if len(values) == 1 else LOCAL` makes it a local value. An import that also has another binding then has its attribute read with the Path.open signature, against the rule "reads no attribute of a name an import binds".
- **Common case:** `try: from PIL import Image` / `except ImportError: Image = None` / `Image.open('logo.png')`. HEAD reports `[5]`, 75c66f8 reports `[5]`, 5eef048 reports `[]`. This is B3's input in the usual optional-dependency form, and it still fails.
- **`builtins` imported in a try/except** (`import builtins` / `import __builtin__ as builtins`):
  - `builtins.open('a.txt', 'rb')`: HEAD `[5]` (false positive), 75c66f8 `[]`, 5eef048 `[]`.
  - `builtins.open('a.txt', 'w', 1)`: HEAD `[]` (missed), and also `[]` at both older commits.
- **`io.open` with a `codecs.open` fallback:** `try: from io import open` / `except ImportError: from codecs import open` / `open('a.txt', 'w')`. HEAD `[]` (missed), 75c66f8 `[5]`, 5eef048 `[5]`.
- **`del`:** `import io; io.open('a.txt', 'w', 1); del io`. HEAD `[]`, 75c66f8 `[2]`, 5eef048 `[]`. This one is unlikely in practice.

**R2 (minor). `checks/encoding.py:55-56, 80`. Introduced by 2bdd0a6.**
- **Cause:** a name declared `global` is dropped from the function's bindings. The module scope never sees the import inside the function, because the module-level walk stops at nested scopes.
- **Input:** `def f():` / `global io` / `import io` / `io.open('a.txt', 'w', 1)` (the lazy-import pattern). HEAD `[]`, 75c66f8 `[4]`, 5eef048 `[]`.

**R3 (minor, unlikely in real code). `checks/encoding.py:129-135`. Introduced by 2bdd0a6.**
- **Cause:** `visit` pushes the inner scope before visiting the children that Python evaluates in the enclosing scope: default values, decorators, and a comprehension's first iterable. It also never binds a walrus target from a comprehension in the enclosing scope.
- **Class-body comprehension:** `class C:` / `import io as stdio` / `lines = [l for l in stdio.open('a.txt', 'r', 1)]`. HEAD `[]`, 75c66f8 `[3]`, 5eef048 `[]`.
- **Default value:** `import io` / `def f(io=io, fh=io.open('a.txt', 'w', 1)):`. HEAD `[]`, 75c66f8 `[2]`, 5eef048 `[]`.
- **Walrus:** `[(io := x) for x in xs]` then `io.open('w', 1)` inside a function. HEAD `[4]` (false positive), 75c66f8 `[4]`, 5eef048 `[]`.

**R4 (minor). `checks/encoding.py:127` and `:119`. Present since 5eef048.**
- **Cause:** an explicit `encoding=None` counts as an encoding.
- **Inputs:** `open('a.txt', 'w', encoding=None)` and `p.read_text(encoding=None)`. Both return `[]` at HEAD, 75c66f8 and 5eef048.

**R5 (minor; a gap between the rule and the task). `checks/encoding.py:116`. Introduced by 2bdd0a6.**
- **Cause:** the C1 rule excludes every attribute of an imported name, so an unbound method open on an imported class is no longer read.
- **Input:** `import pathlib` / `pathlib.Path.open(p, 'w')`. HEAD `[]`, 75c66f8 `[2]`, 5eef048 `[]`.
- This is a text-mode open without an encoding under the task statement. The rule's wording allows it, so it is a defect in the rule text rather than in the code.

#### Proposals
- Count a name as imported when any of its bindings is an import (fixes R1). When all its import paths are built-in open, read it as the built-in. When the paths disagree, report it conservatively, or ask the user which.
- Record `global` imports and assignments in the module bindings (fixes R2).
- Resolve defaults, decorators and the first comprehension iterable in the enclosing scope (fixes R3).
- Treat a literal `encoding=None` as no encoding (fixes R4).
- `from gzip import *` / `open('a.gz')` is reported at all three revisions. Unbound `open` is taken to be the built-in even after a star import; consider skipping or flagging that.
- An alias by assignment is missed: `opener = io.open; opener('a.txt', 'w')` returns `[]` at all three revisions.
- Calls with `**kwargs` are always reported, whatever the dict holds.
- `os.fdopen` is not covered by the rule. These last two are rule-scope questions.

### 2. Fixed C1 rows: do they hold beyond the tested inputs, and do the tests fail without the fix?

I ran the table from HEAD's tests against the older checks.
- **Against 75c66f8: 8 rows fail.** They are: io.open imported under another name, builtins.open, `from gzip import open`, a function's own variable named open, `from PIL import Image`, a dotted import, a parameter named like an imported module, and a parameter named like a module another function imports.
- **Against 5eef048: 11 rows fail.** Both counts match the ledger.
- **Mutants:** `OPEN_FUNCTION=(0,2)` fails 3 rows, the built-in read with `OPEN_METHOD` fails 3, and the method read with `(1,3)` fails 3. These match the ledger's claim.

Per row:
- **B6:** holds on the paths in its reach, apart from R1's fallback-import form.
- **B7:** holds. Each signature is pinned by rows that fail under the mutants.
- **B3:** holds only where the import is the name's single binding. The optional-import idiom (R1) still fails, so it holds on the tested inputs, not on every path in reach.
- **B5:** holds on the tested inputs only. Its stated cause, collecting bindings over the whole file, is not pinned by any test: a mutant that walks into nested scopes passes the whole suite. An input that would catch it is `def load():\n    import gzip as p\np.open("w")\n` (HEAD returns `[3]`).

Other resolution paths no test pins. With each of these mutated, the full suite still passes:
- class scopes hidden from nested functions (the input `class C: open = None; def f(self): open('a.txt')` would catch it; HEAD returns `[4]`)
- `global`/`nonlocal` handling
- the except-handler binding
- the nested def/class name binding
- comprehension-target binding
- lambda-argument binding
- the multi-binding collapse

So the named test proves the signature split and the listed spellings, not the scope model.

### 3. Places deciding the property outside the claimed owner

None outside `checks/encoding.py`. A grep of `tests/test_exporter.py` and `checks/__init__.py` finds nothing. Inside the file, the decision about what a name is (import or local value) is made in `_scope_bindings` (line 81), and the decision about which scope a call belongs to is made in `visit` (lines 129-135), not in `_reported`. The ledger counts both as "the resolution it calls", but R1 and R3 are in exactly those two places.

## Stop

Round 2 found the decision that the second C1 fix made (how a name in the call's scope is resolved) wrong again, on R1, R2, R3, and R5. By the address-review rule, the run stops here: no further fixes, and class C1 goes to the user.
