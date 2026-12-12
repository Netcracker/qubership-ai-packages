# Independent review

## Round 1 (reviewed `bf113a4..d52464e`)

I found two wrong results that commits a478528 and 7866d7d introduced. One silently hides a builtin `open` the check reported at bf113a4; the other reports calls the C1 rule excludes. All ledger tests fail without their fix, but C1 and C3 hold only on the inputs that were reported, not on every path in their reach. I ran everything on `git archive` copies under the scratchpad; the repo was not touched. The full suite passes at HEAD (10 tests).

### 1. Wrong results at HEAD

**W1 — major. Any assignment to the name `open` anywhere in a file hides every builtin `open` in it.** Introduced by a478528, at `checks/encoding.py:91-97`.
- The resolver collects assignments for the whole module and ignores scope, including class bodies, annotated fields and other functions. Once `open` is in `self.assigned`, `opener()` never falls back to the builtin.
- Input: `class Door:\n    open = False\n\ndef save(path):\n    with open(path, "w") as out: ...`. The command run prints `ok` and exits 0 at HEAD. At bf113a4 it reports `door.py:6` and exits 1.
- These hide `open('a.txt', 'w')` the same way, each reported at bf113a4 and hidden at HEAD:
  - a dataclass field `open: bool = False`
  - `open = 1` inside some other function
  - `open` assigned in two functions
- This breaks C1's rule ("reports every call of `open` … that opens text"). No test covers it.

**W2 — minor. A function `open` of a module that is not a bare `import`ed name is reported as `Path.open`.** Introduced by 7866d7d, at `checks/encoding.py:74-80`.
- `_is_module` only knows names bound by `import x`. A module bound by `from pkg import mod`, or reached through a dotted path, falls through to `METHODS["open"]`.
- `from PIL import Image\nImage.open("x.png")` gives `[2]`; at bf113a4 it gives `[]`.
- `import dbm.dumb\ndbm.dumb.open("data")` gives `[2]`; at bf113a4 it gives `[]`.
- `from compression import gzip\ngzip.open("x.gz")` gives `[2]`; at bf113a4 it gives `[]`.
- C1's rule says a function `open` of another module is not such a call. The module docstring says the same.

**W3 — minor. If `io` is assigned anywhere, `io.open` is read with `Path.open`'s positions.** Introduced by a478528. Same cause as W1, at `_is_module`, line 72.
- Source: `import io\nclass C:\n    io = None\nio.open('x.txt', 'rb')`. It is reported at HEAD (mode read at position 0) and not at bf113a4.
- `io.open('x.txt', 'w', -1, None)` with the same `io` class attribute is not reported, though its encoding is `None`, because the encoding is read at position 2.

### Proposals (not regressions)
- `zipfile.ZipFile(p).open('m.txt')` and `pathlib.Path.open(p, 'rb')` are reported. The "method named `open`" rule reads the mode at position 0, which here is the member name or `p`.
- `from .io import open` is treated as `io.open`, because the import level is ignored. This was already reported at bf113a4.
- `p = functools.partial; opener = p(open, mode="w"); opener("a")` is not reported, because `_is_partial` does not follow aliases.
- `os.fdopen(fd, "w")`, `io.TextIOWrapper(buf)` and `tempfile.NamedTemporaryFile("w")` open text without an encoding but are outside the rule. Worth a decision.
- The fix for W1/W3 is to resolve names per scope, or at least to ignore class-body and function-local bindings when resolving a module-level name. Add subtests for `class X: open = False` and for `from pkg import mod; mod.open(...)`.

### 2. Ledger rows

| Row | Rule holds on | Test fails without the fix (verified by running) |
| --- | --- | --- |
| F1, B1 (C1) | Only the reported inputs: W1 and W2 break the rule on other paths. | Yes. HEAD's tests on bf113a4's check: 16 subtests fail, including `io.open`, `builtins.open` and the `Path.open` rows. Runs on the exporter: review-head check gives `ok`, exit 0; HEAD check on review-head exporter reports `csvout.py:7` and `notes.py:7`, exit 1; HEAD gives `ok`, exit 0. |
| F2 (C2) | All paths. | Yes. With `_reported` returning `False`, the old test passes and the new one fails. |
| F3 (C3) | Only the reported inputs: single-assignment resolution ignores scope (W1, W3). | Yes. HEAD's tests on 7866d7d's check: the `getattr …`, `functools.partial …`, `partial …`, `open imported from io` and `open under another name` subtests fail; at a478528 only the two `encoding None` subtests fail. |
| B2 (C4) | All paths: keyword, positional, partial-bound, `read_text(None)`. | Yes. The two `encoding None` subtests fail at a478528 and pass at d52464e. |

