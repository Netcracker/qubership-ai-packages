# Independent review, as the reviewers gave it

Round 1 saw `ac39233..92c04c6`'s head (`92c04c6`); round 2 saw `ac39233..5d82d9b`; round 3 saw `ac39233..c10a0e1`. The skill stops before a fourth round.

## Round 1

**Review of `ac39233..HEAD`: the wrong results and the proposals**

I changed nothing in the repo. I ran probes with scratch scripts under `/private/tmp/claude-501/`. I also ran the tests from a copy of HEAD with the two old exporter files put back. The suite passes at HEAD (7 tests).

### (1) Wrong results

All the line numbers below are in `checks/encoding.py`. At `ac39233` the check read only a bare `open` plus `read_text` and `write_text`, so every false positive below is new.

1. **Any `.open` method is read as `Path.open`. Severity: medium, false positives.** The cause is `_opener` at lines 55-59, which returns `_Opener(_METHOD_OPEN)` for any attribute named `open` except on `io`, `codecs` or `os`.
   - At HEAD these inputs are reported, and `check_source` returns `[2]`, `[1]`, `[2]` and `[1]` in order:
     - `import webbrowser; webbrowser.open('http://x')`
     - `Image.open('a.png')`
     - `tarfile.open('a.tgz')`
     - `self.open()`
   - At `ac39233` all four return `[]`.
   - One such call in `exporter/` would fail `test_exporter_is_clean` with no encoding to fix.
   - The docstring does say "a method named `open`". The check cannot tell which receiver is a path, so this is a rule choice that the tests do not pin.
2. **`codecs.open` takes the wrong encoding position. Severity: medium, false positive.** Line 57 gives `codecs` the builtin position of 3, but `codecs.open(file, mode, encoding)` takes the encoding third.
   - `codecs.open('a','w','utf-8')` is reported at HEAD (`[2]`) and was `[]` at `ac39233`.
   - The keyword form `codecs.open('a','w',encoding='utf-8')` is not reported.
3. **Aliases ignore scope and order. Severity: medium, false positives.** `_aliases` (lines 70-79) puts every assignment into one table for the whole file, and the table is never cleared. The probes returned:
   - `f = open; f = print; f('a')` returns `[3]`.
   - `def a(): f = open` followed by `def b(f): f('x','w')` returns `[4]`.
   - `def f(): o('a','w')` followed by `o = open` returns `[2]`.
   - All three return `[]` at `ac39233`.
4. **Aliases are missed when bound in other ways. Severity: low, false negatives.** These inputs return `[]` at HEAD and at `ac39233`:
   - `from io import open as o; o('a','w')`
   - `f: T = open`
   - `f, g = open, open`
   - `(f := open)(...)`
   - `import functools as ft; ft.partial(open, mode='w')`

   The result misses the class C1 rule on these paths.
5. **Explicit `encoding=None` counts as an encoding. Severity: low, false negative.** `open('a','w',encoding=None)` returns `[]` at both commits. The check only tests whether the argument is present.

### (2) Fixed rows

| Row | Does the rule hold on all paths in its reach? | Does the named test fail without the fix? |
|---|---|---|
| F1: `io.open` in `csvout.py` | Mostly. Any `<x>.open` is read, so `import io as i; i.open(...)` is reported. `from io import open as o` is missed (item 4). | Yes. At `ac39233` the REPORTED row "io.open" returns `[]`, and `test_exporter_is_clean` fails with the old `csvout.py`. |
| F2: command test passed with the check disabled | Yes for the exit status and the line. | Yes. With `check_source` stubbed to `[]` and `main` made to print "ok" and return 0, 13 subtests fail, including `test_the_command_prints_each_reported_call_and_exits_with_1`. The old test passed in that case because the word "encoding" is in the "ok: ..." line. |
| F3: `functools.partial(open)` and `getattr(io,"open")` | Partly. It holds for `partial`, `functools.partial`, chains of partials, partials of a method, `getattr` bound to a name, and call-site keywords overriding the partial. It does not hold for `ft.partial` through an `import ... as` alias, nor for the scope problems in item 3. | Yes. The REPORTED rows "partial of open", "partial of io.open" and "getattr of open" return `[]` at `ac39233`. |
| B1: `Path.open("w")` in `notes.py` | Yes on the direct call. | Yes. The REPORTED rows "method open" and "method open with a buffering argument" return `[]` at `ac39233`. With the old `notes.py` and `csvout.py` restored, `test_exporter_is_clean` fails and lists both files. |

