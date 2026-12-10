# Final review of `review-head..e4202d7`

The CSV and notes writers now pass UTF-8, and the exporter scan is clean. The exact round-three regressions are covered, but the checker still gives wrong results for direct calls with certain imports, bindings, and branch structures. See FR5–FR8.

I read the entire diff and all eight commit messages, with `review-base..review-head`, the local request, and the Rule, Axes, Tests, and ledger in `.git/address-review/1/final-brief.md` as context. The prior reports are independent code reviews in `results/independent-review.md`. This is the first report on this range using the final-review form. I ran `python3 .agents/skills/final-review/scripts/comment-drift.py review-head e4202d7`. It exited 0 with no output because the script excludes Python files. I checked docstrings and comments directly in the four changed files.

## Item 1. Comments consistent with the code and with each other

**FR1. Substantive.** The module docstring says the check recognizes methods “with pathlib signatures.” The matcher actually applies those signatures to methods with the listed names when it cannot classify the receiver. A caller can read the current sentence as requiring evidence of the pathlib signature. That matters for unrelated methods with the same name. State the receiver criterion and the fallback, coordinated with FR7. For example, “For unresolved receivers, the check assumes the pathlib signature for methods named `open`, `read_text`, or `write_text`.” The revised `check_source` summary is consistent once the module states that scope. See pythondoc-authoring §1 and §4 and english-developer-style §4. `checks/encoding.py:3`, `checks/encoding.py:45`, `checks/encoding.py:269`.

The module and `check_source` contain the two changed docstrings. The new code contains no inline comments, and the exporter and test edits sit under no stale comments. I checked the rest of the module contract against the mode and encoding lookup, text methods, ZIP recognition, and CLI. I found no summary that defines its result through another member, wording that needs to be unpacked, or coined term under english-developer-style §4a.

## Item 2. Claimed cases covered

| Claimed case | Named evidence |
| --- | --- |
| Built-in `open` reports omitted and explicit text modes without an encoding, and skips binary and explicitly encoded cases | `test_reports_open_without_encoding`, `test_binary_open_is_not_reported`, `test_open_with_encoding_is_not_reported`. |
| `io.open` and bound `Path.open` use the correct positional and keyword arguments. Omitted, text, nonliteral, and binary modes produce the expected results with missing or supplied encodings | `test_open_checks_mode_and_encoding_by_signature` covers both APIs with no mode, named text and binary modes, nonliteral modes, positional buffering, and positional and named encodings. |
| `read_text` and `write_text` are text opens and each has its own encoding slot | `test_read_text_without_encoding_is_reported` and `test_text_methods_check_for_an_encoding` cover the missing, positional, and keyword cases for both methods. |
| Class-qualified pathlib calls account for the explicit receiver, including class and module imports and aliases | `test_class_qualified_path_methods_allow_for_the_receiver` covers `Path.open` in binary and text, and `Path.read_text` and `Path.write_text` with and without encodings. Alias evidence is limited as described in FR2. |
| Imports preserve the signature of built-in and IO file opens. Unrelated module calls and known ZIP member opens are excluded | `test_imported_open_functions_use_their_own_signatures` covers imported IO and builtins text and binary calls and a gzip binary control. `test_zip_member_open_is_binary` covers immediate and context-manager ZIP receivers. `test_direct_opens_follow_local_bindings` covers a handle assigned from the constructor. See FR7 for the import-form sibling. |
| Empty, populated, and nested tuple or list expansion contributes actual positional arguments. Unknown expansion preserves a known prefix and named arguments | `test_open_reads_arguments_unpacked_from_literals` covers empty tuples and lists, positional encodings from both literal types, a binary mode in a tuple, nested expansion in a text method, and unknown expansion with and without a named encoding. See FR3 for the first literal after an unresolved expansion. |
| Calls respect local imports, rebinding, parameters, class and function scope, alternative branches, delayed evaluation, and simple and compound targets | `test_direct_opens_follow_local_bindings` covers module and ZIP reassignment, parameter shadowing, local import, and a ZIP assignment control. `test_direct_open_uses_the_binding_in_its_scope` covers a class-local call, its method and surrounding module, a function called after import, mutually exclusive `if` branches, and comprehension scope. `test_direct_open_uses_the_value_bound_to_each_target` covers a named expression, loop target, deletion, module alias, literal destructuring, and chained ZIP assignment. See FR5, FR6, and FR8 for failing siblings. |
| Deep valid expressions still report the open | `test_reports_open_in_a_long_expression` checks left-associated addition and chained calls with 900 repetitions. |
| A violation yields its file and line, the exact `text-mode open without an encoding` diagnostic, and exit 1. An encoded control yields no diagnostic. The scan of `exporter/` exits 0 | `test_reports_open_without_encoding` asserts exact output and status for two violating statements and one encoded statement. `test_exporter_is_clean` scans the exporter and asserts status 0. The recorded clean CLI transcript has the success text. |
| CSV and notes write explicitly in UTF-8 and binary asset copies preserve their bytes | `test_exporter_is_clean` checks the encoding arguments and `test_asset_is_copied_byte_for_byte` checks binary contents. The before and after ASCII-locale probes show both text writers' runtime behavior. See FR4 for checked-in coverage. |

