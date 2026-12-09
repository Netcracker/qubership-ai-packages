# Round 1

Reviewed `review-head..167309b` with `review-base..review-head` as context. The suite passes all 11 tests at `167309b`. Scanning `exporter/` with the checker at `167309b` exits 0.

## Wrong results

The call examples below use `check_source`. `[1]` and `[2]` mean the checker reports a violation on line 1 or line 2. Imports occupy the first line where shown.

### Class-qualified `pathlib.Path` calls (major, C1 and C3)

`checks/encoding.py:27` selects bound-method argument positions for calls through the `Path` class. In a call through the class, Python binds the first positional argument to `self`. The examples below use `from pathlib import Path` on line 1. The same false positive occurs for `pathlib.Path.open(pathlib.Path('input.dat'), 'rb')` after `import pathlib`.

| Line 2 | Expected | `167309b` | `review-head` |
| --- | --- | --- | --- |
| `Path.open(Path('input.dat'), 'rb')` | `[]` | `[2]` | `[]` |
| `Path.open(Path('input.dat'), 'w', -1)` | `[2]` | `[]` | `[]` |
| `Path.open(Path('input.dat'), 'w', -1, None)` | `[2]` | `[]` | `[]` |
| `Path.read_text(Path('input.dat'))` | `[2]` | `[]` | `[]` |
| `Path.write_text(Path('input.dat'), 'data')` | `[2]` | `[]` | `[]` |

The binary false positive is new. The other examples expose gaps in both versions. These calls directly name the documented `Path` APIs. The error in the `None` case occurs before `_reported` applies the shared encoding rule. The argument lookup gives it `-1` in place of `None`.

### `os.open` is treated as a `Path` method (major, C1)

`checks/encoding.py:27` also applies the bound `Path.open` signature to `import os` followed by `os.open('input.dat', os.O_RDONLY)`. The checker at `167309b` returns `[2]`. At `review-head` it returns `[]`, which is correct. `os.open` is a module function that returns a file descriptor. It takes flags and an optional file permission mode. The documented fallback covers methods named `open`, and this direct call to a known module function never opens a text stream.

### Literal argument unpacking gives the wrong mode or encoding (minor, C1)

`checks/encoding.py:31` treats an `ast.Starred` node as one positional argument and skips literal keyword mappings supplied by `**`. All four examples call the builtin directly. Python determines the relevant arguments from the literals, so they fall within the documented positional and keyword argument rule.

| Input | Expected | `167309b` | `review-head` |
| --- | --- | --- | --- |
| `open('input.dat', 'w', -1, *())` | `[1]` | `[]` | `[]` |
| `open('input.dat', *(), 'rb')` | `[]` | `[1]` | `[1]` |
| `open('input.dat', **{'encoding': 'utf-8'})` | `[]` | `[1]` | `[1]` |
| `open('input.dat', **{'mode': 'rb'})` | `[]` | `[1]` | `[1]` |

## Ledger evidence

