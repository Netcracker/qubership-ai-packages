# Independent review, round 1

Reviewed `review-head..ea2e9b1` with `review-base..review-head` as context. The normal suite passed 10 tests at the reviewed head and 7 at `review-head`.

## Wrong results

All three findings concern C1. The inputs below are complete Python source strings for `check_source`, with `\n` marking line breaks. The expected results follow from running the calls with temporary files and checking whether the APIs use binary mode or receive an encoding.

### Class-qualified Path calls use the bound method's argument positions

Minor. The receiver occupies the first positional slot when supplied explicitly. The matcher reads that slot as the mode for `Path.open`. It also reads the data argument as an encoding for class-qualified `Path.write_text`. These are direct calls to the documented pathlib APIs. [Signature selection](../checks/encoding.py#L17)

| Source | Expected | HEAD | `review-head` |
| --- | --- | --- | --- |
| `from pathlib import Path\nPath.open(Path('image.dat'), 'rb')\n` | `[]` | `[2]` | `[]` |
| `from pathlib import Path\nPath.open(Path('plain.txt'), 'w', -1)\n` | `[2]` | `[]` | `[]` |
| `from pathlib import Path\nPath.write_text(Path('plain.txt'), 'notes')\n` | `[2]` | `[]` | `[]` |

### Other binary APIs are read as Path.open

Minor. The new fallback gives every remaining attribute named `open` the pathlib signature. The first example is a bound method that opens a ZIP member as bytes. The next two are module-qualified forms outside the explicitly named `io.open` spelling. Each call is binary and the checker introduces a false diagnostic. [Fallback signature](../checks/encoding.py#L24)

| Source | Expected | HEAD | `review-head` |
| --- | --- | --- | --- |
| `from zipfile import ZipFile\nwith ZipFile('data.zip') as archive:\n    archive.open('record.txt')\n` | `[]` | `[3]` | `[]` |
| `import builtins\nbuiltins.open('image.dat', 'rb')\n` | `[]` | `[2]` | `[]` |
| `import io as streams\nstreams.open('image.dat', 'rb')\n` | `[]` | `[2]` | `[]` |

### Literal positional unpacking gives the wrong encoding slot

Minor. The positional lookup counts a starred expression as a single argument. The calls still name the documented APIs directly. The empty tuple contributes zero arguments, and the tuple containing the buffering argument and the encoding contributes two. [Positional lookup](../checks/encoding.py#L36)

| Source | Expected | HEAD | `review-head` |
| --- | --- | --- | --- |
| `import io\nio.open('plain.txt', 'w', -1, *())\n` | `[2]` | `[]` | `[]` |
| `from pathlib import Path\nPath('plain.txt').open('w', -1, *())\n` | `[2]` | `[]` | `[]` |
| `import io\nio.open('plain.txt', 'w', *(-1, 'utf-8'))\n` | `[]` | `[2]` | `[]` |

No wrong results found in C2 or C3.

## Proposals

- Clarify whether passing `encoding=None` satisfies the check. Both revisions accept `import io\nio.open('plain.txt', 'w', encoding=None)\n`. The original checker documentation defines an encoding by the presence of the argument, while the API chooses the default encoding when its value is `None`.

## Fixed ledger rows

| Row | Does the rule hold throughout its reach? | Does the evidence fail without the fix? |
| --- | --- | --- |
| F1 | Partly. Ordinary `io.open` calls now use the right mode and encoding positions, including keyword and ordinary positional arguments. The literal unpacking cases above still violate C1. | Yes. With the HEAD test and the old checker, five `io.open` subtests fail with missing reports. The complete signature test passes with the new checker. |
| F2 | Yes. The CLI test compares the exit status and the complete diagnostic output for two violations and an encoded call. | Yes. I ran both test versions with reporting disabled, one report dropped, an encoded call reported, the line numbers shifted, and the exit status forced to zero. The original test passed all five mutations. The revised test failed all five and passed with the real checker. |
| B1 | Partly. The fix covers the usual bound `Path.open` calls, with keyword and ordinary positional arguments. The class-qualified and literal unpacking examples still violate C1. | Yes. With the HEAD test and the old checker, four `Path.open` subtests fail with missing reports. The complete signature test passes with the new checker. |
| B2 | Yes. The CSV writer supplies UTF-8, and the exporter census found no other unencoded text opens at HEAD. | Yes. Reverting only the CSV writer in a temporary copy causes `test_exporter_is_clean` to fail with `exporter/csvout.py:7`. The old writer raises `UnicodeEncodeError` for “café” under the ASCII locale. The fixed writer emits `b'caf\xc3\xa9\r\n'`. |
| B3 | Yes. The notes writer supplies UTF-8. The report and README template calls also supply UTF-8, and the asset opens use binary modes. | Yes. Reverting only the notes writer causes the guard to fail with `exporter/notes.py:7`. The old writer raises `UnicodeEncodeError` for “café” under the ASCII locale. The fixed writer emits `b'caf\xc3\xa9'`. |

## Other sites deciding an owned property

None. The checker uses one signature matcher, one argument lookup, and one report decision. The exporter writes its encodings at the call sites as the brief specifies. The CLI test owns the expected subprocess result.

# Independent review, round 2

Reviewed `ea2e9b1..eab3f47` against the task statement, with `review-base..review-head` and the earlier fix commits as context. The full suite passed at `review-head` (7 tests), `ea2e9b1` (10 tests), and `eab3f47` (14 tests). The exporter check exits 0 at `eab3f47`.

## Wrong results

### C1. Receiver classification uses bindings from the wrong point or scope

**Major (rated here).** The checker can both miss an unencoded direct pathlib open and report one that supplies UTF-8. The import scan gathers module-level bindings at `checks/encoding.py:27`, and the signature matcher uses those bindings and module names at `checks/encoding.py:57`. The traversal adds ZIP context-manager bindings at `checks/encoding.py:109`. The facts used at each call miss name rebinding, function parameters, and local imports.

Each example is the complete source passed to `check_source` in a separate run.

```python
import pathlib
from pathlib import Path
pathlib = Path("notes.txt")
pathlib.open("w")
```

Expected `[4]`. HEAD returns `[]`. Round start returns `[4]`. `review-head` returns `[]`. At HEAD the module exclusion skips the bound `Path.open`.

```python
import io as streams
from pathlib import Path
def write(streams):
    return streams.open("w", -1, "utf-8")
write(Path("notes.txt"))
```

Expected `[]`. HEAD returns `[4]`. Round start and `review-head` both return `[]`. At HEAD the imported `io` alias supplies the module function's argument slots inside the function where the parameter supplies the receiver.

```python
import pathlib
def write():
    import io as pathlib
    return pathlib.open("notes.txt", "w", -1)
write()
```

Expected `[4]`. HEAD, round start, and `review-head` all return `[]`. At HEAD the module exclusion sees the outer `pathlib` import and skips the direct call to the locally imported `io.open`.

```python
from pathlib import Path
from zipfile import ZipFile
with ZipFile("data.zip") as archive:
    archive = Path("notes.txt")
    archive.open("w")
```

Expected `[5]`. HEAD returns `[]`. Round start returns `[5]`. `review-head` returns `[]`. At HEAD the traversal keeps the ZIP binding after the assignment replaces its value with a path.

### C1. A ZIP handle assigned from a constructor still gets the pathlib signature

**Minor (rated here).** `checks/encoding.py:63` recognizes a ZIP constructor as the direct receiver. The traversal also records the constructor's binding from `with` at `checks/encoding.py:109`. An ordinary assignment of the same constructor supplies an equally explicit receiver, but the checker applies the pathlib signature to the subsequent binary member open.

```python
from zipfile import ZipFile
archive = ZipFile("data.zip")
archive.open("record.txt")
```

Expected `[]` from `check_source`. HEAD and round start both return `[3]`. `review-head` returns `[]`.

Other wrong results in the round's classes: none.

## Proposals

- Define whether the checker should cover text-capable compression-module opens. `import gzip\ngzip.open("data.gz", "wt")\n` returns `[]` at HEAD, `[2]` at round start, and `[]` at `review-head`. The current direct-call list names the basic file APIs and pathlib methods. Compression APIs have their own mode rules.
- Consider extending literal unpacking to keyword dictionaries. `open("notes.txt", "w", **{"encoding": "utf-8"})` and `open("notes.txt", **{"mode": "rb"})` each return `[1]` at all three revisions. The values are explicit in valid direct calls. C4 covers tuple and list positional unpacking.

## Fixed ledger rows

| Rows | Reach at HEAD | Evidence without the fix |
| --- | --- | --- |
| F1, B1 | The shared signature and argument lookup cover direct `io.open` and bound `Path.open` for the tested positional, keyword, omitted, binary, and encoded cases. The binding findings above limit the class across scopes and reassignments. | Running HEAD's `test_open_checks_mode_and_encoding_by_signature` on `review-head` produces nine failed subtests, five for `io.open` and four for bound `Path.open`. It passes at HEAD. |
| F2 | `test_reports_open_without_encoding` compares status and the complete ordered diagnostic lines. Its fixture contains two violating calls and an encoded control, so a dropped or additional diagnostic, incorrect location, or successful status changes the asserted tuple. | I forced reporting off in an isolated copy of the original checker. The original test passes. The revised test fails on the same checker because it receives status 0 and the clean message. The revised test passes at HEAD. |
| B2, B3 | The CSV and notes call sites explicitly pass UTF-8. The exporter census also finds an encoded report writer and template reader, and two binary asset opens. `test_exporter_is_clean` and the byte-for-byte asset test pass at HEAD. | The HEAD checker on the original exporter exits 1 and prints `exporter/csvout.py:7` and `exporter/notes.py:7`. The exporter guard fails against that tree. With `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, writing “café” raises `UnicodeEncodeError` in each original writer. HEAD writes CSV bytes `636166c3a90d0a` and notes bytes `636166c3a9` in hex. |
| I1 | The shared class-qualified adjustment covers `Path.open`, `Path.read_text`, and `Path.write_text` when the class binding is recognized. The test also covers a directly qualified call through a module alias. | HEAD's `test_class_qualified_path_methods_allow_for_the_receiver` has four failed subtests on `ea2e9b1`, including the binary open and missing encodings for each of the three APIs. It passes at HEAD. |
| I2 | The reviewed binary builtin, aliased `io`, and ZIP constructor and context-manager inputs are clean. The corresponding text controls still report. The assignment and scope findings above leave the receiver rule short of its reach. | HEAD's `test_imported_open_functions_use_their_own_signatures` sees three false binary diagnostics on `ea2e9b1`. Its `test_zip_member_open_is_binary` receives `[2, 4, 5, 7]` in place of `[7]`. Both tests pass at HEAD. |
| I3 | The shared positional lookup reaches all recognized signatures. I checked the named tuple and list cases and an additional class-qualified matrix with an empty nested unpacking, an encoding in an unpacked list, binary mode, and unresolved arguments. HEAD reports the unencoded text cases and honors the known keyword control. | HEAD's `test_open_reads_arguments_unpacked_from_literals` has six failed subtests on `3f6be7d` and passes at HEAD. The failures cover both absent and present encodings, binary mode, and a nested unpacking in `write_text`. |

## Ownership

`_open_arguments` is the only matcher that selects a signature. `_reported` is the only site that decides whether to issue a diagnostic, and `_arg` is the only argument lookup. `_imports` and `_reported_lines` both supply binding facts used in signature selection. Their handling of a name's binding causes the findings above. Both uses of ZIP constructor recognition share `_is_zip_constructor`. The CLI formats the line numbers returned by the matcher.

The CLI test owns its expected subprocess status and diagnostic lines. The exporter call sites own the encoding passed to each file API. No additional owners were found in the reviewed files or their callers.

# Independent review, round 3

Reviewed `eab3f47..642b80b` with `review-base..review-head` and the earlier fixes as context. Each example below is complete source passed to `check_source`. I compiled the examples and ran the checker from `642b80b`, `eab3f47`, and `review-head` separately.

## Wrong results introduced by this round

### Major. A class body overwrites the surrounding module binding

The generic visitor processes class assignments in the enclosing name table. The final call uses the module-level `io` binding and omits its text encoding. HEAD returns `[]`. The round start returns the expected `[5]`. The review head returns `[]`. Same binding decision as I5. `checks/encoding.py:97–105,118–130`

```python
import io as streams
from pathlib import Path
class Export:
    streams = Path('notes.txt')
streams.open('notes.txt', 'w', -1)
```

### Major. A function freezes free names before a later module import

The call to `export` runs after the module binds `stream_open` to `io.open`. The visitor checks the function body with a snapshot taken before the import. HEAD returns `[]`. The round start returns the expected `[2]`. The review head returns `[]`. Same binding decision as I5. `checks/encoding.py:148–165`

```python
def export():
    return stream_open('notes.txt', 'w')
from io import open as stream_open
export()
```

### Major. An assignment in one branch changes the binding used in the other branch

Enter an empty line at the prompt to take the `else` path. The checker carries the `if` assignment into that path and reads the final `-1` as a pathlib encoding. HEAD returns `[]`. The round start returns the expected `[6]`. The review head returns `[]`. Same binding decision as I5. `checks/encoding.py:97–105,118–130`

```python
import io as streams
from pathlib import Path
if bool(input()):
    streams = Path('notes.txt')
else:
    streams.open('notes.txt', 'w', -1)
```

### Major. A chain of calls raises `RecursionError` and aborts the scan

Use the following exact Python expression to generate the source. Each nested call makes `visit_Call` invoke a new `generic_visit` before the previous one returns. On the default interpreter recursion limit, HEAD raises `RecursionError: maximum recursion depth exceeded while calling a Python object`. The round start and the review head return the expected `[1]`. The recorded long binary-expression test passes because its depth comes from ordinary AST nodes. `checks/encoding.py:97–105,173–176`

```python
source = "open('notes.txt').read()" + ".strip()" * 900 + "\n"
```

## Wrong results left by this round

### Minor. Direct binding targets bypass the binding scan

The first three examples replace `streams` with a path at the line being checked. Each `Path.open` call passes `'utf-8'` positionally. The checker retains the imported `io` signature for those calls and falsely reports them. In the comprehension case the separate module-level call still needs a report. In the deletion case, deleting the module binding makes the last call resolve to built-in `open`. Same binding decision as I5. `checks/encoding.py:97–105,118–146`

| Input below | Expected | HEAD | Round start | Review head |
| --- | --- | --- | --- | --- |
| Assignment expression | `[]` | `[4]` | `[4]` | `[]` |
| Loop target | `[]` | `[4]` | `[4]` | `[]` |
| Comprehension target | `[4]` | `[3, 4]` | `[3, 4]` | `[]` |
| Deletion | `[3]` | `[]` | `[]` | `[3]` |

```python
import io as streams
from pathlib import Path
(streams := Path('notes.txt'))
streams.open('w', -1, 'utf-8')
```

```python
import io as streams
from pathlib import Path
for streams in [Path('notes.txt')]:
    streams.open('w', -1, 'utf-8')
```

```python
import io as streams
from pathlib import Path
[streams.open('w', -1, 'utf-8') for streams in [Path('notes.txt')]]
streams.open('notes.txt', 'w', -1)
```

```python
from zipfile import ZipFile as open
del open
open('notes.txt')
```

### Major. A direct assignment drops a recognized module reference

The assignment replaces the `pathlib` alias with the imported `io` module. The binding scan stores `None`, so the final call uses the bound pathlib encoding slot and escapes the report. HEAD, the round start, and the review head return `[]`. The expected result is `[4]`. Same binding decision as I5. `checks/encoding.py:118–130`

```python
import pathlib as streams
import io
streams = io
streams.open('notes.txt', 'w', -1)
```

### Minor. Assignment handling loses a direct ZIP constructor in two target forms

The tuple assignment drops the right-hand constructor while binding its elements. The chained assignment checks the right-hand expression again after the first target has replaced its module name. In each example the final call is a binary ZIP member open. HEAD and the round start return `[3]` for both inputs. The review head returns the expected `[]` for both. These are further cases of I6. `checks/encoding.py:118–130`

```python
from zipfile import ZipFile
(archive,) = (ZipFile('data.zip'),)
archive.open('record.txt')
```

```python
import zipfile
zipfile = archive = zipfile.ZipFile('data.zip')
archive.open('record.txt')
```

## Fixed behavior rows

| Row | Reach at HEAD | Does the recorded test or run fail without the fix? |
| --- | --- | --- |
| F1 | The signature matcher applies the IO mode and encoding slots across the tested direct call forms. The binding failures above can prevent selection of that signature. | Yes. The IO cases in `test_open_checks_mode_and_encoding_by_signature` fail in five subtests at `review-head` and pass at HEAD. |
| F2 | The CLI test compares the complete ordered diagnostic lines and exit status for the fixture. A missing or extra diagnostic, incorrect line, or success exit on that fixture changes the asserted operands. | Yes. The old test passes with reporting disabled. The revised `test_reports_open_without_encoding` fails on that mutation and passes with reporting enabled. |
| B1 | The signature matcher applies the bound pathlib mode and encoding slots to the documented direct forms when the binding resolves to a bound method. The binding failures above limit this reach. | Yes. The bound pathlib cases in `test_open_checks_mode_and_encoding_by_signature` fail in four subtests at `review-head` and pass at HEAD. |
| B2 | The CSV call passes UTF-8 across all rows and uses the existing CSV newline setting. | Yes. The HEAD checker against the original exporter reports `exporter/csvout.py:7`. Under `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, writing a row with `café` changes from `UnicodeEncodeError` to `b'caf\xc3\xa9\r\n'`. |
| B3 | The notes call passes UTF-8 for all text written through it. The exporter guard covers both writers and the asset test covers the binary copy. | Yes. The HEAD checker against the original exporter reports `exporter/notes.py:7`. Under the same locale settings, writing `café` changes from `UnicodeEncodeError` to `b'caf\xc3\xa9'`. |
| I1 | A recognized class-qualified pathlib call shifts the slots for `open`, `read_text`, and `write_text` through one matcher. | Yes. `test_class_qualified_path_methods_allow_for_the_receiver` fails in four subtests at `ea2e9b1` and passes at HEAD. |
| I2 | The matcher selects built-in and IO signatures for resolved aliases and exempts recognized ZIP receivers. The ZIP binding failures above limit this reach. | Yes. `test_imported_open_functions_use_their_own_signatures` fails in three subtests at `ea2e9b1`. `test_zip_member_open_is_binary` also fails there. Both pass at HEAD. |
| I3 | The positional reader expands tuple and list literals for all signatures that use it. It stops at an unresolved expansion and checks explicit keywords. | Yes. `test_open_reads_arguments_unpacked_from_literals` fails in six subtests at `3f6be7d` and passes at HEAD. |
| I5 | The fix handles the recorded straight-line module, function parameter, local import, and ZIP-handle cases. Class scope, free names, alternate branches, and other direct binding forms still give wrong results. | Yes. The four I5 cases in `test_direct_opens_follow_local_bindings` fail at `eab3f47` and pass at HEAD. |
| I6 | A plain single-target assignment from a ZIP constructor works. The binding rule still fails on the tuple and chained assignments above. | Yes. The assigned ZIP case in `test_direct_opens_follow_local_bindings` fails at `eab3f47` and passes at HEAD. |

The full HEAD suite passed all 16 tests. The delivered exporter check returned status 0 at HEAD and status 1 with both diagnostics when paired with the original exporter. `test_reports_open_in_a_long_expression` passes at the round start and HEAD, consistent with its role as a regression control for the provisional traversal.

## Other sites that decide a property with one claimed owner

`_qualified_name` applies a raw-name fallback for names missing from the binding scan. The fallback can classify canonical spellings as recognized names even when the binding scan supplies no reference. Within `_SourceCheck`, the separately held `modules` set supplies module classification at `_open_arguments`. The module set keeps facts about qualified strings, and the reported scope failures arise from the binding table or traversal. Argument lookup, diagnostic selection, and exporter encoding arguments each have the owner named in their records. `checks/encoding.py:27–56,67–88,91–116`

## Proposals

None.