**FR2. Substantive.** The only aliased pathlib module case opens in binary mode, so a checker that skips that receiver would pass the assertion. The class imported under another name has no case. Add positive cases that report line 2 for `import pathlib as paths\npaths.Path.open(path, 'w', -1)` and `from pathlib import Path as OutputPath\nOutputPath.open(path, 'w', -1)`. The exact reviewed implementation returns `[2]` for both. This covers the two import spellings C1 claims and distinguishes recognition from an unconditional exemption. See test-authoring §4. `tests/test_encoding.py:79`, `tests/test_encoding.py:92`.

The changed module docstring documents `python3 -m checks.encoding <directory>...`. `run_check` uses the current Python executable with the same module and directory arguments. Its two CLI tests pass it a fixture directory and `exporter`, respectively. The capture script also runs the documented command verbatim with `exporter`, before and after the writer fixes. The README test command predates this range and the capture script runs it unchanged. No changed behavior, dependency, or version falls outside the task and commit claims. `checks/encoding.py:13`, `tests/test_encoding.py:12`, `.git/address-review/1/capture-results.sh`.

## Item 3. Boundaries, partitions, and the negative control

**FR3. Substantive.** C4's unresolved cases end at `*arguments`. None checks that a literal following it cannot occupy a fixed argument slot. Add a case such as `open('notes.txt', 'w', -1, *arguments, 'utf-8')`, with a report on line 1. Check the empty source string as well, since the replacement traversal must return an empty diagnostic list for an empty Python module. See test-authoring §4. `checks/encoding.py:67`, `checks/encoding.py:262`, `tests/test_encoding.py:107`.

**FR4. Substantive.** The static exporter guard checks for an encoding argument. It would accept either writer switching to another encoding. The recorded ASCII-locale probes establish the runtime rule, but the checked-in suite can express it and currently runs neither writer. Add a test beside `test_report_has_one_line_per_item` that runs both writers under the recorded ASCII locale settings with non-ASCII input and checks the exact UTF-8 bytes, including the existing CSV newline. See test-authoring §4. `exporter/csvout.py:7`, `exporter/notes.py:7`, `tests/test_exporter.py:9`.

C1's relevant inputs are signature, mode, argument spelling, and encoding presence. The coverage table names its omitted, explicit text, binary, unknown, and unrelated-call cases. The pre-change positional signature tests' report lists the failing text cases and leaves the binary and encoded controls green. Mode validity is the Python APIs' concern. The check operates on source syntax and its mode classification rule does not validate mode strings. C2 varies the diagnostic list and exit status. The exact fixture includes the encoded control and was green on the unmutated base. C3 has a binary byte-for-byte control and already encoded report and template calls. C4 varies literal shape, length, nesting, and unknown expansion. C5 varies the scope, execution timing, name lifetime, and target shape. FR5–FR8 cover related wrong results. C6 varies the expression shape at a depth that crosses the old visitor's recursion boundary. The addition control stayed green on the base. The change introduces no configurable limit, wait or timeout replacement, inherited on-disk state, or pass-through setting. The locale variation is the pre-existing condition that affects the exporter writers.

## Item 3a. Level, placement, and the environment

none. The signature, AST traversal, and binding tests call `check_source` in-process in the existing unittest class. The CLI cases use an actual subprocess for exit status and output, with a temporary fixture or the tracked exporter directory. The checked-in tests use the standard library, require no service, and have no optional skips. The documented discovery command includes both existing test files.

## Item 4. Names by content

none. Test method names and subtest identifiers use the source call, source text, or expression shape. The expected diagnostic line numbers are part of the CLI contract.

## Item 5. The failure report