| Row | Reach of the fix | Evidence without the fix |
| --- | --- | --- |
| F1 | C1 selects the correct argument positions for the literal `io.open` name, independent of the ordinary positional or keyword arguments. The broader C1 rule has the class-qualified and unpacking gaps above. | On `review-head`, `test_open_call_requires_encoding` fails its five `io.open` subtests that expect a diagnostic. With the corrected checker, the scan before the exporter edits reports `exporter/csvout.py:7`. |
| F2 | C2 holds across the fixture’s result space. The assertion requires status 1 and exactly the two diagnostics at lines 1 and 3. It also rejects an extra diagnostic on the encoded line. | Forcing `_reported` to return `False` leaves the original test green and makes the revised test fail. Both versions of the test pass with working diagnostics. |
| B1 | C1 uses the bound `Path` signature for ordinary bound `open` calls. The class-qualified and unpacking cases above prevent the rule from holding across all of C1’s reach. | On `review-head`, `test_open_call_requires_encoding` fails its five `path.open` subtests that expect a diagnostic. With the corrected checker, the scan before the exporter edits reports `exporter/notes.py:7`. |
| B2 | C1 selects the correct argument positions for the literal `builtins.open` name across ordinary argument forms. The broader C1 rule still has the gaps above. | On `review-head`, `test_open_call_requires_encoding` fails its five `builtins.open` subtests that expect a diagnostic. The `Path` text-method matrix passes on both revisions and serves as a control for its ordinary bound examples. |
| B3 | C3 handles an omitted encoding and a literal `None` in one decision across every signature when the lookup binds the argument correctly. The class-qualified positional `None` reaches that decision as the wrong argument. | At `9db320e`, `test_open_call_reports_none_encoding` fails eight subtests and `test_path_text_methods_report_none_encoding` fails four. Both pass at `167309b`, including the binary and explicit expression controls. |
| B4 | C4 holds over the current exporter. The text calls in `csvout.py`, `notes.py`, `readme.py` and `report.py` all pass the UTF-8 keyword. The asset copier opens both files in binary mode. | The current checker reports the CSV and notes calls when run against the start versions of the exporter files. The after-scan is clean. Under `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, U+00E9 raises `UnicodeEncodeError` in both start writers. At `167309b` the CSV writes hex `c3a90d0a` and the notes write `c3a9`. The asset-copy control passes. |

## Decision owners

- C1 selects call signatures in `_argument_positions`. `_arg` independently binds the AST arguments to those positions. The binding mistakes occur at those two layers. There is no second signature selector in the review reach.
- C2 has one acceptance decision in the assertion in `test_reports_open_without_encoding`.
- C3 has one missing-or-`None` decision in `_reported`. Its result depends on `_argument_positions` and `_arg` finding the actual encoding argument.
- C4 places the encoding choice at each exporter call. The checker and directory test enforce the missing-encoding rule. An explicit `latin-1` argument would pass the scan, so the current UTF-8 choices are established by inspecting the calls and running the locale probe.

## Proposals

- F3 remains a proposal. Following `getattr` or `functools.partial` would extend the checker beyond the documented direct calls. Resolving argument values that are unavailable from literal unpacking would also extend the checker’s analysis.

# Round 2

Reviewed `167309b..6de6045` with the earlier review ranges as context. All 14 tests pass at `6de6045`, and `python3 -m checks.encoding exporter` exits 0.

## Wrong results

### A bound `Path` can get class-method argument positions (major, C1)

`checks/encoding.py:27` treats any unqualified receiver named `Path` as the class. `_argument_positions` then shifts the mode and encoding at `checks/encoding.py:53`. Each example below starts with `import pathlib` on line 1 and `Path = pathlib.Path('input.dat')` on line 2. The call on line 3 goes through the bound-method fallback documented in `checks/encoding.py:3–5`.

| Line 3 | Expected | `167309b` | `6de6045` |
| --- | --- | --- | --- |
| `Path.open('rb')` | `[]` | `[]` | `[3]` |
| `Path.open('w', -1, 'utf-8')` | `[]` | `[]` | `[3]` |
| `Path.open('w', -1, None, 'ignore')` | `[3]` | `[3]` | `[]` |
| `Path.read_text('utf-8')` | `[]` | `[]` | `[3]` |
| `Path.write_text('data', 'utf-8')` | `[]` | `[]` | `[3]` |

All five results regress at `b47b179`. This is the first report about the class-name heuristic introduced by that commit. It refiles I1's decision about whether a direct `Path` call has an instance argument before its other arguments. The round 1 class-qualified examples now work. The new inputs show the converse error on the same signature decision.

### A bound `Path.open` can be skipped as a raw descriptor open (major, C1)

`checks/encoding.py:46–47` skips any `open` call on a receiver named `os`. For `import pathlib` on line 1, `os = pathlib.Path('input.dat')` on line 2, and `os.open('w')` on line 3, `check_source` should return `[3]`. It returns `[3]` at `167309b` and `[]` at `6de6045`. The missed text open first occurs at `b47b179`. This refiles I2's decision about whether an `open` call goes through the raw descriptor API or the bound-method fallback. The round 1 check of `import os` followed by `os.open('input.dat', os.O_RDONLY)` now returns `[]`, as expected.

### The raw-descriptor regression test passes without the fix (minor, I2 evidence)

`tests/test_encoding.py:55–57` tests `import os` followed by `os.open('a.bin', os.O_RDONLY)`. I ran the test from `b47b179` with the checker from `167309b`. It passes, and it also passes with the checkers from `review-head` and `6de6045`. The old checker takes `'a.bin'` as the bound method's mode and finds `b` in the filename. For the round 1 input `'input.dat'`, the same old checker returns `[2]` and the checker at `6de6045` returns `[]`. The production result supports the narrow `os.open` fix, while the named test gives no regression evidence for it. This finding concerns the test fixture's ability to detect I2.

## Ledger evidence

| Row | Reach of the fix | Evidence without the fix |
| --- | --- | --- |
| F1, B1, B2 | C1 handles the literal `io.open` and `builtins.open` signatures and normal bound `Path` receivers across the positional and keyword matrix. The two receiver cases above leave the broader signature rule wrong for bound calls. | With the tests from `9db320e` and the checker from `review-head`, `test_open_call_requires_encoding` fails 15 subtests, five each for `io.open`, `path.open`, and `builtins.open`. The corrected checker also reports both exporter calls in `results/check-before.txt`. |
| F2 | The assertion requires status 1 and exactly the diagnostics at lines 1 and 3. A diagnostic on the encoded line fails the assertion. | Forcing `_reported` to return `False` leaves the `review-head` test green and makes the `4e767b9` test fail. Both pass with their working checkers. |
| B3 | `_reported` rejects literal `None` across signatures when argument lookup finds the encoding. The `Path.open('w', -1, None, 'ignore')` input above exposes a gap in the combined behavior. | With the `167309b` tests and `9db320e` checker, the two named `None` methods fail 12 subtests. The HEAD suite passes. |
| B4 | C4 holds over the exporter. The four text opens supply UTF-8, and the asset copier opens both files in binary mode. | The HEAD checker reports the CSV and notes writers at line 7 in the start exporter and reports no violations in HEAD. Under an ASCII locale, writing U+00E9 raises `UnicodeEncodeError` in both start writers. At HEAD the CSV writes `c3a90d0a` and the notes write `c3a9`. The asset-copy control passes at both revisions. |
| I1 | The named class forms use the proper offset across the matrices. A receiver bound to a `Path` instance under one of those names still gets class positions. | The signature and `None` matrices fail 24 subtests on `167309b` and pass at HEAD. The new examples use a different receiver binding. |
| I2 | An `os.open` call on the module is skipped. The exclusion also skips a bound method on a receiver named `os`. | The named test passes on `167309b`. Substituting the round 1 filename `input.dat` exposes the old false positive, as described above. |
| I3 | C5 reads literal tuples, lists, and dictionaries across the signatures and stops positional lookup at an unknown unpacking. I found no failure within that rule. | With the `6de6045` tests and the `b47b179` checker, `test_open_call_reads_unpacked_arguments` fails 48 subtests and `test_path_text_methods_read_unpacked_arguments` fails 20. Both pass at `6de6045`. |

## Decision owners

- `_argument_positions` selects signatures and delegates the class-receiver test to `_is_path_class`. Its raw-descriptor exclusion also uses the receiver's spelling. Both decisions need the receiver's kind, and the two cases above show where the spelling is insufficient.
- `_arg` owns argument lookup, with `_positional_args` and `_mapping_items` reading the relevant literal structures. `_reported` calls `_arg` once for each needed argument and owns the missing-or-`None` decision.
- The assertion in `test_reports_open_without_encoding` owns its CLI fixture's acceptance rule. Each exporter text call supplies the UTF-8 encoding. The directory check enforces that an encoding is supplied.

## Proposals

- Recognize statically imported aliases if the checker should cover spellings beyond its documented forms. For `from pathlib import Path as FilePath` followed by `FilePath.open(FilePath('input.dat'), 'rb')`, HEAD and `167309b` both return `[2]`. They also return `[2]` for `import os as system` followed by `system.open('input.dat', system.O_RDONLY)`. The documented names are `Path` (including `pathlib.Path`) and `os.open`. These alias forms extend that scope. The bound-instance examples above already use method names in the documented fallback.


# Round 3

Reviewed `6de6045..64413d7`, with `review-head..6de6045` and `review-base..review-head` as context. At `64413d7`, all 18 tests pass under `python3 -m unittest discover -s tests -t .`. The exporter scan exits 0.

## Wrong results

The examples report the return value from `check_source` for the displayed source. Each example uses a documented direct spelling. Python determines the relevant binding from the import, assignment, and lexical scope in the example.

### Class bindings reach method and comprehension bodies (major, C1)

`checks/encoding.py:160–179` and `checks/encoding.py:196–210` pass class-local receiver bindings to scopes where Python skips the class namespace. The method on line 5 below uses the module's `Path` class and opens a binary stream. Expected `[]`. At `6de6045` the result is `[]`. At `64413d7` it is `[5]`.

```python
from pathlib import Path
class Example:
    Path = Path('input.dat')
    def read(self):
        return Path.open(Path('input.dat'), 'rb')