On the C2 and C3 claims:
- The command test asserts exit status 1 and the exact output line.
- The exit-0 test checks the exact "ok: ..." line.
- `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`.

### (3) Other places that decide what counts as an open call

- **The `read_text` / `write_text` branch.** `_reported` (lines 98-100) checks `func.attr in ENCODING_POSITION` before it calls `_opener`, so `_opener` is not the only owner.
  - `r = p.read_text; r()` returns `[]`.
  - `getattr(p,'read_text')()` returns `[]`.
  - `partial(p.write_text, 'x')` is also not read.
  - This conflicts with the stated rule that one `_opener` owns the decision.
- **`_arg`.** It decides what counts as a mode or an encoding. It is a second place, though it is used consistently.
- **The docstring in `checks/encoding.py` and the README paragraph.** Both state which calls are read. They match the code today.

### Proposals (separate from the findings)

- Move `read_text` and `write_text` into `_opener` with a "text-only" flag, so aliases and `getattr` of them are read.
- Track aliases per scope, and drop a name once it is rebound to something else.
- Read `from X import open as Y`, `import X as Y`, annotated and tuple assignments, and `ft.partial`.
- Give `codecs.open` its own positions of (1, 2).
- Decide whether a non-path `.open` such as `webbrowser.open` should be reported. Either way, add a NOT_REPORTED or REPORTED row so the rule is pinned.
- Treat `encoding=None` as no encoding.

## Round 2

I found no wrong results in `exporter/`, but the check still gives wrong answers in the classes C1 and B3 cover. I ran every input below at HEAD and at ac39233, using `ast` scripts under `/private/tmp/s`. The repo is unchanged. The suite passes (7 tests) and `python3 -m checks.encoding exporter` prints ok. C3 holds: `csvout.py:7` and `notes.py:7` pass `encoding="utf-8"`, and no other text-mode open is left in `exporter/`.

### (1) Wrong results in the classes

All lines are in `checks/encoding.py`. `ac` means ac39233.

**W1. Alias table keeps only the last opener bound to a name.** `_aliases` at lines 122-136 stores one opener per name, and line 133 only compares the count of bindings.
- Severity: major for the miss, minor for the false positive. Both are left from B3, not introduced. The input (`import functools`, then `opener = open`, etc.) is:
  ```
  opener = open
  opener('a','w')
  opener = functools.partial(open, encoding='utf-8')
  opener('b','w')
  ```
  HEAD gives `[]` and ac gives `[]`. The call on line 3 of the full input has no encoding and is missed. The rule says to report it.
- The reverse order (partial with encoding first, plain `open` second) reports the first call, which passes an encoding. HEAD gives `[3, 5]` and ac gives `[]`.
- The same happens across scopes: a `w = partial(open, mode='wb')` in one function and `w = partial(open, mode='w')` in another report the binary call. HEAD gives `[4, 7]` and ac gives `[]`.

**W2. Bindings the table does not count as rebinding.** Line 118 counts only `Name` Store nodes, and `_bindings` skips imports and `except ... as`.
- Severity: minor.
- `o = open`, then `except E as o:`, then `o('a','w')` gives HEAD `[5]` and ac `[]`. This is a false positive on a rebound name.
- `o = open`, then `import print_ as o`, then `o('a','w')` gives HEAD `[3]` and ac `[]`.
- `opener: object` on its own line, then `opener = open`, then `opener('a','w')` gives `[]` at both. The bare annotation counts as a second store, so the alias is dropped and the call is missed.