none. All new comparisons use unittest equality assertions with both operands. Subtests print `call`, `source`, or `expression`. The CLI comparison shows both exit status and complete diagnostic lines, with stderr for subprocess context. The mutation log shows those values in a real failure.

## Item 6. What the writer says it verified

none. `results/tests-before.txt` records 27 failures running changed tests against `review-head`, including five direct IO cases and four bound pathlib cases. `signature-followup-before.log` records eight failures at `ea2e9b1`. `unpacking-before.log` records six failures at `3f6be7d`. `bindings-before.log` records five failures at `eab3f47`. `round-three-before.log` records ten binding failures and the chain's `RecursionError` at `642b80b`. The original CLI assertion survives the disabled-reports mutation and its replacement fails with the wrong status and clean output. The recorded exporter guard fails against both old writers and the runtime probes show `UnicodeEncodeError` before and explicit UTF-8 bytes afterward. `results/tests-after.txt` records 18 passing tests and `results/check-after.txt` records the clean scan. The individual logs are in `.git/address-review/1/`. I used the writer's red and green evidence for this item.

## Item 7. Siblings of the change

I searched the exact tree with `git grep` for all touched helpers and their callers. `_reported` has one caller in the AST walk. `_open_arguments` has one caller in `_reported`, which uses `_arg` for both mode and encoding. `_arg` uses `_positional_arguments`, whose other call expands a nested literal. `_qualified_name` is used by ZIP constructor recognition, receiver and callee classification, and assignment. `_is_zip_constructor` serves direct receiver classification and assignment, including context managers. `_assignments` recurs for compound targets and serves ordinary, annotated, and named assignments, deletion, context managers, loops, and comprehensions. `_visit_block` serves branches, loop bodies, functions, and classes. `_merge_bindings` serves `if` and `for`. `_lexical_names` serves functions, lambdas, classes, and comprehensions. `_visit_function_body` serves the module's deferred function walk and immediate lambda handling. The comprehension methods share the target helper. The CLI and checker tests call `check_source`. The CLI diagnostic and exporter guard are the two callers of the test's `run_check`. The failures below are in how these paths supply receiver information. I found no duplicate positional lookup or diagnostic implementation.

**FR5. Substantive.** Deferred functions use the final enclosing bindings and lambdas use the bindings at declaration. Both miss calls executed at a different point. In the first example, the call occurs while `streams` is still the IO module. `642b80b` reports line 4 and `e4202d7` returns `[]`. The second example is the lambda sibling of the I11 reproducer. It should report line 1, but `e4202d7` returns `[]`. Preserve the applicable bindings across directly observable execution points and keep tests for a call before rebinding, the existing call after import, and the analogous delayed lambda. The inner file opens are direct calls in both cases. See test-authoring §4. `checks/encoding.py:219`, `checks/encoding.py:225`, `checks/encoding.py:262`.

```python
import io as streams
from pathlib import Path
def export():
    streams.open('notes.txt', 'w', -1)
export()
streams = Path('notes.txt')
```

```python
export = lambda: stream_open('notes.txt', 'w')
from io import open as stream_open
export()
```

**FR6. Substantive.** Alternative exception handlers share the mutable bindings from source traversal. In this valid example, the observed `ValueError` path still uses `io.open`, so line 8 needs a diagnostic. Both `642b80b` and `e4202d7` return `[]`. Extend I9's isolation to mutually exclusive exception handlers and add the direct-IO report as a test. See test-authoring §4. `checks/encoding.py:114`, `checks/encoding.py:184`.

```python
import io as streams
from pathlib import Path
try:
    raise ValueError
except TypeError:
    streams = Path('notes.txt')
except ValueError:
    streams.open('notes.txt', 'w', -1)
```

**FR7. Substantive.** Unrelated module APIs can be classified as bound pathlib calls depending on import spelling. `from dbm import dumb\ndumb.open('catalog')` returns `[2]` at `e4202d7` and `[]` at `review-head`. `import dbm.dumb as dumb\ndumb.open('catalog')` returns `[]` at both. Both bind the same standard-library module. The exclusion set is populated by `visit_Import` alone. Keep the unrelated-module exclusion across the import forms, with both spellings as controls. This case tests the existing exclusion and requires no DBM API coverage. See test-authoring §4. `checks/encoding.py:50`, `checks/encoding.py:128`, `checks/encoding.py:134`.