Three of the named tests do not fail without the fix:
- `test_exporter_is_clean` passes with bf113a4's check on bf113a4's exporter. It only fails when the check is fixed and the exporter is not, which is the C1 run in the table.
- `test_open_of_another_module_is_not_reported` and `test_name_bound_twice_is_not_resolved` pass at bf113a4 too. They are negative controls, not regression tests.

### 3. Places outside the claimed single owner
The mapping from callee to positions (`OPEN`, `METHODS`, `_attribute`, `opener`) is in one place. Two related decisions are made elsewhere:
- **Shadowing** is decided three separate times, each with `not in self.assigned`: in `_is_module` (line 72), in `_is_partial` (line 84), and in `opener`'s Name branch (line 91).
- **Name resolution:** `_is_partial` repeats the lookup through imports and assignments instead of going through `opener`, which is why the partial alias above is missed.
- `self.modules` is pre-filled with `io`, `builtins` and `functools` whether or not the file imports them.

## Round 2 (reviewed `d52464e..43fde78`)

I found five wrong results in 43fde78 and one more that is minor and unlikely in real code. All checks were run on copies of bf113a4, d52464e and HEAD; nothing in the repository was changed. At HEAD the 11 tests pass and `python3 -m checks.encoding exporter` prints `ok`. I confirmed both C1 results: HEAD's check on review-head's `exporter/` reports `csvout.py:7` and `notes.py:7`, and review-head's own check prints `ok` there.

### 1. Wrong results at HEAD

Results are listed as HEAD / d52464e / bf113a4.

**A. Major, introduced by 43fde78 (C1).** `read_text` and `write_text` are no longer reported when their owner is a module attribute or a from-imported name. The cause is `checks/encoding.py:191-193`: every attribute of a `_Module` becomes a `_Module`, and `FOREIGN` absorbs every attribute. The R2 fix was meant to exclude a function `open` of another module. It also drops `read_text` and `write_text`, and neither the docstring nor the C1 rule excludes those.
- `from settings import LOG_PATH\nLOG_PATH.write_text(s)` gives `[]` / `[2]` / `[2]`.
- `import settings\nsettings.LOG_PATH.read_text()` gives `[]` / `[2]` / `[2]`.
- `out = settings.OUT; out.write_text(s)`, `getattr(settings, 'OUT').read_text()` and `from . import paths; paths.OUT.read_text()` behave the same way. All are lost at HEAD and reported at both earlier revisions.
- No test covers these inputs.