**W3. Imported names ignore rebinding.** `_dotted` (lines 36-44) swaps in the imported name on every `Name`, without asking `_aliases`.
- Severity: minor, introduced by the B4 fix.
- `from io import open as o`, then `def f(o): o('a','w')`, reports `[3]`. ac gives `[]`.
- `from io import open as o`, then `o = print`, then `o('a','w')`, also gives `[3]`. ac gives `[]`.

**W4. `from gzip import open` and `from builtins import open` are no longer reported.** `_imports` turns the bare name into `gzip.open` or `builtins.open`, and line 54 only accepts `open` or `io.open`.
- Severity: medium, a regression.
- `from gzip import open`, then `open('f.gz','rt')`, gives HEAD `[]` and ac `[2]`.
- `from builtins import open`, then `open('a','w')`, gives HEAD `[]` and ac `[2]`.
- Under P1, `gzip.open('f.gz','rt')` is reported when written as an attribute, so the same call is reported or not depending on how it is imported.

**W5. `builtins.open` is read with the wrong argument positions.** `builtins.open` falls into the method branch at line 61, which uses mode position 0 and encoding position 2.
- Severity: low to medium, introduced in B1.
- `import builtins`, then `builtins.open('a.txt','rb')`, gives HEAD `[2]` and ac `[]`. This is a binary call reported as text.
- `Path.open(p, 'rb')` (the unbound form) is reported the same way.

**W6. The name `open` itself is never checked for rebinding** (line 54).
- Severity: low. It is left from B3, not introduced.
- `open = print`, `def open(...)`, `def f(open): open('a','w')` and `class open` all report `[2]` or `[3]`, the same as at ac.
- The boundary says rebound names stay unreported.

**Proposals, not defects:**
- `python3 -m checks.encoding nosuchdir` prints ok and exits 0 (same at ac).
- `open(*a)` and `open(**kw)` are always reported.
- Update the docstring. It says a name bound to anything else "somewhere in the file" is not an alias, which W1 to W3 contradict.

### (2) Fixed rows

| Row | Rule holds on every path | Named test fails without the fix |
|---|---|---|
| F1 `io.open` | Yes: `io.open` with and without encoding, binary, and imported under another name (`import io as i`, `from io import open as o`) are all right. | Weak. Removing the `io.open` branch at line 54 fails only the "open imported under another name" row. The `io.open` rows still pass, because `io.open('a.txt','w')` falls into the method branch and is reported anyway. `exporter_is_clean` also still passes. |
| F2 command test | Yes: it asserts `(1, exact line)` and `(0, ok)`. | Yes: with `check_source` returning `[]`, 23 subtests fail, including the command test. |
| F3 `partial` and `getattr` | Yes for the paths I tried: partial of a partial, partial through an alias, partial args and keywords overriding `encoding=None`, and `getattr` for `os.open`, `read_text` and `codecs`. | Yes: disabling `getattr` fails 2 rows, and disabling `partial` fails 3. |
| B1 `Path.open` | Yes for `Path.open("w")`. W5 is a side effect. | Yes (2 rows). |
| B2 `codecs.open` | Yes. | Yes (1 row). |
| B3 rebinding and params | No. See W1 to W3 and W6. | The "parameter" row and the "rebound to print" row fail without their code. Removing the store-count clause (line 133) fails nothing, and removing the `FunctionDef`/`ClassDef` rejection fails nothing. |
| B4 imports, annotated, tuple, walrus, `read_text` aliases | Mostly holds for the listed spellings. W4 is a regression, and the bare `opener: T` annotation is a miss. | Yes for `from`-import, import-as, annotated, tuple and `read_text`. Removing the walrus branch in `_bindings` fails nothing, because the inline walrus is handled in `_opener`. A name bound by walrus and called later is untested. |
| B5 `encoding=None` | Yes. | Yes. |

### (3) Places that still decide what counts as an open call