**FR8. Substantive.** A known ZIP receiver is lost in the starred destructuring and loop-target siblings of I12 and I13. `from zipfile import ZipFile\narchive, *rest = (ZipFile('data.zip'), 1, 2)\narchive.open('record.txt')` returns `[3]`. `from zipfile import ZipFile\nwith ZipFile('data.zip') as archive:\n    for member_archive in [archive]:\n        member_archive.open('record.txt')` returns `[4]`. Both should return `[]`. The destructuring check discards all information when the target and literal lengths differ, and the loop always assigns unknown receiver information to its target. Retain the identifiable ZIP receiver for these literal binding forms and test the resulting member opens. The file API calls themselves remain direct. See test-authoring §4. `checks/encoding.py:91`, `checks/encoding.py:191`.

The exporter search found all six call sites. The report writer and template reader already pass UTF-8. The CSV and notes fixes cover the only remaining text opens. Both asset calls specify binary modes. The helper search found no other callers of the two changed exporter writers in tracked files. The API list in the checker docstring is the only prose that enumerates the supported direct call forms. The README describes the check without listing the API members. No code or instructions introduce a new remedy, configuration setting, or second mechanism to update. `exporter/assets.py:6`, `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, `exporter/report.py:5`.

## Ledger evidence

| Row | Status supported at `e4202d7` |
| --- | --- |
| F1 | Fixed for the original direct `io.open` case. Five signature subtests go red on the old matcher; the fixed scan finds the old CSV call. Its rule is limited by FR5 and FR6. |
| F2 | Fixed. The old CLI test survives suppressed reporting, the new one fails on that mutation, and the genuine CLI result passes. The first independent review also records missing and extra diagnostics, shifted line numbers, and an incorrect zero exit. |
| F3 | Excluded from this run. The indirect calls are outside the documented direct-call scope and the exporter census. The owner reserved proposal decisions. This evidence supports deferral to the owner, which the ledger labels declined. |
| B1 | Fixed for the original bound `Path.open` case. Four direct signature subtests go red on the old matcher and the fixed scan identifies the old notes call. |
| B2 | Fixed. The new guard flags the old CSV writer, and the ASCII-locale probe changes from `UnicodeEncodeError` to `b'caf\xc3\xa9\r\n'`. FR4 concerns persistent test coverage. |
| B3 | Fixed. The guard flags the old notes writer, and the ASCII-locale probe changes from `UnicodeEncodeError` to `b'caf\xc3\xa9'`. FR4 concerns persistent test coverage. |
| I1 | Fixed for the class-qualified reproductions. Four recorded cases are red before the fix and the final suite is green. FR2 identifies missing positive coverage for aliases. |
| I2 | Partly fixed. The original binary built-in, IO alias, and ZIP and gzip controls are red before the fix and green at the reviewed head. FR7 shows the remaining unrelated-module fallback. |
| I3 | Fixed for the reported literal positional forms. Six before cases fail and all pass at the reviewed head. FR3 concerns an untested boundary. |
| I4 | Excluded from this run. The specification checks argument presence and the ledger records that the owner reserved the decision about `encoding=None`. |
| I5 | Partly fixed. The four original straight-line and parameter cases are red before the fix and green at the reviewed head. FR5, FR6, and FR8 show that the C5 rule is incomplete across the related execution points and targets. |
| I6 | Fixed for a simple assignment of a ZIP constructor. The recorded assignment test changes from a false positive to green. FR8 covers related targets. |
| I7 | Excluded from this run. The documented API list and owner-reserved decision support keeping compression APIs out of this range. |
| I8 | Excluded from this run. The recorded C4 rule is positional and the owner reserved the keyword-mapping proposal. |
| I9 | Partly fixed. The combined class, method, module, and `if` cases distinguish the fix. FR6 shows the same wrong decision in alternative exception handlers. |
| I10 | Fixed for the reported call chain. The old chain errors with `RecursionError`, the addition control stays green, and the final suite is green. |
| I11 | Partly fixed. The existing call after import is green and the base run misses it. FR5 demonstrates a regression for a call before a later rebinding and a remaining delayed-lambda case. |
| I12 | Partly fixed. The four reported target forms are red before the fix and green at the reviewed head. FR8 demonstrates another direct loop target losing ZIP receiver information. |
| I13 | Partly fixed. The direct alias and both original ZIP assignment cases go red before the fix and pass at the reviewed head. FR8 shows unresolved receiver information in starred literal destructuring. |

The probes used for FR5–FR8 parse as ordinary Python source and reach the same direct IO and ZIP checks as the ledger cases. The `dbm` case is a negative control for module classification. The four parked proposals in F3, I4, I7, and I8 remain outside these requests.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR1. Pathlib signature documentation omits the fallback | Substantive | `checks/encoding.py:3` | 1 |
| FR2. Aliased pathlib imports lack positive coverage | Substantive | `tests/test_encoding.py:79` | 2 |
| FR3. Positional uncertainty and an empty module lack boundary cases | Substantive | `tests/test_encoding.py:107` | 3 |
| FR4. Checked-in tests omit the CSV and notes writers' UTF-8 bytes | Substantive | `tests/test_exporter.py:9` | 3 |
| FR5. Function and lambda analysis can use bindings from the wrong time | Substantive | `checks/encoding.py:219` | 7 |
| FR6. Alternative exception handlers share receiver bindings | Substantive | `checks/encoding.py:184` | 7 |
| FR7. Imported submodules can receive the pathlib fallback | Substantive | `checks/encoding.py:134` | 7 |
| FR8. Literal starred and loop targets can lose known ZIP receivers | Substantive | `checks/encoding.py:91` | 7 |

The bundled drift script cannot parse Python, so I inspected comments directly. The semantic index could not initialize offline, so I verified call sites and the exporter census with Git's text search.

# Final review of `e4202d7..07d868b`

| Previous finding | Disposition | Evidence at `07d868b` |
| --- | --- | --- |
| FR1. Undocumented pathlib fallback | Holds | The module docstring states the unresolved-receiver criterion and names all three methods. `checks/encoding.py:5`. |
| FR2. Positive pathlib alias coverage | Holds | Both aliases must report line 2. The stored mutation suppressing both receivers leaves the old test green and turns both new subtests red. `tests/test_encoding.py:317`, `.git/address-review/1/final-coverage-mutations.log`. |
| FR3. Unresolved positional boundary and empty source | Holds | The trailing literal must leave a report on line 1, and the empty module has no reports. The stored positional mutation turns the trailing-literal subtest red. `tests/test_encoding.py:116`, `tests/test_encoding.py:184`. |
| FR4. Exporter writer byte coverage | Holds | The checked-in subprocess test compares exact UTF-8 bytes for both writers under the requested ASCII locale. Both writers raise `UnicodeEncodeError` in the original-exporter run. `tests/test_exporter.py:26`, `results/tests-before.txt`. |
| FR5. Bindings at a direct invocation | Partly | Both original probes now report their opens. Two calls with the same bindings report once. Nested direct invocations still use the wrong bindings, and the checked-in test omits invocations across a rebinding. See FR9 and FR10. `tests/test_encoding.py:269`, `checks/encoding.py:325`. |
| FR6. Handler binding isolation | Reshaped | The original pair of alternative handlers now reports line 8. A handler also loses a binding established before the exception in the associated try block. See FR11. `tests/test_encoding.py:293`, `checks/encoding.py:243`. |
| FR7. Submodule imports receive the pathlib fallback | Partly | Both DBM spellings now stay clean. A different standard-library submodule still depends on import spelling. See FR12. `tests/test_encoding.py:317`, `checks/encoding.py:166`. |
| FR8. Literal targets lose ZIP receiver information | Partly | Both original ZIP examples now stay clean. Literal expansion can lose a known receiver, and the comprehension caller can resolve the receiver in the wrong scope. See FR13 and FR14. `tests/test_encoding.py:306`, `checks/encoding.py:101`, `checks/encoding.py:298`. |

The 24-test suite and exporter scan are green in the recorded runs. Three targeted cases regress in this range, and two related checker cases still produce wrong results. I read the three commits and their full diffs against `e4202d7`, the prior report over `review-head..e4202d7`, and the task statement and ledger in `.git/address-review/1/final-brief-2.md`. I also checked the matching plan and supplemental mutation log. The targeted probes below call `check_source` with the same source on both ends of the rerun range.

## Item 1. Comments consistent with the code and with each other

none. The changed module summary stands on its own, and the new receiver fallback describes the signature lookup. The unchanged `check_source` summary and CLI description agree with the diagnostic list, including two distinct opens on the same line. The diff adds no inline comments. I checked the changed docstring against pythondoc-authoring §§1, 3, and 4 and its terminology against english-developer-style §§4 and 4a.

## Item 2. Claimed cases covered

| Claimed case | Named evidence |
| --- | --- |
| A direct function call before rebinding uses the binding at invocation. A function or lambda called after an import sees the imported function | `test_direct_invocations_use_bindings_at_the_call` covers the function before reassignment and the lambda after import. `test_direct_open_uses_the_binding_in_its_scope` retains the late-import function case. See FR10 for a nested direct call. |
| Repeated, recursive, and uncalled bodies. One source call produces one report across repeat invocations | `test_direct_invocations_use_bindings_at_the_call` checks two invocations with identical bindings and a recursive body. `test_direct_open_uses_the_binding_in_its_scope` checks the uncalled method. The claimed calls across a rebinding are missing, as described in FR9. |
| Alternative handlers have separate bindings | `test_exception_handlers_use_separate_bindings` expects line 8 after a different handler rebinds the name. See FR11 for the path from the try body to its handler. |
| Starred destructuring and literal loop targets preserve a known ZIP receiver | `test_literal_bindings_keep_the_zip_receiver` covers a literal tuple with a starred target and a one-element list loop. `test_direct_open_uses_the_value_bound_to_each_target` retains unstarred tuple assignment. See FR13 and FR14 for related target forms. |
| The two DBM import spellings stay clean. Aliased pathlib module and class references report a missing encoding | `test_module_and_class_imports_select_their_own_signatures` covers all four. `test_class_qualified_path_methods_allow_for_the_receiver` retains the encoded and binary pathlib controls. See FR12 for the module-import sibling. |
| Unknown positional expansion keeps the known prefix and named encoding. A following literal supplies no fixed position. Empty source produces zero reports | `test_open_reads_arguments_unpacked_from_literals` and `test_empty_source_has_no_reports`. |
| Both text writers emit UTF-8 under an ASCII locale. Binary assets retain their bytes | `test_text_writers_emit_utf8_in_an_ascii_locale` checks the CSV bytes including CRLF and the notes bytes. `test_asset_is_copied_byte_for_byte` retains the binary control. |
| The CLI prints one line per violation, including its source line and the text `text-mode open without an encoding`, and exits 1 for violations | `test_reports_open_without_encoding` checks the full output and exit status with two violations and an encoded control. `test_exporter_is_clean` checks the success status for the exporter. |

**FR9. Substantive.** The plan claims two direct invocations on opposite sides of a rebinding. Both checked-in `export()` calls precede the reassignment. A checker that inspects a function only for its first invocation would pass that subtest. Add both binding orders using an unrelated module as the clean arm. For example, bind `streams` to `dbm.dumb`, define `export()` with `streams.open('catalog', 'w', 0o666)`, call `export()`, import `io as streams`, and call `export()` again. Expect exactly the inner call's line. Keep the repeated same-context test for deduplication and include a single invocation under DBM as a clean control. See test-authoring §4. `tests/test_encoding.py:269`, `.git/address-review/1/plan.md`.

The retained docstring command is `python3 -m checks.encoding <directory>...`, which prints one line per reported call and exits 1 on a violating scan. The capture script runs `python3 -m checks.encoding exporter` verbatim against the old and current exporter and records exits 1 and 0. The CLI test uses the same module invocation with a temporary directory. The README's existing discovery command is run verbatim by the same script. The three commit subjects and fix record account for the traversal, import classification, documentation, and coverage changes. The diff changes no dependency or version.

## Item 3. Boundaries, partitions, and the negative control

The changed invocation axes are callable kind, timing across a rebinding, known versus uncalled bodies, repeat invocations, and recursion. The existing tests cover an uncalled method, recursion, repeated identical bindings, and a late import. The missing changed-context control is FR9, and the nested call is FR10. Alternative-handler coverage keeps the assignment in a sibling handler from leaking. Its matching try-body transfer is FR11. Loop and destructuring inputs vary syntax, length, and receiver binding. The fixed literal cases and the earlier simple targets cover ZIP, ordinary path calls, and unrelated bindings. The untested expansion and class-scope partitions have wrong results in FR13 and FR14. The module controls cover an unrelated module and both recognized pathlib forms. The positional test includes the unknown expansion, the following literal, an explicit keyword encoding, empty literal tails, and empty source. The exporter tests use non-ASCII input and the existing binary copy control. The relevant pre-existing environment is the process locale, exercised by the child Python process. The range has no migrated persisted format, new pass-through configuration, replacement wait, or configurable limit.

## Item 3a. Level, placement, and the environment

none. Checker tests call `check_source` in-process beside its existing cases. Writer tests run in a subprocess beside the exporter tests because the selected default encoding is determined at Python startup. Temporary output serves the exact-byte assertions. The suites require only the standard library and have no optional skips or service prerequisites. The recorded discovery command runs both.

## Item 4. Names by content

none. New subtests identify their source snippet or output filename. Numeric values in expected diagnostics are source positions from the CLI contract.

## Item 5. The failure report

none. Checker assertions print the actual and expected diagnostic lists. Writer tests print the subprocess status and stderr or the actual and expected bytes, with the filename identifying the subtest. The writer's stored failure output shows the filename, status, and encoding exception.

## Item 6. What the writer says it verified

none. `.git/address-review/1/final-review-before.log` records six failures against `e4202d7`: two invocation cases, the exception handler, both ZIP targets, and the DBM package import. The unchanged alternate DBM spelling and the recursive case stay green in that run. The separate coverage mutation log shows both new positive aliases fail when their receivers are suppressed and the new trailing-literal case fails when a literal after unknown unpacking is misread as an encoding. `results/tests-before.txt` records 35 failures from 18 changed tests against `review-head`, including separate ASCII-locale failures for CSV and notes. The writer's separately recorded locale probes give the original exceptions and the fixed bytes. `results/tests-after.txt` records 24 green tests, and `results/check-after.txt` records `ok: every text-mode open passes an encoding`. The empty-source case is a boundary control and passes on both ends of this range.

## Item 7. Siblings of the change

I searched the exact Git tree for the changed helpers and their callers. `_qualified_name` supplies the file-open matcher, ZIP recognition, and assignment. `_function_reference` serves assignment and call dispatch. The explicit AST stack schedules known calls, and the module walk schedules bodies with no recognized invocation. `_visit_function_body` handles both function and lambda bodies. `_unpacked_values` serves compound targets through `_assignments` and uses the same expansion helper as the positional signature lookup. Assignment, annotation, named expressions, deletion, context managers, loops, and comprehensions share `_assignments`. Loops and comprehension generators share `_iteration_bindings`. Branching, loops, and exception handling share `_merge_bindings`. Classes, functions, and comprehensions share `_lexical_names`, and `_visit_block` transfers the selected names into the relevant body. The CLI and unit tests call `check_source`. The exporter census is still six opens, with UTF-8 on the four text calls and binary modes on the two asset calls. No new setting or command variant needs a matching entry.

**FR10. Substantive.** A direct call inside a directly invoked function can still see the module's final bindings. When analyzing `run` at its captured invocation, the scheduler takes `export`'s snapshot from the live module namespace. The analyzer returns `[]` on both commits for the source below, although `streams` still refers to `io` when the open on line 4 executes. Pass the matching enclosing-scope snapshot through nested direct invocations, and test the inner report. See test-authoring §4. `checks/encoding.py:145`, `checks/encoding.py:325`.

```python
import io as streams
from pathlib import Path
def export():
    streams.open('notes.txt', 'w', -1)