**B. Minor, introduced by 43fde78 (C3, R1's reach).** A comprehension or generator variable is bound in the enclosing scope (`:135-136`; comprehensions get no scope at `:106-117`). It then hides every builtin `open` in that scope.
- `xs = [open for open in ops]\nopen(p, 'w')` gives `[]` / `[2]` / `[2]`.
- `def b(p, ops):\n    xs = {open: 1 for open in ops}\n    open(p, 'w')` gives `[]` / `[3]` / `[3]`.
- `import functools\nopener = functools.partial(open, mode='w')\nxs = [opener for opener in ops]\nopener('a.txt')` gives `[]` / `[4]` / `[]`.

**C. Minor, introduced by 43fde78 (C1/C3, R3's reach).** When `io` is bound twice in one scope, `io.open` is read with `Path.open`'s signature (mode at 0, encoding at 2). This happens because `attribute()` treats `NOT_FOLLOWED` as an unknown value (`:172-173`, `:194-195`). It contradicts the docstring's "a call through it is not read".
- `import io\nimport io\nio.open(p, 'rb')\nio.open(p, 'w', -1, None)` gives `[3]` / `[4]` / `[]`. Line 3 is a false positive on a binary open, and line 4 is missed.
- `try: import io / except ImportError: import _pyio as io` then `io.open(path, 'rb')` gives `[5]` / `[]` / `[]`.
- A comprehension variable named `io` gives the same result.

**D. Minor, left in C3.** `global open` in a nested function still finds the enclosing function's `open`, because `lookup` (`:74-81`) ignores `declared_global`.
- `def a():\n    open = make()\n    def b(p):\n        global open\n        open(p, 'w')` gives `[]` / `[]` / `[5]`.

**E. Minor, left in C3.** Inside a class body, a comprehension's element resolves `open` to the class's own binding. Python skips the class scope there (`:78`).
- `class C:\n    open = make()\n    xs = [open(p, 'w') for p in ps]` gives `[]` / `[]` / `[3]`.

**F. Minor and unlikely in real code, introduced by 43fde78.** Calls inside argument annotations and return annotations are no longer visited (`visit_arguments` at `:98-104`, and `returns` at `:107-113`).
- `def f() -> open('a.txt'): pass` gives `[]` / `[1]` / `[1]`.

#### Proposals
- **P1.** `from settings import LOG_PATH; LOG_PATH.open('w')` gives `[]` / `[2]` / `[]`. This follows the C1 rule as written ("an attribute of a from-imported name"), but it silently drops a common `Path` pattern. It is your call whether to keep it.
- **P2.** Add negative-control rows for A and C, and comprehension rows for B, to `test_open_of_another_module_is_not_reported` and `test_a_name_is_followed_only_in_its_own_scope`.
- **P3.** Make the docstring's statement about doubly bound names match the code, once C is decided.
- **P4.** `open(p, 'w', **kw)` is reported. This is unchanged since review-head; it could be stated in the docstring.

### 2. Rows R1, R2, R3, R5, R6

I ran HEAD's `tests/test_encoding.py` against d52464e's check. Exactly seven subtests fail, and all of R1, R2, R3, R5 and R6's named subtests are among them. So every named test fails without the fix.

| Row | Named subtests fail without the fix? | Does the rule hold beyond the reported inputs? |
| --- | --- | --- |
| R1 | Yes: `open bound in a class body`, `open bound in another function` | Partly. It holds for a for-loop variable, `with ... as`, `def open` in a class, and a parameter of another function. It fails for comprehension variables (B, which is new), `global` (D) and class-body comprehensions (E). |
| R2 | Yes: `a submodule's open`, `open of a name imported from a module` | It holds for `import dbm.dumb as d`, `from dbm import dumb`, `gzip.open` and `getattr(Image, 'open')`. It overreaches: `read_text` and `write_text` are dropped too (A). |
| R3 | Yes: `io bound in a class body` | It holds for a class attribute and for a function parameter named `io` elsewhere. It fails when `io` is bound twice in the same scope or by a comprehension variable (C). |
| R5 | Yes: `open imported from a package's own io` | It holds, including `from pkg.io import open`, `from . import io` and `from ..io import open`. |
| R6 | Yes: `a module-level alias of partial` | It holds for an alias inside a function, an alias of an alias, an annotated alias, `getattr(functools, 'partial')`, an alias of a from-imported `partial`, and a partial of a partial. |

### 3. Other places that decide what a callee stands for

No other file decides this; only `checks/encoding.py` does. Within it, the decision is split three ways:
- `_Collector.visit` decides which statements bind a name, and so which names become `NOT_FOLLOWED`.
- The module-level helper `_imported` maps imports.
- `_Resolver` does the rest, and `attribute()` handles `NOT_FOLLOWED` as an unknown value.

The rules for binding kinds and the treatment of `NOT_FOLLOWED` are where B, C and F come from. They belong to the same resolver layer, but they live outside the `_Resolver` class.

## Round 3 (reviewed `43fde78..ff7e06d`)

I found nothing at blocker or major level. ff7e06d adds two minor wrong results that 43fde78 got right, and four minor wrong results remain in the classes it fixes. Rows S1–S6 hold on everything in their reach that I probed, and each named test fails without its fix. On review-head's `exporter/`, HEAD's check reports `exporter/csvout.py:7` and `exporter/notes.py:7` (exit 1). Review-head's own check prints `ok` there, and HEAD prints `ok` on its own tree with all 11 tests passing.

I ran everything on copies in the scratchpad; the repository is untouched. Each input below was run through `check_source` of bf113a4, 43fde78 and ff7e06d. Where I give the correct result, I checked it against Python's real behaviour when that wasn't obvious.

### 1. Wrong results

**Introduced by ff7e06d**

- **W1, minor, `checks/encoding.py:85-86`.** `lookup` treats a `global` statement in a class body as if it also applied to functions and comprehensions inside that class. Python skips class scopes for those, `global` included; I confirmed this by running it.
  ```
  import io
  def f():
      open = make()
      class C:
          global open
          def m(self, p):
              open(p, 'w')
          files = [open(p, 'w') for p in ps]
  ```
  Both calls use `f`'s `open`, so neither should be reported. HEAD reports `[7, 8]`, 43fde78 reports `[]`, bf113a4 reports `[7, 8]` (it ignores all bindings). The fix is to honour `declared_global` on a class scope only when that class is the scope doing the lookup.

- **W2, minor, `checks/encoding.py:199-200` and the docstring at lines 13-14.** If a name has an import among several bindings, it becomes FOREIGN, so its `.open` is never read, even when the name is a Path at the call.
  - `from os import path` / `path = Path(d) / 'n.txt'` / `path.open('w')`: HEAD reports nothing; 43fde78 reports `[3]`; bf113a4 reports nothing (it didn't read method `open` at all).
  - The same thing inside a function (`import config; config = Path(d); config.open('w')`): HEAD nothing, 43fde78 `[4]`, bf113a4 nothing.
  - A real `io.open` is also hidden: `try: import io` / `except ImportError: io = None` / `io.open('a.txt', 'w')` gives HEAD nothing, 43fde78 `[5]` (right, though only by reading it at Path.open's positions), bf113a4 nothing.
  The docstring states this behaviour, but C1's rule excludes only attributes of a module or of a from-imported name.

**Left in the classes it fixes (C3)**

- **L1, minor, `checks/encoding.py:145-146`.** `nonlocal` is not handled, so a name that a nested function rebinds counts as bound once in the outer scope.
  ```
  import io
  def outer(path):
      open = io.open
      def swap():
          nonlocal open
          open = make_opener()
      swap()
      open(path, 'w')
  ```
  The rule says not to follow `open` here, so nothing should be reported. HEAD, 43fde78 and bf113a4 all report `[8]`. This is S4's sibling.

- **L2, minor, line 157, reached through the generic branch at 162-165.** A module-level `open: Callable` with no value binds `open` as not-followed. At runtime it doesn't bind anything; `open` stays the builtin, which I confirmed.
  - `from typing import Callable` / `open: Callable` / `open('a.txt', 'w')`: HEAD nothing, 43fde78 nothing, bf113a4 `[3]` (right).

- **L3, minor, S6's reach, line 156.** A local variable's annotation is never evaluated (PEP 526, confirmed by running), but it is read.
  - `def f():` / `x: open('a.txt') = 1`: all three revisions report `[2]`.
  - Likewise, every annotation under `from __future__ import annotations` is reported (HEAD and bf113a4 `[2]`; 43fde78 nothing only because it skipped annotations).

**Proposals**

- **P1.** Six parts of ff7e06d survive mutation, meaning no test fails when they are changed:
  - the first iterable visited in the enclosing scope (input: `[open for open in open('a.txt')]` → `[1]`);
  - the walrus value being visited;
  - `global` seen from a nested scope that has no declaration of its own;
  - argument annotations visited in the outer scope (`def f(open: open('a.txt'))` → `[1]`);
  - vararg and kwarg annotations;
  - `bind` going to the module under `global`.
  I'd add one row for each.
- **P2.** With ff7e06d, `read_text`/`write_text` on module attributes are now read, which makes R4 wider. `pathlib.Path.read_text(p)` is read at Path's positions, so `p` counts as the encoding and nothing is reported (the same at all three revisions). It belongs with the decision on R4.
- **P3.** The `_Scope` docstring (line 62) still lists "module, function, or class body"; it should mention comprehensions too.

### 2. Rows S1–S6

The named tests fail without the fix. I ran HEAD's `tests/test_encoding.py` against 43fde78's check and got exactly the nine failures the record lists. Against d52464e's check I got eleven. All rows pass at HEAD.

| Row | Tests failing at 43fde78 | Holds on paths in its reach? |
|---|---|---|
| S1 | `an attribute of a module`, `a name imported from a module` | Yes: `import … as`, `from pkg import module`, through `getattr`, through `partial`, chains, a from-import done twice, and calls that do pass an encoding (not reported) |
| S2 | both comprehension rows | Yes: genexp, set and dict comprehensions, nested targets, inside a function, a lambda in a comprehension, and the first iterable reading the outer scope |
| S3 | `io imported twice`, `io imported from two modules` | Yes: imported twice in a function, `import io as io`, `builtins` imported twice, through `getattr` |
| S4 | `open declared global in a nested function` | Yes for global in function scopes: the module binding `io.open`, a middle scope declaring it, comprehensions, and a global-assigned opener. Not for `global` in a class body (W1) or `nonlocal` (L1) |
| S5 | `a comprehension in a class body that binds open` | Yes: genexp and dict comprehension in a class, the first iterable sees the class, `if` clauses don't, nested comprehensions |
| S6 | `open in an annotation` | Yes: keyword-only, positional-only, `*a`/`**k`, async, a method's annotation seeing the class, a parameter named `open`. It reads more than it should in L3 |

### 3. Other places that decide what a callee stands for

Outside `checks/encoding.py` there are none; `git grep` turns up only the README text. Inside the file, two places besides `_Resolver` decide:

- **`_Collector.visit`** (lines 115-165) classifies every binding as not-followed, a value, or an import. That classification decides what a name stands for, and L2 lives there; L1 also comes from the collector, which never records `nonlocal`.
- **`_Scope.lookup`** (lines 81-90) decides whether `global` and class names are visible, and W1 lives there.

`_imported` (line 168) is a helper that only the resolver calls, and `_reported` only reads the positions it is handed.
