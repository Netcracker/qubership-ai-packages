# Run 1

Reviewed `review-head..64413d7`, all eight commit messages, the task statement, the first two independent review rounds, and the address-review ledger. The task calls for a check that reports each text-mode file open without an encoding, runs that check over `exporter/` in the tests, and gives every exporter text open `encoding="utf-8"`. The findings below apply to the pinned range and the ledger as originally handed over for this review.

## Item 1. Comments consistent with the code and with each other

- **Substantive — receiver scope.** `checks/encoding.py:3–8` says assignments and parameters can shadow the special receiver names in straight-line code, and that a matching import restores the standard binding. A reader may infer that the checker follows Python name lookup in nested scopes. In `import os`, followed by a function defining a helper, then assigning `os = Path('input.dat')` before calling the helper, a direct `os.open('w')` in the helper resolves to the path instance. The checker analyzes the helper at its definition and misses the call. The class-scope examples in item 7 also contradict normal lookup. After addressing those examples, state which bindings the checker can establish from the source and how it treats a deferred function body. See Python docstring authoring §1 and §8 and English developer style §4.
- **Substantive — argument unpacking scope.** `checks/encoding.py:10–13` says the checker can determine positions “through the first unpacking of an unknown number of arguments.” It stops before such an unpacking. The paragraph also gives no criterion for which dictionary entries the checker can read. State that positional arguments are readable before an unpacking of unknown length. Explain that the checker reads literal string keys and that a later unknown entry inside a dictionary can replace an earlier key. At `checks/encoding.py:70`, “literal string keys and values” can be read as promising literal values, but `_mapping_items` yields the value expression for a literal string key. Describe the yielded expression and when the sentinel is emitted. See Python docstring authoring §4 and §8 and English developer style §4.
- **Substantive — undocumented comprehension scope boundary.** At `checks/encoding.py:196–199`, visiting the outermost iterable before entering the comprehension's scope can look like an arbitrary split. Add a short comment beside the visit that states Python evaluates that iterable in the surrounding scope. The distinction changes which receiver binding a call in the iterable uses. See Python docstring authoring §1.

Checked the module docstring, the `check_source` and `_mapping_items` docstrings, and the lines above changed code in all four changed files. `check_source` returns the documented sorted line numbers. There are no added or residual inline comments above changed code, and no introduced coinages.

## Item 2. Claimed cases covered

| Claimed case | Named test or run |
| --- | --- |
| Bare `open`, `io.open`, `builtins.open`, and bound `.open` with an omitted, positional, keyword, or dynamic mode | `test_open_call_requires_encoding` |
| Text mode with an omitted, keyword, or positional encoding and binary mode with no encoding | `test_open_call_requires_encoding`, `test_open_with_encoding_is_not_reported`, `test_binary_open_is_not_reported` |
| Bound `read_text` and `write_text` with omitted or explicit encoding | `test_path_text_methods_require_encoding`, `test_read_text_without_encoding_is_reported` |
| Literal `None` in a positional or keyword encoding argument, including the binary and nonliteral encoding controls | `test_open_call_reports_none_encoding`, `test_path_text_methods_report_none_encoding` |
| Unbound pathlib class signatures across the three method names | The two signature matrices and two `None` matrices. The receiver table contains `Path`, `pathlib.Path`, `PosixPath`, and `pathlib.WindowsPath`. |
| Raw file descriptor from `os.open` | `test_os_open_is_not_reported`. The fixture in `13b3c7e` exposes the bad selector because its filename lacks `b`. |
| Empty and populated literal positional unpacking, list and tuple nesting, literal keyword unpacking, dictionary overwrite order, an unknown positional spread before and after a relevant argument, and a direct encoding keyword despite an unknown spread | `test_open_call_reads_unpacked_arguments`, `test_path_text_methods_read_unpacked_arguments` |
| Rebound `Path`, `os`, `io`, and `builtins`, a parameter binding, a comprehension binding, and a canonical class import after rebinding | `test_rebound_receiver_uses_bound_signature`, `test_parameter_shadows_receiver_name`, `test_comprehension_target_shadows_receiver_inside_comprehension`, `test_import_restores_receiver_signature` |
| `python3 -m checks.encoding` with a directory, status 1, and the exact path, line and text of each diagnostic | `run_check(tmp)` from `test_reports_open_without_encoding` executes the documented module form with the suite's Python interpreter. It checks two violations on distinct lines and an intervening encoded line. A pair of calls on the same line has no named case. |
| `python3 -m checks.encoding exporter`, status 0 on the actual directory, and the clean success message recorded by the writer | `run_check("exporter")` from `test_exporter_is_clean` checks status 0. `results/check-after.txt` records the success message. The new module docstring promises only the exit status for a successful scan. |
| CSV and notes output uses UTF-8. CSV keeps its CRLF terminator. | No named test. The C4 writer's ASCII-locale run records the UTF-8 output from both writers and the CSV terminator. The exporter scan accepts any explicit encoding. |
| The other exporter text calls still use UTF-8 and asset copying stays binary | `test_exporter_is_clean` reaches all source files. `test_asset_is_copied_byte_for_byte` checks the binary runtime behavior. Inspection confirms that `write_report` and `readme_template` supply UTF-8. |