`_opener` is the one owner, but these also decide it:
- **`_imports` and `_dotted` (lines 36-44, 77-88):** they decide that an imported name is `io.open`, `codecs.open`, `functools.partial` and so on, with no rebinding check. This is W3 and W4.
- **Line 54:** the bare `name == "open"` branch ignores `aliases`, `other` and `rejected`. This is W6.
- **Lines 60-62:** the method branch accepts any attribute named `open` with the method positions. This covers `builtins.open` and unbound `Path.open` (W5).
- **Lines 65-68:** `getattr` builds a synthetic `Attribute` and re-enters the same rules, so it inherits the same problems.
- **`_bindings` and `_aliases` (lines 91-136):** these decide which names are aliases. They miss scoping, `except ... as`, imports, and annotation-only stores.
- **`_reported` (lines 154-160):** the binary-mode test lives here, apart from `_opener`, so `_Opener` is not the only source of truth.

## Round 3

I found five wrong results at HEAD. Three of them are in the rule's own reach, one is a regression, and one is not caught by any listed test. The code and tests are unchanged. My scratch scripts are in `/private/tmp/rv`. The suite passes (7 tests, OK, Python 3.9.12).

### (1) Wrong results

**W1. A method `open` on a call, subscript or operator receiver is never reported. Severity: high.**
- Where: `_dotted` in `checks/encoding.py` (lines 40-47) returns None for any chain with a non-Name base. The `.open` branch in `_opener` (line 67) then needs `name is not None`.
- Inputs, all unreported at HEAD and at ac39233:
  - `Path(d).open('w')`, `Path(d).open(mode='w')`, `(a / b).open('w')` and `ps[0].open('w')`.
  - `o = Path(d).open; o('w')` and `getattr(Path(d), 'open')('w')`.
- `self.p.open('w')` is reported, so the miss comes from the receiver's shape.
- This contradicts the docstring ("reported whatever its receiver is"). It is not the P1 design.
- `Path(src).open(...)` is already how `exporter/assets.py:6` spells it. Changing that line to `"w"` would pass the exporter test silently.
- `read_text` and `write_text` are fine, because they match on `func.attr`.
- No table row covers it. The only `.open` rows use a bare name `p`.

**W2. A function named `open` from another module is read as a method with the wrong argument positions. Severity: medium. Regression from 92c04c6/5d82d9b.**
- Where: the `_METHOD_OPEN` fallback (`_opener` line 67), which reads mode at position 0.
- Inputs:
  - `from gzip import open; open('a.gz', 'rb')`.
  - `import gzip; gzip.open('a.gz', 'rb')`.
  - `from gzip import open as g; g('a.gz', 'rb')`.
- At HEAD each reports line 2, a binary open called text. At ac39233 none is reported.
- Mode is never read from position 1, and `'a.gz'` has no `b`.
- The B8 row `open imported from another module` only tests `'rt'` without an encoding, which hides this.
- `tarfile.open('x.tgz', 'r:gz')` is also reported at HEAD. That is the receiver design, but it shows the same position error.

**W3. A name rebound by an import is still read as an opener alias. Severity: medium. B7/B3 incomplete.**
- Where: `check_source` drops an imported name from `modules` when `name in stores`, then `_aliases` relies on `modules` to reject it.
- A name that is both assigned an opener and imported has one store, matching the one pair, so it stays an alias.
- Inputs:
  - `opener = open; from m import opener; opener('a','w')` reports line 3.
  - `opener = open; import foo as opener; opener('a','w')` reports line 3.
  - `opener = open; import opener; opener('a','w')` reports line 3.
- ac39233 reports none of them.
- B7 lists imports as bindings. The tests cover only imported names that are later rebound (`imported name rebound by …`), not an alias that is later imported over.

**W4. A name bound to several openers keeps only the last through a partial or a chain. Severity: medium. B6 incomplete.**
- Where: `_opener` line 56, `aliases[func.id][-1]`. Only `_reported` looks at the whole list.
- Inputs, all unreported at HEAD and at ac39233:
  - `a = open; a = functools.partial(open, encoding='u'); b = functools.partial(a, mode='w'); b('x')`.
  - `a = open; a = partial(open, encoding='u'); b = a; b('x','w')`.