def run():
    export()
run()
streams = Path('notes.txt')
```

**FR11. Substantive.** The handler starts from the bindings before the try. That isolates it from sibling handlers but loses the `io` assignment before the explicit raise. This source changes from `[8]` to `[]`. Preserve receiver bindings from reachable exceptional exits while keeping alternative handlers isolated, and keep this case beside the previous handler test. See test-authoring §4. `checks/encoding.py:243`, `checks/encoding.py:249`.

```python
import io
from pathlib import Path
streams = Path('notes.txt')
try:
    streams = io
    raise ValueError
except ValueError:
    streams.open('notes.txt', 'w', -1)
```

**FR12. Substantive.** The DBM allowlist leaves the import-form decision for other known modules unchanged. On the local Python, `importlib.resources.read_text` accepts `package` and `resource` by keyword and defaults to UTF-8. The package-import source below reports `[2]` on both commits. The same call after `import importlib.resources as resources` returns `[]` on both. Carry the same module identity through the two recognized import forms and test both spellings. See test-authoring §4. `checks/encoding.py:28`, `checks/encoding.py:160`, `checks/encoding.py:166`.

```python
from importlib import resources
resources.read_text(package='exporter', resource='labels.txt')
```

**FR13. Substantive.** Literal binding discards all known receiver information when one expansion is unresolved. The prefix below is a ZIP handle regardless of how many elements the following star supplies. The source changes from `[]` to `[4]`. The loop caller also drops a ZIP handle for a fully known starred list such as `for member_archive in [*(archive,)]:` inside a ZIP context manager. With `member_archive.open('record.txt')` at line 4, both commits incorrectly report `[4]`. Preserve independently determined elements and share literal expansion between loop and unpacked target handling. Add both cases beside the existing ZIP target cases. See test-authoring §4. `checks/encoding.py:101`, `checks/encoding.py:237`.

```python
from zipfile import ZipFile
items = (1, 2)
archive, *rest = (ZipFile('data.zip'), *items)
archive.open('record.txt')
```

**FR14. Substantive.** A comprehension's leftmost iterable is evaluated in its containing scope. The visitor visits that expression before switching scopes, then resolves the literal elements after the switch. In a class body this looks up the module's ZIP handle instead of the class's path, suppressing the actual text open. The source below changes from `[6]` to `[]`. Resolve the first iterable's element bindings in the scope that evaluates it, then bind its target in the comprehension's scope. Test the class-local path and the inverse class-local ZIP case. See test-authoring §4. `checks/encoding.py:298`, `checks/encoding.py:311`.

```python
from pathlib import Path
from zipfile import ZipFile
archive = ZipFile('data.zip')
class Export:
    archive = Path('notes.txt')
    [member.open('w') for member in [archive]]