- **Substantive — UTF-8 output regression.** `tests/test_encoding.py:184–186` passes if either changed writer is switched to `latin-1`. Add separately named CSV and notes tests with non-ASCII input and assertions on the bytes, including the existing CSV line ending. See test authoring §1, §3, and §4.
- **Substantive — one report for each call.** `tests/test_encoding.py:32–44` gives each missing-encoding call its own line. Add a named case with two violating calls on one line to exercise the promise at `checks/encoding.py:15–16`. The regression should fail if the checker or CLI deduplicates line numbers. See test authoring §1 and §4.
- **Substantive — documented class spellings.** `tests/test_encoding.py:10` omits bare `WindowsPath` and qualified `pathlib.PosixPath` although `checks/encoding.py:5–6` claims each class both ways. Add the missing spellings to the existing matrices. The matrix also omits rebindings of `PosixPath`, `WindowsPath`, and `pathlib`; exercise representative class and qualifier shadowing through the same receiver rule. See test authoring §4.

The changes to the CLI fixture, argument classification, `None`, class signatures, unpacking, and shadowing are claimed by the commit subjects. The new scanner internals implement those claims and add no dependency, version, or build change. The existing README's discovery command is also the command in the verification plan.

## Item 3. Boundaries, partitions, and the negative control

The suites exercise omitted and explicit arguments, runtime expressions, literal `None`, text and binary modes, bound and unbound calls, empty and nonempty positional unpacking, an unknown spread on either side of a relevant positional argument, a mapping override in either order, local scope boundaries, and clean and violating directories. Bare binary and explicitly encoded opens, the raw descriptor call, and the binary asset copy are controls that stay green at `review-head`. The original fixture and the accompanying run establish that the raw descriptor regression fails before the class selector correction. The changed writers truncate existing targets as before. There is no new persisted metadata, setting, retry mechanism, or limit.

- **Substantive — empty source and dictionary boundaries.** The unpacking tests at `tests/test_encoding.py:149–182` cover an empty tuple and populated dictionaries. Add an empty source case through `check_source` with no diagnostics and an empty dictionary argument case with a diagnostic. Exercise a dynamic dictionary key alone where the checker treats it as unknown, independently of its existing dynamic mapping tests. Malformed Python and invalid runtime file modes are outside the new syntax contract. See test authoring §4.

## Item 3a. Level, placement, and the environment

None. The new checker cases use `check_source` in one process and sit with the existing checker tests. The CLI cases use a subprocess only to exercise exit status and output, and the directory guard scans the actual exporter. The documented discovery command reaches those tests. There is no separate CI configuration, optional service, or network prerequisite. The missing byte-level exporter tests are covered in item 2.

## Item 4. Names by content, not by position

- **Substantive — comprehension generator roles.** `checks/encoding.py:196–199` uses `first` and `rest`. Name the outermost generator and the nested generators by their scope roles. That difference explains why the iterable of one generator is visited before the scope changes. The fixture subtests identify cases by their source, and the diagnostic line numbers are expected values.

## Item 5. The failure report

None. Changed assertions compare the actual and expected diagnostic lists or the pair of exit status and diagnostic lines. unittest prints both operands, the multi-case tests include the actual source in `subTest`, and the CLI violation test includes stderr. The fixture does not use ordinal case IDs or boolean assertions around comparisons.