- With the two assignments swapped, `b('x')` is reported (line 5 in the first form). So the result depends on source order.
- The design says a call is reported where any opener would report it. A direct call `a('x','w')` is reported correctly.

**W5. Any binding of the name `open` silences every builtin `open` call in the file. Severity: low, because the design allows it (scopes are not tracked).**
- Inputs:
  - `class A:\n    def open(self): pass\nopen('a','w')` reports nothing at HEAD and line 3 at ac39233.
  - `def f(open): pass\nopen('a','w')` reports nothing at HEAD and line 2 at ac39233.
- This is a new false negative that ac39233 did not have. I'm listing it only so it's on record.

Something the tests don't catch: the unbound `Path.read_text(p)` and `Path.write_text(p, 'x')` are unreported at HEAD and at ac39233. `_TEXT_ONLY` takes the path as the encoding argument. B8 fixed only the unbound `Path.open` form.

### (2) Fixed rows

I ran every table row against the check at ac39233, 92c04c6 and 5d82d9b. The last commit's fixes are tested: the rows it added fail at 5d82d9b.

- **F1, io.open:** the rule holds, except through W1 (receiver shape). The row `io.open` fails at ac39233.
- **F2, command test:** I made `main` return 0 and, separately, stopped it printing. In both cases `test_the_command_prints_each_reported_call_and_exits_with_1` fails. The rule holds.
- **F3, partial and getattr:** the rule holds for plain names. W4 breaks it for multi-bound names. The rows fail at ac39233.
- **B1, Path.open in notes.py:** the exporter fix is present. Restoring the ac39233 `csvout.py` and `notes.py` makes the check exit 1 and print `exporter/csvout.py:7` and `exporter/notes.py:7`. So `test_exporter_is_clean` does fail without the fix. The rule does not hold for W1.
- **B2, codecs.open position:** the rule holds. The row `codecs.open with encoding` fails at 92c04c6.
- **B3, rebinding and params:** the rule holds for assignments, parameters and `except`. W3 covers imports. The rows `name rebound to something else`, `parameter named like an opener` and `name rebound by except` fail at 92c04c6.
- **B4, aliases and read_text:** the rule holds. The rows fail at ac39233 and at 92c04c6.
- **B5, encoding=None:** the rule holds in both a direct call and a partial. The row fails at ac39233.
- **B6, several openers:** partial in W4. Direct calls hold, and the row fails at ac39233.
- **B7, except, imports and bare annotations:** except and bare annotations hold. W3 breaks imports. `name annotated apart from its assignment` fails at 5d82d9b.
- **B8, from-imports, builtins, unbound Path.open, parameter named open:** the rule holds, except W2 and W5. The rows `open imported from another module`, `imported name rebound by …` and `parameter named open` fail at 5d82d9b. `builtins.open` and `unbound Path.open` fail at ac39233.

### (3) Places that still decide what counts as an open call

All are in `checks/encoding.py`:
- `_opener` has several branches that each decide:
  - the `aliases[...][-1]` shortcut (W4);
  - the name test for `io.open`, `builtins.open` and `open` (line 57);
  - `codecs.open`;
  - `func.attr in _TEXT_ONLY` (unbound forms are wrong);
  - the `.open` suffix fallback with its `Path`/`PurePath` special case (W1, W2);
  - the getattr and partial branches.
- `_reported` repeats the alias lookup `_opener` has, so the two can disagree (W4).
- `_dotted` limits which receivers are recognized at all (W1).
- `_aliases` calls `_opener` for each assigned value, and `check_source` builds `modules` and `shadowed`. Together they decide whether a name is an alias (W3, W5).
- `_bindings` decides which statements count as bindings. It has no handling for imports, so W3 follows.

### Proposals (not defects)
- The unbound `read_text`/`write_text` positions: `Path.read_text(p)` and `Path.write_text(p, 'x')` should be read as `(path, ...)`.
- Compare `mode` and `encoding` through `**kwargs` and star arguments. `open('a','w',**k)` is reported today, which is probably fine.
- Add a negative-control table row for each of W1 to W4.