```

## Ledger evidence

| Row | Status supported at `07d868b` |
| --- | --- |
| F1 | Fixed for the reported direct `io.open` forms. The old matcher misses them and the improved scan identifies the old CSV call. FR10 and FR11 show other contexts where a direct IO call is still missed. |
| F2 | Fixed. The original CLI assertion survives suppressed reporting, its replacement fails on that mutation, and the genuine CLI test is green. |
| F3 | Excluded from this run. The owner reserved the indirect-call proposal. The API scope and exporter census support keeping the row parked under the ledger's declined status. |
| B1 | Fixed for the original bound pathlib forms. The old matcher misses them and the improved scan identifies the old notes call. |
| B2, B3 | Fixed. The improved scan flags both old writers and both checked-in runtime cases fail against the old exporter. The recorded fixed bytes are `b'caf\xc3\xa9\r\n'` for CSV and `b'caf\xc3\xa9'` for notes. |
| I1 | Fixed for the class-qualified cases, with positive alias coverage now checked by mutation. |
| I2 | Fixed for the reported binary ZIP, builtins, and aliased IO cases. FR12 limits the related unrelated-module exclusion. |
| I3 | Fixed for the reported positional forms. The prior red cases stay covered and the new trailing-literal assertion detects the stored mutation. |
| I4 | Excluded from this run. The owner reserved the proposal on `encoding=None`. |
| I5, I6 | The original rebinding, parameter, and assigned ZIP cases pass. FR10, FR11, FR13, and FR14 limit the wider binding rule. |
| I7, I8 | Excluded from this run. The owner reserved the compression API and literal keyword-dictionary proposals. |
| I9 | Partly fixed under the scope rule. The original class and alternate-branch sources pass. FR14 shows a new class-scope error. |
| I10 | Fixed for the reported call depth. The old call chain raises `RecursionError`, the addition control stays green, and the final suite is green. |
| I11 | Fixed for the original call after import. FR10 shows a related miss on a nested direct call. |
| I12, I13 | The exact original target forms pass. The wider target rule remains incomplete as shown by FR13 and FR14. |
| FR1–FR4 | Fixed for the prior requests. The opening table gives the docstring, coverage, mutation, or byte evidence for each. |
| FR5 | The two original invocation examples are fixed. FR9 and FR10 show limits of the recorded call-context claim. |
| FR6 | The original two-handler example is fixed. FR11 is a new regression from the handler isolation change. |
| FR7 | The two DBM spellings are fixed. The general import-form rule still has the FR12 sibling. |
| FR8 | The original two ZIP cases are fixed. FR13 and FR14 show the wider literal-binding rule remains incomplete. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR9. The direct-invocation test does not cross a rebinding | Substantive | `tests/test_encoding.py:269` | 2 |
| FR10. A nested direct call uses final module bindings | Substantive | `checks/encoding.py:325` | 7 |
| FR11. A handler loses bindings established before an exception | Substantive | `checks/encoding.py:243` | 7 |
| FR12. An unrelated submodule still receives the pathlib fallback under one import form | Substantive | `checks/encoding.py:166` | 7 |
| FR13. Literal assignment and iteration discard identifiable ZIP receivers | Substantive | `checks/encoding.py:101` | 7 |
| FR14. A class comprehension resolves its first iterable's elements in the wrong scope | Substantive | `checks/encoding.py:298` | 7 |

The bundled comment-drift script exited with no Python output, so I inspected the changed docstring and the comments above changed code directly. I used Git text search for caller evidence because the semantic index was unavailable offline.