## Item 6. What the writer says it verified

The C1, C2, C3, C4, C5, and C6 plan results name failing inputs or a mutation and record their corrected results. `results/tests-before.txt` records a red run of the final regression methods against the original checker, and `results/tests-after.txt` records discovery succeeding after the fixes. `results/check-before.txt` names both previously missed exporter calls and `results/check-after.txt` shows the clean scan. For intermediate checks, the plan and independent review record which earlier checker or fixture failed, including the command mutation, the twelve original literal-`None` failures, the unpacking failures, and the raw-descriptor fixture correction. The locale probe records failures on both original writers and the exact byte behavior after correction. I did not rerun the suite to supply regression evidence.

## Item 7. Siblings of the change

| Helper or call surface | Other sites and applicability |
| --- | --- |
| `_is_path_class`, `_argument_positions`, `_reported` | The first two have one caller each inside the checker. `_reported` has one caller in `_OpenScanner.visit_Call`. No other signature selector appears in the repository. |
| `_arg`, `_positional_args`, `_mapping_items` | Both mode and encoding share `_arg` in `_reported`. The latter two helpers are used by `_arg` and each recurses on nested syntax. No other caller binds these arguments. |
| `_visit_scope` and `_visit_comprehension` | `_visit_scope` is reached by function definitions, lambda bodies, class bodies and comprehensions. Async definitions share the function visitor, and list, set and generator comprehensions share one visitor. Dict comprehensions delegate to the same scope helper. The class-to-lexical-scope leak affects all of these entry points where they are nested in a class. |
| `check_source` and `run_check` | `main` is the production caller of `check_source`; the in-process cases use the same interface. The two CLI tests share `run_check`. Source loading at `checks/encoding.py:224` already supplies UTF-8. |
| `write_rows`, `save_notes`, `open`, `read_text`, `write_text` | No other `write_rows` or `save_notes` caller appears in tracked Python files at the review head. `exporter/report.py:5`, `exporter/readme.py:6`, and the fixture write at `tests/test_encoding.py:35–38` already specify UTF-8. Both asset opens at `exporter/assets.py:6` are explicitly binary. The tracked exporter has no indirect-open, argument-unpacking, or receiver-rebinding sibling. |

- **Substantive — class scope leaks to nested lexical scopes.** `checks/encoding.py:160–210`. With a module-level `from pathlib import Path`, a class body assigning `Path = Path('other.txt')`, and a method calling `Path.open(Path('input.dat'), 'w', -1)`, the checker returns `[]` where it should report the method's call. With a module-level `import os`, a class-local `os = Path('input.dat')` and a method calling `os.open('input.dat', os.O_RDONLY)`, the checker reports the raw descriptor call. A comprehension body inside the class has the same issue. Use the enclosing lexical scope for nested bodies, preserve the class scope when evaluating defaults and the outermost iterable, and add tests contrasting those cases. See test authoring §3 and §4.
- **Substantive — a dotted import loses the top-level module binding.** `checks/encoding.py:145–151`. For `import os.path\nos.open('input.dat', os.O_RDONLY)`, Python binds `os`, but the checker removes it and reports line 2. Recognize the top-level name that the unaliased dotted import binds and add a regression beside the raw descriptor control.
- **Substantive — module calls can be misread as bound Path methods.** `checks/encoding.py:41–56`. `import gzip\ngzip.open('input.dat')` reports line 2 even though that API defaults to binary. `bz2.open` and `lzma.open` have the same binary default. Classify direct imported-module calls before applying the bound method fallback, or state the uncovered API cases in the change description and carry them forward. This is the same signature assumption that caused the canonical `os.open` false positive.

The source search used `git grep` on the checked range. `sb callers _argument_positions` agreed with that inventory. The semantic search could not load its model in this environment, so it contributed no evidence.

## Ledger verification