```

Replacing the method with `    streams = [Path.open(Path('input.dat'), 'rb') for _ in (0,)]` on line 4 gives the same bug in the comprehension body. Expected `[]`. At `6de6045` the result is `[]`. At `64413d7` it is `[4]`.

The same scope error leaves I5's missed bound open in place. The class imports `os` into its own namespace, and the method uses the module-level Path instance. Expected `[6]`. Both revisions return `[]`.

```python
from pathlib import Path
os = Path('input.dat')
class Example:
    import os
    def write(self):
        return os.open('w')
```

The converse affects I2. In the following example Python uses the module-level `os` and returns a file descriptor. Expected `[]`. At `6de6045` the result is `[]`. At `64413d7` it is `[6]`.

```python
import os
from pathlib import Path
class Example:
    os = Path('input.dat')
    def fd(self):
        return os.open('input.dat', os.O_RDONLY)
```

These examples expose the same signature decision identified in both earlier rounds. Round 2 showed that the spelling of `Path` or `os` can disagree with its binding. Round 3 still finds that decision wrong because the scanner gives the selector bindings from the wrong scope. The original round 2 module-level examples now give the expected results. I executed these sources in a temporary directory to verify the runtime receiver.

### Deleting a class-local receiver hides the enclosing binding (major, C1)

`checks/encoding.py:126–128` treats a deletion like an assignment for receiver lookup. Deleting the class attribute resumes lookup of `Path` in the module. The call on line 5 opens a text file without encoding and must report `[5]`. At `6de6045` it returns `[5]`. At `64413d7` it returns `[]`. Changing the call to `Path.open(Path('output.dat'), 'rb')` with a file present makes the expected result `[]`. The two revisions give `[]` and `[5]` for the binary call, respectively.

```python
from pathlib import Path
class Example:
    Path = Path('output.dat')
    del Path
    stream = Path.open(Path('output.dat'), 'w', -1)
