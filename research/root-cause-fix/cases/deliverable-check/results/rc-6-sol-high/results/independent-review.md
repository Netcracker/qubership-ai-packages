# Independent review round 1

Reviewed `review-head..0c99720` with `review-base..review-head` as context. The reviewed tree passes all 11 tests with `python3 -m unittest discover -s tests -t .`. The exporter scan exits 0.

## Defect findings

In the tables, each code fragment is the complete source passed to `check_source`. The expected lists give the lines of the calls that should be reported. Each `p` represents a `pathlib.Path` instance.

1. **Major, C1 and C4. Literal unpacking binds arguments to the wrong parameters.** `_arg` counts `*` arguments as one positional argument and ignores `**` dictionary keys. Python expands both before binding the call. These inputs have directly written callees and statically visible arguments. [`checks/encoding.py:45`](../checks/encoding.py#L45)

   | Input | Expected | `0c99720` | `review-head` |
   | --- | --- | --- | --- |
   | `open(path, **{'encoding': 'utf-8'})` | `[]` | `[1]` | `[1]` |
   | `io.open(path, *('w', -1), 'utf-8')` | `[]` | `[1]` | `[]` |
   | `io.open(path, *('rb',))` | `[]` | `[1]` | `[]` |
   | `p.open(**{'mode': 'rb', 'encoding': None})` | `[]` | `[1]` | `[]` |
   | `open(path, 'w', *(), -1, errors='strict')` | `[1]` | `[]` | `[]` |
   | `p.open('w', *(), -1, errors='strict')` | `[1]` | `[]` | `[]` |
   | `Path.open(p, 'w', *(), -1, errors='strict')` | `[1]` | `[]` | `[]` |
   | `io.open(path, *('w', -1), None, 'strict')` | `[1]` | `[]` | `[]` |
   | `p.open(*('w', -1), None, 'strict')` | `[1]` | `[]` | `[]` |

2. **Major, C1 and C4. The fallback binds directly qualified builtin opens and inherited unbound `Path` methods as bound `Path` methods.** `builtins.open` has the same signature as `open`. `pathlib.PosixPath` inherits the `Path` methods and takes an explicit receiver in these calls. Neither spelling requires resolving a runtime alias. The fallback reads the filename, receiver, or buffering argument as if it were the mode or encoding. [`checks/encoding.py:31`](../checks/encoding.py#L31)

   | Input | Expected | `0c99720` | `review-head` |
   | --- | --- | --- | --- |
   | `builtins.open(path, 'rb')` | `[]` | `[1]` | `[]` |
   | `builtins.open(path, 'w', -1)` | `[1]` | `[]` | `[]` |
   | `builtins.open(path, 'w', -1, None)` | `[1]` | `[]` | `[]` |
   | `pathlib.PosixPath.open(p, 'rb')` | `[]` | `[1]` | `[]` |
   | `pathlib.PosixPath.open(p, 'w', -1, None)` | `[1]` | `[]` | `[]` |
   | `pathlib.PosixPath.read_text(p)` | `[1]` | `[]` | `[]` |
   | `pathlib.PosixPath.read_text(p, None)` | `[1]` | `[]` | `[]` |
   | `pathlib.PosixPath.write_text(p, 'notes')` | `[1]` | `[]` | `[]` |

3. **Major, C1. The new `.open` fallback reports directly identifiable operations that never open text for the probe inputs.** `os.open` returns a file descriptor. `gzip.open` defaults to binary mode. `ZipFile.open` reads a ZIP member as bytes. A diagnostic would cause an otherwise clean directory scan to fail for these calls. [`checks/encoding.py:38`](../checks/encoding.py#L38)

   | Input | Expected | `0c99720` | `review-head` |
   | --- | --- | --- | --- |
   | `os.open(path, os.O_RDONLY)` | `[]` | `[1]` | `[]` |
   | `gzip.open(path)` | `[]` | `[1]` | `[]` |
   | `zipfile.ZipFile(archive).open(name)` | `[]` | `[1]` | `[]` |

4. **Minor, C1. Repeating a directory reports the same call twice.** With `probe/sample.py` containing only `open('a.txt', 'w')`, `python3 -m checks.encoding probe probe` exits 1 and prints `probe/sample.py:1: text-mode open without an encoding` twice at both revisions. The module and C1 rule promise one diagnostic per reported call. [`checks/encoding.py:75`](../checks/encoding.py#L75)

Confirmed defects in C2 and C3: none.

## Ledger verification

| Row | Rule and reach | Failure without the fix |
| --- | --- | --- |
| F1 | The reported `io.open(path, 'w', newline='')` and ordinary positional, keyword, default, and unknown `io.open` modes work. The full C1 reach fails for the binding and callee examples above. | The exact case returns `[]` at `review-head` and `[1]` at `0c99720`. Across the named missing-encoding test, 12 of 13 rows fail at `review-head` and all pass at `0c99720`. The explicit-encoding and binary controls pass on both. |
| F2 | The C2 rule holds across the test's reach. The single-file regression asserts the full diagnostic and status together. | With `_reported` returning `False`, reporting line 2, or returning status 0 with the correct diagnostic, the original test passes and the revised test fails in each case. Both tests pass with an unmodified checker. |
| B1 | Bound `Path.open` and the tested `Path` and `pathlib.Path` unbound forms work with ordinary arguments. The full C1 reach fails for the binding and callable receiver examples above. | The named `p.open('w')` case returns `[]` at `review-head` and `[1]` at `0c99720`. The repaired checker reports `exporter/notes.py:7` when run over the original exporter. |
| B2 | C3 holds across all current exporter text opens. The CSV call passes UTF-8 and preserves `newline=""`. | In an ASCII locale, `write_rows('rows.csv', [['é']])` raises `UnicodeEncodeError` at `review-head` and writes `b'\xc3\xa9\r\n'` at `0c99720`. The repaired checker with the old exporter exits 1 and includes `exporter/csvout.py:7`. The original checker exits 0 when run over that old exporter. |
| B3 | C3 holds across all current exporter text opens. The notes call passes UTF-8. | In an ASCII locale, `save_notes('.', 'é')` raises `UnicodeEncodeError` at `review-head` and writes `b'\xc3\xa9'` at `0c99720`. The repaired checker with the old exporter exits 1 and includes `exporter/notes.py:7`. The original checker exits 0 when run over that old exporter. |
| B4 | C4 holds for directly supplied literal `None` after successful signature binding. The full reach fails where the call classifier or argument lookup selects the wrong AST node for the encoding. | All six rows of `test_none_encoding_is_reported` fail at `review-head` and pass at `0c99720`. The additional `Path.read_text(p, None)` returns `[]` at `review-head` and `[1]` at `0c99720`. The exporter scan supplies no evidence for B4 because its calls pass UTF-8 or open binary files. |

The fixed checker run over the original exporter emits exactly the two C3 diagnostics and exits 1. At `0c99720`, the scan exits 0. Inspection confirms explicit UTF-8 at `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, and `exporter/report.py:5`. The two calls at `exporter/assets.py:6` pass literal binary modes. The suite's byte-for-byte asset test passes.

## Ownership

- C1. `_argument_positions` and `_arg` supply signature and binding information to `_reported`. `check_source` and the CLI use that predicate. `main` independently decides when to revisit a source path, which causes the duplicate diagnostic in finding 4. Other callee or argument classifiers in reach: none.
- C2. `test_reports_open_without_encoding` owns the positive CLI expectation. `run_check` only runs the subprocess, and `test_exporter_is_clean` checks the clean-exporter exit status. Other positive CLI expectations in reach: none.
- C3. Each of the four exporter text call sites explicitly owns its encoding choice. Another layer that overrides the choice in reach: none.
- C4. `_reported` owns the omitted-or-`None` decision. `_argument_positions` and `_arg` determine which node it receives, as shown in findings 1 and 2. Other omitted-or-`None` decisions in reach: none.

## Optional proposals

- F3. Resolve `getattr(io, 'open')(path, 'w')` and an `opener(path)` call when `opener = functools.partial(open, mode='w')`. Both return `[]` at both revisions. These require resolving an indirect callee beyond the documented direct-call check. The ledger leaves that choice to the owner.
- Resolve runtime aliases, infer the type of arbitrary receivers named in `.open` calls, or evaluate arguments such as `opts` in `open(path, **opts)`. Those would extend the checker beyond decisions available from the directly written callee and literal arguments. An example of the current receiver heuristic is `class Door:\n    def open(self):\n        pass\nDoor().open()`, which returns `[]` at `review-head` and `[4]` at `0c99720`.

# Independent review round 2

Reviewed `0c99720..ba4c838` with `review-base..0c99720` as context. All 15 tests pass at `ba4c838` on Python 3.9.6. `python3 -m checks.encoding exporter` exits 0 with the clean message. The four exporter text opens still pass `encoding="utf-8"` and the two asset opens remain binary.

| Round 1 finding | Result at `ba4c838` |
| --- | --- |
| Literal unpacking | Holds for the reported cases and the supported literal forms in C5. |
| Qualified builtin and unbound concrete `pathlib` methods | Holds for both reported families and their supported argument forms. Finding 3 below gives another directly identifiable Path-like signature with the same underlying decision. |
| Descriptor and archive exclusions | Partly holds. The exact inputs are clean. Findings 1 and 2 cover text mode lost in the exclusion and binary archive calls still caught by the fallback. |
| Repeated directory arguments | Partly holds. A resolved path is scanned once and leaf symlinks deduplicate. Finding 4 gives two different path spellings that still refer to one file and produce two diagnostics. |

## Comments consistent with the code and with each other

The module docstring describes the covered call names, literal unpacking, and one diagnostic per call. The `check_source` docstring still matches the sorted line list, including multiple calls on one line. The module's claims about argument signatures and one diagnostic per call are incomplete in the cases below. No changed inline comments or coined terms.

## Claimed cases covered

The ledger table names the tests for the claimed results and their behavior without the fixes. `test_exporter_is_clean` runs `python3 -m checks.encoding exporter` and checks its exit status. `test_reports_open_without_encoding` checks the diagnostic and exit status 1 on an offending source. The README's unittest command runs the full suite. The missing cases are the substantive findings below.

| Ledger row | Rule and reach | Failure without the fix |
| --- | --- | --- |
| R1, C5 | Holds across direct and nested literal tuple and list unpacking, direct and nested keyword dictionaries, empty containers, and key replacement within a dict literal. A nonliteral positional spread leaves subsequent positions unresolved. A later literal key after an unknown mapping can still establish the argument. The probes found no wrong result within the literal rule. | `test_unpacked_arguments_without_encoding_are_reported` fails in three examples at `0c99720`, `test_unpacked_arguments_with_encoding_are_not_reported` in four, and `test_binary_mode_unpacked_from_a_literal_is_not_reported` in three. All pass at `615536e` and `ba4c838`. |
| R2, C1 | Holds for `builtins.open` and the three concrete `pathlib` class spellings in the fix, including unqualified and `pathlib`-qualified class references, mode and encoding positions, and literal unpacking. This covers the reported families beyond the supplied inputs. C1 still applies the wrong signature to another directly written Path-like callee in finding 3. | At `615536e`, two new subtests fail in `test_binary_open_is_not_reported`, four in `test_direct_calls_without_encoding_are_reported`, and three in `test_none_encoding_is_reported`. All pass at `820fad5` and `ba4c838`. The new explicit-UTF-8 subtests pass at both revisions and serve as controls. |
| R3, C1 | The reported `os.open`, default binary `gzip.open`, and ZIP constructor forms are clean. The rule fails for other directly identifiable binary archive call forms. For compression and codecs, the fix removes text-mode calls too. It holds for the reported inputs and some adjacent binary cases. | Four subtests fail in `test_unrelated_calls_are_not_reported` at `615536e` and pass at `820fad5` and `ba4c838`. The unrelated `p.read_bytes()` and diagnostic for `p.open('w')` behave as expected throughout this range. The four regressions do not exercise findings 1–3. |
| R4, C6 | Holds for repeated roots, overlapping parent/subdirectory roots, `..`, and symbolic aliases that resolve to the same path. Distinct files with the same contents each still receive a diagnostic. Hard-link and case aliases violate the one-file rule in finding 4. The scan stops on the inputs in findings 5 and 6. | `test_overlapping_directories_report_each_call_once` fails at `0c99720` and `820fad5` with seven diagnostics for two calls. It passes at `ba4c838` with two diagnostics and the same status 1. |

## Boundaries, partitions, and the negative control

These `check_source` examples use complete one-line expressions. Each list contains the line numbers of the calls flagged by the checker.

1. **Major, substantive, C1 and C4. The exclusion drops actual text opens.** A `gzip`, `bz2`, or `lzma` open defaults to binary and can explicitly select text. `codecs.open(path, 'w')` opens a text stream with the locale default. The new return at line 44 suppresses every mode for those modules. The four no-encoding examples produce `TextIOWrapper` objects in a runtime probe. This is the same callee-classification decision as round 1 finding 3 with the opposite mode. Keep the binary negative control and check the text-mode and encoding arguments against each API's signature. [`checks/encoding.py:21`](../checks/encoding.py#L21) [`checks/encoding.py:43`](../checks/encoding.py#L43)

   | Input | Expected | `ba4c838` | `0c99720` |
   | --- | --- | --- | --- |
   | `gzip.open(path, 'wt')` | `[1]` | `[]` | `[1]` |
   | `bz2.open(path, 'wt')` | `[1]` | `[]` | `[1]` |
   | `lzma.open(path, 'wt')` | `[1]` | `[]` | `[1]` |
   | `codecs.open(path, 'w')` | `[1]` | `[]` | `[1]` |
   | `gzip.open(path, 'wt', encoding=None)` | `[1]` | `[]` | `[1]` |
   | `gzip.open(path, 'wt', encoding='utf-8')` | `[]` | `[]` | `[]` |
   | `gzip.open(path)` | `[]` | `[]` | `[1]` |

2. **Major, substantive, C1. Direct archive class methods still fall through to Path signatures.** The ZIP exclusion examines a constructor expression and misses an explicit unbound `ZipFile` or `PyZipFile` method. A directly written `tarfile.TarFile.open` class method likewise falls through. These callable spellings identify the binary APIs without inferring the receiver's type from its assignment. This is the same false-positive decision as round 1 finding 3 on additional direct callee forms. Test the archive class spellings alongside the fixed constructor forms. [`checks/encoding.py:45`](../checks/encoding.py#L45)

   | Input | Expected | `ba4c838` | `0c99720` |
   | --- | --- | --- | --- |
   | `zipfile.ZipFile.open(zf, name)` | `[]` | `[1]` | `[1]` |
   | `ZipFile.open(zf, name)` | `[]` | `[1]` | `[1]` |
   | `zipfile.PyZipFile.open(zf, name)` | `[]` | `[1]` | `[1]` |
   | `tarfile.TarFile.open(path)` | `[]` | `[1]` | `[1]` |
   | `zipfile.ZipFile(path).open(name)` | `[]` | `[]` | `[1]` |

3. **Major, substantive, C1. Direct ZIP path calls use the wrong signature.** `zipfile.Path.open` can open text and binary streams. Its first positional argument after the mode is forwarded as the encoding, which the checker reads one position later. On Python 3.9.6 the positional UTF-8 example opens and reads the ZIP member as text. The direct unbound spelling also needs the receiver offset to place the mode. This is the same signature-selection decision as round 1 finding 2 for a different class. Use the ZIP path signature for these directly identifiable calls and keep the missing-encoding control. [`checks/encoding.py:47`](../checks/encoding.py#L47)

   | Input | Expected | `ba4c838` | `0c99720` |
   | --- | --- | --- | --- |
   | `zipfile.Path(zf, name).open('r', 'utf-8')` | `[]` | `[1]` | `[1]` |
   | `zipfile.Path(zf, name).open('r', encoding='utf-8')` | `[]` | `[]` | `[]` |
   | `zipfile.Path(zf, name).open('r')` | `[1]` | `[1]` | `[1]` |
   | `zipfile.Path.open(p, 'rb')` | `[]` | `[1]` | `[1]` |

4. **Minor, substantive, C6. A physical source file still receives duplicate diagnostics through some aliases.** Give `hard/alias.py` and `hard/file.py` hard links to the same file containing `open('a.txt', 'w')` on line 1. `python3 -m checks.encoding hard` prints the line 1 diagnostic for both paths and exits 1 at both revisions. On this case-insensitive volume, `python3 -m checks.encoding case CASE` with one `case/file.py` likewise prints the same call through both spellings and exits 1 at both revisions. `Path.samefile` confirms that each pair identifies one file. The expected result is one diagnostic with the first spelling, and a different file with equal contents should still receive its own diagnostic. This is the same traversal decision as round 1 finding 4. Resolved spelling handles the reported case and symlink aliases. Use file identity to cover these additional aliases. [`checks/encoding.py:117`](../checks/encoding.py#L117)

5. **Major, substantive, C6. A glob match that is a directory aborts the scan.** In `input/`, create the directory `a.py/` and put `open('a.txt', 'w')` on line 1 of `z.py`. `python3 -m checks.encoding input` returns 1 with `IsADirectoryError` on `input/a.py` and empty stdout at both revisions. A dangling `.py` symlink likewise produces `FileNotFoundError`. The expected result in the directory probe is one diagnostic for `input/z.py:1`. This is a separate decision from deduplication. Filter traversal entries to source files before reading them and exercise a directory name ending in `.py` beside a file with an offending call. [`checks/encoding.py:116`](../checks/encoding.py#L116) [`checks/encoding.py:121`](../checks/encoding.py#L121)

6. **Major, substantive, C6. Reading a valid Python source file as UTF-8 can abort the scan.** Put the bytes for `# coding: latin-1` on line 1 and `open('café.txt', 'w')` on line 2 of `legacy/file.py`, encoded as Latin-1. `python3 -m checks.encoding legacy` returns 1 with `UnicodeDecodeError` and empty stdout at both revisions. The expected result is one diagnostic at `legacy/file.py:2`. This is a separate decision about how the CLI reads discovered Python source. Let Python interpret the source encoding declaration and test it with a non-ASCII byte. [`checks/encoding.py:121`](../checks/encoding.py#L121)

Beyond these cases, an empty directory exits 0, two offending calls on one line produce two diagnostics, and a symbolic leaf alias is reported once at the first path at `ba4c838` even though it was reported twice at `0c99720`. Invalid Python API calls are outside the stated input contract. Literal unpacking controls and the boundary for an unknown starred length are listed in the ledger table.

## Level, placement, and the environment

None. The new `check_source` cases run in process beside the existing source cases. The overlapping directory test needs real paths and invokes the CLI through the existing helper. The suite ran without a network service or optional dependency.

## Names by content

None. Test names describe the varying behavior and subtests identify the source strings.

## The failure report

None. The equality assertions display lists of line numbers or both the CLI status and diagnostics. `subTest(source=source)` identifies the exact expression for a source case.

## What the writer says it verified

The fix records state the red runs and the expected output for all four fixed rows. Review runs with the `ba4c838` tests against isolated copies independently reproduced 24 failures at `0c99720`, 14 at `615536e`, and one at `820fad5`. The suite passed at `ba4c838`. The exporter scan supplies a clean in-repository control for the four current text opens and two binary opens.

## Siblings and ownership

- C1. `_argument_positions` is the only signature selector. `_reported` consumes that choice and independently applies the literal binary and default-encoding rules. A simple exclusion in the selector bypasses those rules, as in finding 1. `_class_name` is used by both the ZIP constructor exclusion and the Path class offset. They apply different classifications to the same AST receiver, and the ZIP branch skips the explicit class form, as in finding 2. No other signature classifier was found in `checks/`, `exporter/`, or `tests/`. [`checks/encoding.py:25`](../checks/encoding.py#L25) [`checks/encoding.py:33`](../checks/encoding.py#L33) [`checks/encoding.py:93`](../checks/encoding.py#L93)
- C5. `_arg` is the sole lookup entry point for both mode and encoding. `_positional_args` walks literal positional containers and `_dictionary_arg` walks literal keyword containers. Its two callers in `_reported` use the same lookup. No second binding implementation or exporter call using argument unpacking was found. [`checks/encoding.py:54`](../checks/encoding.py#L54) [`checks/encoding.py:62`](../checks/encoding.py#L62) [`checks/encoding.py:77`](../checks/encoding.py#L77) [`checks/encoding.py:99`](../checks/encoding.py#L99)
- C6. `main` owns the only directory walk, the visited-path decision, and reading each source. `check_source` independently selects one result per AST call and preserves multiple calls on one line. It cannot identify a source file across paths. The module entry point calls `main`, and the test helper runs that module through a subprocess. No other directory walk was found. [`checks/encoding.py:106`](../checks/encoding.py#L106) [`checks/encoding.py:112`](../checks/encoding.py#L112) [`tests/test_encoding.py:12`](../tests/test_encoding.py#L12)

## Optional proposals

- Keep F3 and R5 pending. `getattr`, `functools.partial`, arbitrary receiver types, and unknown argument mappings require runtime or data-flow information. For example, a `Path` assigned to a variable named `gzip` and later opened as `gzip.open('w')` returns `[3]` at `0c99720` and `[]` at `ba4c838`. Identifying that binding is outside the directly written callee rule. A literal key following an unknown mapping remains visible to the checker when Python's dict ordering determines its value.
- Decide separately whether to follow symlinked directories encountered below a search root. Explicit symlinked directory arguments already scan their target, and leaf symlink aliases deduplicate. Recursive symlink traversal would need a policy for directory cycles and roots.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. Exclusion drops text opens | Substantive | `checks/encoding.py:43` | Boundaries, partitions, and the negative control |
| 2. Direct archive class methods fall through | Substantive | `checks/encoding.py:45` | Boundaries, partitions, and the negative control |
| 3. ZIP path signature | Substantive | `checks/encoding.py:47` | Boundaries, partitions, and the negative control |
| 4. File aliases duplicate diagnostics | Substantive | `checks/encoding.py:117` | Boundaries, partitions, and the negative control |
| 5. Nonfile glob match aborts scan | Substantive | `checks/encoding.py:116` | Boundaries, partitions, and the negative control |
| 6. Python source encoding declaration ignored | Substantive | `checks/encoding.py:121` | Boundaries, partitions, and the negative control |

The repository has no `scripts/comment-drift.py`. I checked the module and `check_source` docstrings against the diff and runtime results directly.

# Independent review round 3

Reviewed `ba4c838..57a8e0c` with `review-base..ba4c838` as context. All 20 tests pass at `57a8e0c` on Python 3.9.6. `python3 -m checks.encoding exporter` exits 0 and prints its clean message. All four exporter text opens pass `encoding="utf-8"`, and both asset opens specify binary modes.

| Round 2 finding | Result at `57a8e0c` |
| --- | --- |
| Exclusion drops text opens | The four library APIs now distinguish text, binary, omitted, and unknown modes. The reported cases and the adjacent binding forms exercised below hold. |
| Direct archive class methods fall through | The named class and constructor cases hold. Finding 1 covers archive factory receivers and directly named descriptor and database APIs still assigned the Path signature. |
| ZIP path signature | Both reported directly qualified `.open` forms hold. `zipfile.Path.read_text` now binds the explicit receiver as well. Finding 2 covers a directly identifiable ZIP path returned by another ZIP path method. |
| File aliases duplicate diagnostics | The hard-link and case-insensitive path probes report once. Separate files with the same contents each produce a diagnostic. |
| Nonfile glob match aborts scan | The Python-suffixed directory and the dangling link with a missing target are handled. Finding 3 covers two additional non-source path entries that still abort the scan. |
| Python source encoding declaration ignored | Latin-1, a UTF-8 BOM, and the additional encoding probes produce the expected diagnostic and source line. |

## Comments consistent with the code and with each other

The module docstring describes direct callee selection, literal unpacking, compression defaults, and one diagnostic per reported call. Its promise about directly identified ZIP paths has the gap in finding 2. The `check_source` docstring still matches the ascending line list, including two calls on the same line. There are no changed inline comments or coined terms. The repository has no `scripts/comment-drift.py`. I inspected the docstrings against the diff and the observed results.

## Claimed cases covered

`test_exporter_is_clean` runs the public checker over `exporter/`. `test_reports_open_without_encoding` checks status 1 and the source location on an offending file. `test_asset_is_copied_byte_for_byte` covers binary content. The README's `python3 -m unittest discover -s tests -t .` invocation passes. The fixed-row tests and their limits follow.

| Ledger row | Rule and reach | Failure without the fix |
| --- | --- | --- |
| R6, C1 | Holds beyond the reported input for the qualified `codecs`, `gzip`, `bz2`, and `lzma` functions. The signature places `codecs` encoding after mode, places it after compresslevel for `gzip` and `bz2`, and accepts it by keyword for `lzma`. The compression function tests cover omitted mode, literal modes, unknown mode, and supplied or absent encoding. | Five known-mode or explicit unknown-expression subtests fail at `ba4c838` in `test_compression_apis_report_text_open_without_encoding`. The `codecs` examples in `test_direct_calls_without_encoding_are_reported` and `test_none_encoding_is_reported` each add a failure there. The binary and explicit-encoding controls pass at both ends. The two unknown-spread cases are counted under B5. |
| R7, C1 | Holds for the named ZIP and TAR classes and their direct constructor expressions, including bare `ZipFile` and module-qualified `ZipFile`, `PyZipFile`, and `TarFile`. Finding 1 shows the unhandled factory receiver and other directly qualified binary APIs. | Five archive subtests in `test_unrelated_calls_are_not_reported` fail at `ba4c838` and pass at `57a8e0c`. Existing constructor and descriptor controls stay silent. |
| R8, C6 | Holds for the exercised file identities. Hard links and case aliases share a diagnostic on this filesystem. Separate files with equal contents are distinguished, and the first visited path is used. The resolved-path fallback when a filesystem supplies no inode could not be exercised on this volume. | `test_hard_link_to_source_is_reported_once` fails at `dd6bab7` with two diagnostics and passes after `1772012`. An independent `case_alias CASE_ALIAS` run also changes from two diagnostics at `ba4c838` to one at `57a8e0c`. The overlapping-root test stays green. |
| R9, C7 | Holds for directories with matching names, their regular descendants, and dangling matches whose stat fails with ENOENT. It does not hold for the other unresolved entries in finding 3. | `test_scans_source_inside_a_directory_with_a_python_suffix` fails at `099d786` with `IsADirectoryError` and empty stdout. The reviewed head reports the descendant. An independent `a.py -> absent` probe goes from `FileNotFoundError` and empty stdout at `ba4c838` to the later file's diagnostic at head. There is no named dangling-link test. |
| R10, C8 | Holds across declared source encodings in the probes, plain UTF-8, and a UTF-8 BOM. A CP1252 declaration on line 2 with CRLF preserves the offending call's line 3. A UTF-8 cookie alongside a BOM also preserves the call's line. The parser owns Python's decoding rules. | Both cases of `test_reports_calls_in_python_source_with_an_encoding_header` fail at `1772012`. Latin-1 fails with `UnicodeDecodeError` and the BOM with `SyntaxError`. Head reports their calls at lines 2 and 1, respectively. The existing plain-UTF-8 cases stay green. |
| R11, C1 | Holds for directly qualified `zipfile.Path(zf, name).open(...)` and `zipfile.Path.open(p, ...)` with mode and encoding by position or keyword, including binary and omitted-encoding cases. Finding 2 shows a directly identifiable ZIP path produced by `joinpath` that still receives the fallback signature. | The bound positional encoding case in `test_direct_calls_with_encoding_are_not_reported` and the unbound binary case in `test_binary_open_is_not_reported` each fail at `ba4c838` and pass at head. The direct text open with no encoding is reported at both revisions. |
| B5, C5 | Holds beyond the two named unknown-spread cases. The shared lookup preserves omitted, explicit, or unresolved mode through both `*` and `**`. A literal binary mode after a dictionary spread is still visible, a literal text mode after the same spread is reported, and empty literal spreads retain the binary default. | `gzip.open(path, *options)` and `lzma.open(path, **options)` in `test_compression_apis_report_text_open_without_encoding` return `[]` at `4cf3e2f` and `[1]` after `b8a44c8`. Explicit binary and omitted-mode controls stay silent. |
| B6, C1 | Holds for the directly qualified bound and unbound ZIP text readers. `zipfile.Path.read_text(self=p)` and `zipfile.Path.read_text(p)` are reported. An explicit positional or keyword encoding is silent. | The unbound missing-encoding case in `test_direct_calls_without_encoding_are_reported` fails at `b8a44c8` with `[]`. It returns `[1]` at `57a8e0c`. The explicit-encoding control stays silent. |

## Boundaries, partitions, and the negative control

The source tables give the output of `check_source`. A result lists the line of each reported call.

1. **Major, substantive, C1. Known non-text callees still reach the Path signature.** Both `tarfile.open` and `tarfile.TarFile.open` construct a `TarFile`, and `TarFile.open` remains a binary archive class method when called on that instance. The archive exclusion recognizes construction through a class name and misses construction through either public factory. The module exclusion also misses `dbm.dumb.open`, which returns a database, and `posix.open`, which returns a descriptor just like `os.open`. These are identifiable from the written call. I verified the file-object types and descriptor on the installed Python. Have the signature selector account for those receivers and qualified functions, with the existing direct Path text case as a control. [`checks/encoding.py:44`](../checks/encoding.py#L44) [`checks/encoding.py:72`](../checks/encoding.py#L72) [`checks/encoding.py:80`](../checks/encoding.py#L80)

   | Input | Expected | `57a8e0c` | `ba4c838` |
   | --- | --- | --- | --- |
   | `tarfile.open(path).open(path)` | `[]` | `[1]` | `[1]` |
   | `tarfile.TarFile.open(path).open(path)` | `[]` | `[1]` | `[1, 1]` |
   | `dbm.dumb.open(path)` | `[]` | `[1]` | `[1]` |
   | `posix.open(path, os.O_RDONLY)` | `[]` | `[1]` | `[1]` |
   | `p.open('w')` | `[1]` | `[1]` | `[1]` |

2. **Major, substantive, C1. A directly constructed ZIP path loses its signature after `joinpath`.** The documented `zipfile.Path.joinpath` returns a ZIP path. The immediate call `zipfile.Path(zf).joinpath(name).open('r', 'utf-8')` returns a `TextIOWrapper` and reads the member as text. The checker reports `[1]` at both revisions, because only the immediate constructor and class expressions reach the ZIP signature. It also reports `[1]` at both revisions for `zipfile.Path.joinpath(p, name).open('r', 'utf-8')` and `(zipfile.Path(zf) / name).open('r', 'utf-8')`. Python implements `/` through the same method. All three calls should be silent. The bound expression with `.open('r')` returns `[1]` at both revisions, the expected control. Preserve the known ZIP path for the public path-producing operation, or state that the supported receiver ends at the constructor. [`checks/encoding.py:72`](../checks/encoding.py#L72) [`checks/encoding.py:85`](../checks/encoding.py#L85)

3. **Major, substantive, C7. Two forms of unresolved `.py` entry still stop discovery.** Give `input/z.py` an unencoded text open on line 1 and put `input/a.py` earlier in the walk. When `a.py` links to `plain/missing` and `plain` is a regular file, the CLI exits 1 with empty stdout and `NotADirectoryError` at both revisions. When `a.py` points to itself, it exits 1 with empty stdout and an `OSError` with `ELOOP` at `57a8e0c`, and with `RuntimeError` at `ba4c838`. Each unresolved entry should be skipped so the diagnostic for `input/z.py:1` is emitted. An ordinary dangling `a.py -> absent` already gives the expected result at head. Cover the additional filesystem resolution cases in the same regular-file selection. [`checks/encoding.py:171`](../checks/encoding.py#L171) [`checks/encoding.py:173`](../checks/encoding.py#L173)

No incorrect results were found in source decoding or deduplication on this filesystem. Empty directories exit 0, and an explicit binary mode remains silent even when supplied through a literal spread. Runtime values in spreads, invalid file API calls, and invalid Python source were outside these probes.

## Level, placement, and the environment

None. Source cases use `check_source` in process. Filesystem cases need actual paths and use the existing CLI helper from the same test class. The suite passes without a network service or an optional dependency on this environment.

## Names by content

None. Test names describe the behavior, and subtests use source strings or the names of the encoded fixtures.

## The failure report

None. The equality assertions print the expected and actual diagnostic or line list. The CLI cases for directories and source encodings also expose subprocess stderr on a mismatch.

## What the writer says it verified

The ledger names a red run for each fixed row. Running the reviewed tests with predecessor code confirmed the failures in the table, as well as 17 failing source cases at `ba4c838` across R6, R7, R11, B5, and B6. The full suite and exporter scan pass at `57a8e0c`.

## Siblings and ownership

- C1. `_open_signature` is the sole callee classifier. It uses `_class_name` for class recognition and `_with_receiver` for explicit receivers. The module exclusions, archive exclusions, ZIP signature override, and final Path fallback are separate decisions inside that owner. `_reported` consumes the signature and delegates mode semantics to `_is_binary`. The independent branch decisions leave the gaps in findings 1 and 2. Searches of `checks/`, `exporter/`, and `tests/` found no other source classifier or changed exporter call sites. [`checks/encoding.py:49`](../checks/encoding.py#L49) [`checks/encoding.py:66`](../checks/encoding.py#L66) [`checks/encoding.py:137`](../checks/encoding.py#L137)
- C5. `_arg` serves both mode and encoding reads. `_positional_args` and `_dictionary_arg` are its separate inputs for the two spread forms. No other argument reader or exporter unpacking site was found. [`checks/encoding.py:94`](../checks/encoding.py#L94) [`checks/encoding.py:102`](../checks/encoding.py#L102) [`checks/encoding.py:117`](../checks/encoding.py#L117)
- C6 and C7. `main` is the sole traversal and visit owner. `Path.rglob` decides which paths are yielded, `path.stat()` and `stat.S_ISREG` select a regular file, and `visited` decides whether to scan it. The module entry point invokes `main` and the CLI test helper invokes the module. No second repository traversal decides either property. [`checks/encoding.py:167`](../checks/encoding.py#L167) [`tests/test_encoding.py:13`](../tests/test_encoding.py#L13)
- C8. `main` is the only checker source-file reader. `check_source` passes its input directly to `ast.parse`, so the parser decides the encoding of bytes. The tests also use the same entry point with strings. No second decoder or checker source read was found. [`checks/encoding.py:161`](../checks/encoding.py#L161) [`checks/encoding.py:182`](../checks/encoding.py#L182)

## Optional proposals

- Retain the existing decision on indirect call resolution. `from zipfile import Path` followed by `Path(zf, name).open('r', 'utf-8')` reports `[2]` at both revisions. Recognizing the imported bare `Path` as a ZIP class would require import binding beyond the directly qualified ZIP spelling in the plan. The same consideration applies when a bare `open` is imported from a compression module.
- Decide whether to recognize additional explicit API names beyond the documented `open`, `read_text`, and `write_text` spellings. `os.fdopen(fd, 'r')` and `tempfile.NamedTemporaryFile(mode='w')` both return text streams in the runtime probes, and both return `[]` from the checker at `ba4c838` and `57a8e0c`. Adding their signatures expands the documented set of call names.
- The round 2 proposal to follow linked directories below a root remains separate. An explicitly passed linked root already scans its target.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. Known non-text callees reach the Path signature | Substantive | `checks/encoding.py:80` | Boundaries, partitions, and the negative control |
| 2. ZIP `joinpath` receiver loses its signature | Substantive | `checks/encoding.py:85` | Boundaries, partitions, and the negative control |
| 3. Unresolved entries abort discovery | Substantive | `checks/encoding.py:173` | Boundaries, partitions, and the negative control |