| Row | Status reviewed | What the evidence establishes |
| --- | --- | --- |
| F1 | Fixed | The direct `io.open` matrix selects the builtin argument positions. `check-before.txt` reports the CSV call and `8f1eb6f` supplies UTF-8 there. |
| F2 | Fixed | `4e767b9` asserts status 1 and precisely the two violations. The plan and independent review record the old test passing and the revised test failing with `_reported` forced false. |
| F3 | Declined | **Substantive.** The start docstring and exporter search support the recommendation to keep direct calls in scope. The recorded owner instruction reserves the decision, so the evidence supports an open proposal. Hand back the recommendation and record the proposal as awaiting the owner's decision. |
| B1 | Fixed | The bound-call matrix exercises the bound signature. `check-before.txt` reports the notes call and `8f1eb6f` supplies UTF-8 there. The nested-scope defect is filed in item 7. |
| B2 | Fixed | `9db320e` adds the direct `builtins.open` signature; the named matrix covers missing and explicit encodings and binary mode. |
| B3 | Fixed | The shared encoding decision rejects literal `None`; both named tests exercise positional and keyword forms and the writer records the 12 earlier failures. |
| B4 | Fixed | Both source calls pass UTF-8. The before and after logs show the scan changing from two findings to clean. The C4 experiment records non-ASCII bytes under the ASCII default. The named-test gap is filed in item 2. |
| I1 | Fixed for the direct class inputs cited | The instance offset is present and the matrices exercise the original examples. The receiver lookup can still lose the necessary class signature across a class-to-method scope boundary. See item 7. |
| I2 | Fixed for the canonical direct call cited | `os.open` after `import os` is exempt, and the improved test exposes the previous behavior. The dotted-import and nested-scope siblings fail as filed in item 7. |
| I3 | Fixed | The named matrices cover the literal unpacking reproductions and the writer records 68 red cases on `b47b179`. The additional boundary coverage is filed in item 3. |
| P1 | Declined | **Substantive.** The evidence supports keeping runtime argument resolution outside the current implementation pending a decision. Hand back the recommendation and record the proposal as awaiting the owner's decision. |
| I4 | Fixed for the plain rebinding shown | The `Path` cases in the named matrix use bound positions after the assignment. The same class local and nested lexical scope use different bindings, as filed in item 7. |
| I5 | Fixed for the plain rebinding shown | The `os` case reports the bound text open at line 3. The nested scope can still use the incorrect classification, as filed in item 7. |
| I6 | Fixed | `13b3c7e` removes the misleading binary letter from the filename. The writer records that the original fixture passed on `167309b` and the replacement fails there with `[2]`. |
| P2 | Declined | **Substantive.** The documented spellings support the recommendation to defer imported aliases. The owner reserved the decision. Hand back the recommendation and record the proposal as awaiting the owner's decision. |
| I7 | Open in the ledger update during review | **Substantive.** The class-scope defect remains at the pinned head. See item 7. |
| I8 | Open in the ledger update during review | **Substantive.** The dotted import false positive remains at the pinned head. See item 7. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The module docstring overstates receiver binding resolution | Substantive | `checks/encoding.py:3–8` | 1 |
| The argument unpacking docstrings obscure the static boundary | Substantive | `checks/encoding.py:10–13,70` | 1 |
| The scope change leaves the outermost iterable visit unexplained | Substantive | `checks/encoding.py:196–199` | 1 |
| No named test checks the two writers' UTF-8 bytes | Substantive | `tests/test_encoding.py:184–186` | 2 |
| The CLI fixture misses two violations on one source line | Substantive | `tests/test_encoding.py:32–44` | 2 |
| Documented class spellings and rebinding variants are missing from the matrices | Substantive | `tests/test_encoding.py:10,59–72` | 2 |
| Empty source, empty dictionary, and an independent unknown key have no cases | Substantive | `tests/test_encoding.py:149–182` | 3 |
| The variables name position instead of the comprehension generators' scope roles | Substantive | `checks/encoding.py:196–199` | 4 |
| Class-local bindings leak into nested lexical scopes | Substantive | `checks/encoding.py:160–210` | 7, I7 |
| An unaliased dotted import loses the top-level module binding | Substantive | `checks/encoding.py:145–151` | 7, I8 |
| Unrelated module APIs can receive the Path signature | Substantive | `checks/encoding.py:41–56` | 7 |
| Proposed indirect lookup, runtime unpacking, and alias tracking await the owner's decision | Substantive | `.git/address-review/1/address-ledger.md:10,18,23` | Ledger F3, P1, P2 |

The comment-drift script exited successfully and produced no entries because it does not parse Python. I checked the Python comments manually.