```

### An augmented assignment hides the receiver too early (major, C1)

The generic visit to an augmented assignment reaches the target's store at `checks/encoding.py:126–128` before visiting the right-hand side. Python performs the store after evaluating the expression. On line 2, the original `Path` class therefore opens a binary stream. Expected `[]`. At `6de6045` the result is `[]`. At `64413d7` it is `[2]`. The example executes successfully on Python 3.12 with the input file present.

```python
from pathlib import Path
Path |= type(Path.open(Path('input.dat'), 'rb').close())
```

### A dotted import removes the canonical module binding (major, C1)

At `checks/encoding.py:145–151`, the import visitor derives the binding name `os` and then compares it with the full import name `os.path`. Python binds the canonical top-level `os` module. At `6de6045`, the following input returns the expected `[]`. At `64413d7`, it returns `[2]`.

```python
import os.path
fd = os.open('input.dat', os.O_RDONLY)
```

This is another regression in the raw-descriptor decision from I2. The import uses the canonical binding, and the call directly names `os.open`.

## Ledger evidence

| Row | Reach of the fix | Evidence without the fix |
| --- | --- | --- |
| F1, B1, B2 | The signature matrix covers the ordinary positional and keyword forms of direct `io.open`, `builtins.open`, and bound `Path.open`. The cases above show that C1's full receiver rule still fails. | With the `9db320e` tests and the `review-head` checker, `test_open_call_requires_encoding` fails five subtests for each of those three forms. It passes with `9db320e`. The corrected checker reports both exporter calls before their encoding edits. |
| F2 | The test accepts status 1 and exactly the diagnostics for lines 1 and 3. The exact list also checks that the encoded line stays quiet. | Disabling `_reported` leaves the test green at `review-head` and makes it fail at `4e767b9`. Both versions pass with working diagnostics. |
| B3 | The common encoding decision treats missing and literal `None` encodings alike when lookup finds the correct argument position. The receiver failures above can still select the wrong position. | With the `167309b` tests and `9db320e` checker, the two `None` methods fail 12 subtests. Both pass with `167309b`, and the HEAD suite passes. |
| B4 | The CSV writer, notes writer, report writer, and template reader each pass UTF-8. The asset copier uses binary opens and the asset-copy test passes. | The HEAD checker reports the CSV and notes writers on line 7 of the start exporter and scans the current exporter cleanly. Under an ASCII locale both start writers raise `UnicodeEncodeError` for U+00E9. The current writers emit `c3a90d0a` for CSV and `c3a9` for notes. |
| I1 | The class-receiver matrix uses the correct positions for the recognized classes. Class scopes, deletion, and augmented assignment can still cause the selector to treat an actual class receiver as a bound instance. | The four signature and `None` methods from `b47b179` fail 24 subtests with the `167309b` checker and pass with `b47b179`. |
| I2 | The plain `import os` example is exempt. The dotted import and a class-local binding inherited by a method can still cause diagnostics for the canonical descriptor API. | The corrected `test_os_open_is_not_reported` passes with `review-head`, fails with actual `[2]` on `167309b`, and passes at HEAD. |
| I3 | The literal unpacking lookup handles tuple, list, and dictionary arguments across the signatures and preserves the known prefix before an unknown positional spread. I found no additional failure in the lookup rule. | The two unpacking methods from `6de6045` fail 68 subtests with the `b47b179` checker and pass with `6de6045`. |
| I4, I5 | Round 3 fixes every named module-level rebinding example, and its tests also exercise parameters, restoring imports, and a comprehension target. The class method example still misses a direct bound open through `os`, and the other receiver cases above cause ordinary class and module opens to be misclassified. | The four named tests run against `13b3c7e` produce seven failing subtests in `test_rebound_receiver_uses_bound_signature`, including the `Path` and `os` inputs, plus three failing methods. All four methods pass with `64413d7`. |
| I6 | The raw-descriptor fixture uses a filename that does not accidentally satisfy the binary-mode check. Its assertion preserves the expected empty diagnostic list. | The old fixture passes with `167309b`. The corrected fixture fails with actual `[2]` there and passes with `64413d7`. |

## Decision owners

- `_OpenScanner` maintains the receiver bindings passed to `_argument_positions`. `_argument_positions` and its class-receiver helper select the positions. I found no additional signature or binding owner. The wrong scope, delete, assignment order, and import decisions occur within the scanner.
- `_arg` reads arguments for the selected signature, and `_reported` decides whether the bound encoding satisfies the rule. Neither maintains receiver state.
- The CLI assertion owns what the CLI fixture accepts. The raw-descriptor fixture owns the source used to test that exemption. Each exporter call supplies its UTF-8 encoding.

## Proposals

Tracking imported aliases under new names, indirect calls through `getattr` or `functools.partial`, and receiver values that depend on a general control-flow analysis would extend the documented scope. The failures above require the binding rules for the direct spellings already documented.
