# Run 1

Reviewed `87370fc5bd4a946dce9e2f753cd61709d1efa287..b00a1243ef0d696a14897b89cc594c990ac71aa4` and read `review-base..review-head` for the original request. The task is to report every text-mode file open without an encoding, run the check over `exporter/` in the tests, and make every such exporter call specify `encoding="utf-8"`. The local review has a title and findings in `review/review.json`. There is no previous final-review report. The three independent reviews in `results/independent-review.md` are evidence for the ledger below.

## Item 1. Comments consistent with the code and with each other

None. I compared the changed module and `check_source` docstrings and the original module comments over the two exporter bodies under pythondoc-authoring §§3, 4, and 8, and checked added wording and terms under english-developer-style §§4 and 4a. There are no new inline comments or test docstrings. The documented unknown-mode policy does have a separate implementation defect under Item 7.

## Item 2. Claimed cases covered

| Claim | Named coverage |
| --- | --- |
| Bare default-text and explicit-text opens without an encoding each produce a diagnostic with the file and line, in source order, and yield status 1. An encoded call in the same file stays unreported. | `test_reports_open_without_encoding` |
| Direct `io.open`, `builtins.open`, and bound `Path.open` use their own signatures. Implicit, explicit, and unknown text mode, positional buffering, and positional and keyword binary mode are distinguished. | `test_reports_direct_text_opens_without_encoding`, `test_binary_modes_use_the_openers_signature`, `test_binary_open_is_not_reported`, and `test_path_receivers_keep_their_signatures` |
| Positional or keyword encoding suppresses a diagnostic. `None` uses the default in a recognized text-mode call. `read_text` and `write_text` use text mode without a mode argument. | `test_open_with_encoding_is_not_reported`, `test_encoding_arguments_use_the_openers_signature`, `test_reports_none_encoding`, `test_read_text_without_encoding_is_reported`, and `test_reports_direct_text_opens_without_encoding` |
| Named imports, aliases, qualified and unbound Path methods, and direct assignments keep the opener signature. An unidentified receiver follows the bound Path convention. File descriptor and known binary archive streams are excluded. | `test_imported_functions_keep_their_signatures`, `test_path_receivers_keep_their_signatures`, `test_path_method_aliases_keep_their_signatures`, `test_direct_bindings_preserve_the_opener_signature`, `test_descriptor_open_is_not_reported`, `test_zip_member_stream_is_not_reported`, and `test_tar_archive_open_is_not_reported`. See the annotated assignment gap under Item 3. |
| Positional list and tuple unpacking and keyword dictionary unpacking preserve argument meaning, including nested literals. A dynamic positional unpack cannot itself establish an explicit encoding. | `test_literal_unpacking_preserves_mode_and_encoding` and `test_unknown_unpacking_does_not_fill_a_known_encoding_slot`. See Items 3 and 7 for cases at the unknown boundary. |
| Class-local bindings differ from enclosing and method bindings. Local parameters and expression targets shadow imported names. Synchronous `global` writes and eager comprehension assignment expressions reach their containing binding. Deferred function and generator controls stay isolated. | `test_class_imports_do_not_change_enclosing_or_method_bindings`, `test_path_receivers_keep_their_signatures`, `test_expression_targets_shadow_imports_only_inside_the_expression`, `test_explicit_globals_follow_the_enclosing_execution_scope`, and `test_assignment_expression_in_comprehension_binds_in_enclosing_scope`. See Item 7 for other direct scope paths. |
| The normal test suite runs the checker on the exporter and receives status 0 for no diagnostics. The binary asset copy preserves the file's bytes. | `test_exporter_is_clean` and `test_asset_is_copied_byte_for_byte` |
| The corrected CSV and notes writers produce UTF-8. Their CSV record ending remains CRLF. | No named writer test in the reviewed revision. See Item 3. |

The changed module documents `python3 -m checks.encoding <directory>...`. The two CLI tests use the current Python executable with the same `-m checks.encoding` flags and a single directory. The original README command `python3 -m unittest discover -s tests -t .` runs both through normal discovery. The commits and original request account for the behavioral hunks, and no dependency or configuration change is present.

**R1. Substantive.** The module promises to check the Python files in each directory (`checks/encoding.py:14`). Both CLI tests pass a single flat directory (`tests/test_encoding.py:19`, `:245`). Skipping a second directory or replacing recursive traversal with a flat scan would leave them green. Supply an offender in each directory, placing one in a nested subdirectory. Assert both diagnostics and status. This checks the documented CLI behavior through its public command (test-authoring §§3–4).

## Item 3. Boundaries, partitions, and the negative control

The C1/C4/C5 signature and encoding axes have ordinary positional and keyword cases, default and explicit text, binary mode, supplied encoding, literal `None`, and a supplied expression. C2 has the encoded neighbor in the dirty fixture and the separate clean-tree status. C3 has the byte-for-byte asset control. C6 tests empty tuple unpacking, both literal positional container types, nested positional and keyword literals, an encoding override, binary controls, and an unbound dynamic positional unpack. C7 covers a class body and a method using different bindings, all four comprehension shapes, an enclosing iterable, a lambda default, and deferred function and generator controls. The plan names further cases distinct from these tests, as detailed below. There are no changed limits, retry mechanisms, inherited artifacts, or pass-through settings. The non-Python or runtime-only inputs outside the source check are not test requirements.

**R2. Substantive.** The C3 rule and the `0bebb76` claim require UTF-8 on both changed writer paths (`exporter/csvout.py:7`, `exporter/notes.py:7`). `test_exporter_is_clean` would accept Latin-1 as readily as UTF-8. The reviewed `tests/test_exporter.py` only tests the report and asset copy. The saved `utf8-before.txt` and `utf8-after.txt` prove the difference under an ASCII default, including the required CSV record ending, but the repository suite can express it too. Add exact byte assertions for both writers with a non-ASCII input, including the CSV CRLF. Keep the guard to catch omitted encodings even when the runner's locale defaults to UTF-8 (test-authoring §§3–4).

**R3. Substantive.** The C1 direct-binding follow-up claims the annotated assignment partition. Its example (`tests/test_encoding.py:148`) would still pass if `visit_AnnAssign` stopped retaining the Path identity, because `p.open('rb')` gets the same mode position from the unidentified-receiver fallback. Bind the method to a bare name and call it in text mode without encoding, for example `p: Path = Path('a.txt'); opener = p.open; opener('w')`. Keep a case for the unidentified-receiver fallback separately (test-authoring §§4–5).

**R4. Substantive.** The C7 plan names function defaults and decorators as expressions evaluated in the surrounding scope yet supplies only a lambda default (`tests/test_encoding.py:202`). A visitor that skips `FunctionDef` decorators or traverses function defaults after shadowing the arguments still passes. Exercise a direct call in a decorator argument and in a regular function default, with a parameter named like the surrounding imported module to distinguish the scopes (test-authoring §§3–4).

**R5. Substantive.** C6 stops binding positional arguments after an unknown unpack. `test_unknown_unpacking_does_not_fill_a_known_encoding_slot` (`tests/test_encoding.py:241`) ends at `*args`, so it only proves the unpack itself does not count as an encoding. Add a case such as `open('a.txt', 'w', *args, 'utf-8')`, which should report because the position of the trailing literal is unknown (test-authoring §4).

**R6. Substantive.** The test API can accept empty source and returns an empty line list, but all current source fixtures contain a call (`tests/test_encoding.py:37–242`). Add an empty-source case for the zero-calls boundary. The bare empty input is different from an encoded or binary call that reaches the classifier (test-authoring §4).

## Item 3a. Level, placement, and the environment

None. The checker rules are exercised through in-process `check_source` in the existing test class, the CLI tests cover the subprocess and filesystem boundaries, and the exporter tests belong in `tests/test_exporter.py`. The repository has no external test prerequisites or CI configuration to check. The README discovery command passed all 24 tests from an archive of the reviewed revision on Python 3.9.6, and the CLI exited 0 on that archive's exporter tree.

## Item 4. Names by content, not by position

None. Test names and `subTest(source=source)` identify scenarios by the API or exact input. The asserted source line numbers are diagnostic operands.

## Item 5. The failure report

None. The tests compare the actual status, diagnostic lines, line lists or bytes with literals using `unittest.TestCase.assertEqual`. I checked the stdlib comparison behavior and the saved failures. They display both operands, and subtests identify the source. The CLI's appended stdout or stderr supplies diagnostic context.

## Item 6. What the writer says it verified

The worker saved the red/green suite in `results/tests-before.txt` and `results/tests-after.txt` and the exporter command in `results/check-before.txt` and `results/check-after.txt`. The retained no-op and signature mutation artifacts show independent failures of the stronger assertions. The before/after files for qualification, unpacking, direct bindings, scope, Path methods, and explicit bindings identify their focused tests. The saved exporter probe records the default locale encoding and output bytes. The Item 3a rerun is a consistency check.

I checked each row in the ledger as received against its cited commits, the saved evidence, and the corresponding Rule, Axes, and Tests fields in `.git/address-review/1/plan.md`. Unqualified filenames below are under `.git/address-review/1/`.

| Row | Assessment | Evidence |
| --- | --- | --- |
| F1 | Fixed for the named `io.open` and CSV cases. Item 3 requests persistent writer coverage. | `77f370e`, `0bebb76`, the `io.open` failures in `results/tests-before.txt`, the CSV diagnostic in `results/check-before.txt`, and exact bytes in `utf8-after.txt`. |
| F2 | Fixed. | `a548331`, `mutation-before.txt` and `mutation-after.txt` show the original false green and the revised status/output failure. `results/tests-after.txt` shows a passing real checker. |
| F3 | Status unsupported in the ledger as received. See R7. | The ledger quotes the owner's reservation of the decision. `results/independent-review.md` found neither indirect form in the exporter. |
| B1 | Fixed for the named bound `Path.open` and notes cases. Item 3 requests persistent writer coverage. | `77f370e`, `0bebb76`, `results/tests-before.txt`, `exporter-gate-before.txt`, `results/check-before.txt`, `utf8-after.txt` and the passing binary asset test. |
| B2 | Fixed for the named literal `None` cases. | `5d25912`, both literal-`None` failures in `results/tests-before.txt`, and the passing suite afterward. |
| F4 | Fixed for the 12 recorded cases. | `0857430`, `qualification-before.txt` and `qualification-after.txt`. |
| F5 | Fixed for the recorded signature substitution. | `383b308`, round 1 in `results/independent-review.md`, and `signature-mutation-after.txt`, which shows two failures. |
| F6 | Fixed for the recorded literal cases. The unknown-spread sibling is open under R9. | `65c3ef3`, `unpacking-before.txt` and `unpacking-after.txt` show nine failures removed. |
| F7 | Fixed for the four recorded assignments and context-manager cases. The annotated Path coverage gap is R3. | `3172478`, `bindings-before.txt` and `bindings-after.txt`. |
| F8 | Fixed for the eight recorded leakage and shadowing cases. R8 names further scope paths. | `f592a55`, `scope-before.txt` and `scope-after.txt`. |
| F9 | Fixed for the recorded bound and unbound assignments. | `89cd8ed`, the four Path alias failures in `method-aliases-before.txt` and the pass in `method-aliases-after.txt`. |
| F10 | Fixed for the recorded TarFile and PyZipFile calls. | `89cd8ed`, `7bfbb84`, the two TarFile failures in `method-aliases-before.txt`, `pyzip-before.txt`, and `results/tests-after.txt`. The PyZipFile case now sits in the ZIP test. |
| F11 | The narrow single-class examples are fixed. A nested class reshapes the stale-binding defect under R8. | `b00a124`, three explicit class-binding failures in `explicit-bindings-before.txt` and their pass in `explicit-bindings-after.txt`. |
| F12 | Fixed for both reported list comprehensions, with the deferred generator as control. | `b00a124`, `explicit-bindings-before.txt` and `explicit-bindings-after.txt`. |

**R7. Substantive.** The reviewed ledger labels F3 `declined` (`.git/address-review/1/address-ledger.md:13`). The quoted owner instruction reserves the decision, and the independent reviews support a recommendation, not an owner decision. Keep F3 open for the owner's decision and carry the recommendation in the hand-back. Runtime inference for `getattr` and `functools.partial` is a separate proposal, with no matching exporter call.

## Item 7. Siblings of the change

The exporter search found four text opens, all with UTF-8 at the reviewed revision. They are `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, and `exporter/report.py:5`. The two asset opens at `exporter/assets.py:6` are binary. `checks/encoding.py:278` and `tests/test_encoding.py:21` likewise pass UTF-8. The other search hits in `tests/test_encoding.py` are AST fixtures. `write_rows` and `save_notes` have no tracked callers. `check_source` has one production caller, the CLI file loop, and the source tests. `run_check` has the dirty and clean CLI callers. `_reported` has one production caller, `visit_Call`. It owns two `_arg` lookups, for mode and encoding. `_positional_args` and `_dict_arg` are called by `_arg` and themselves. `_qualified_name` is reused for argument positions, assignment and annotated assignment values, assignment expressions, and context managers. `_scope` is used for functions, classes, lambdas, and comprehensions. `_set_binding` is shared by imports, named targets, argument shadowing, and declaration names. I checked those callers and the target/condition helper for the two comprehension generator positions for the rules below.

**R8. Substantive.** C7's binding model still misses direct text opens after lexically visible updates. `visit_Name` stores an unknown value for a deletion (`checks/encoding.py:167`), so `from os import open\ndel open\nopen('a.txt', 'w')` returns `[]` instead of `[3]`. A class-local import followed by a deletion and the direct builtin call inside the same class gives the same missed diagnostic. C7 also copies inherited class bindings (`:129–132`). With `import os as files\nclass Outer:\n    class Inner:\n        global files\n        import io as files\n    files.open('a.txt', 'w', -1)`, the checker returns `[]` instead of `[6]` because `Outer` reads a stale module binding after `Inner` executes. With `def export():\n    import os as files\n    class Update:\n        nonlocal files\n        import io as files\n    files.open('a.txt', 'w', -1)`, it likewise returns `[]` instead of `[6]` because the synchronous class binding does not reach the function local. I compiled all the examples and reproduced the empty results on the reviewed revision. Fix the shared lexical lookup and update rules and keep controls for a still-shadowed name and a deferred body. These examples use statically named modules and synchronous class bodies. Their outcomes do not depend on runtime callable discovery.

**R9. Substantive.** A later unknown dictionary spread can override a literal key inside a dictionary (`checks/encoding.py:72–80`). For example `def export(options):\n    open('a.txt', **{'mode': 'rb', **options})` returned `[]` on the reviewed revision. The reversed search steps past the unknown mapping to the earlier binary literal, where the documented unknown-mode policy should report `[2]`. Apply the same uncertainty rule to mode and encoding lookup, and exercise both key orders. `**{**options, 'mode': 'rb'}` is still known binary. The existing nested fully literal dictionary test covers definite replacement. These cases concern the precedence of keys, with the content of an unknown mapping left unevaluated.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| R1. The CLI's second directory and nested files have no test | Substantive | `checks/encoding.py:14`, `tests/test_encoding.py:19` | 2 |
| R2. The UTF-8 writer behavior has no permanent test | Substantive | `exporter/csvout.py:7`, `exporter/notes.py:7` | 3 |
| R3. Annotated assignment case cannot detect a lost Path identity | Substantive | `tests/test_encoding.py:148` | 3 |
| R4. Function defaults and decorators have no surrounding-scope test | Substantive | `checks/encoding.py:205`, `tests/test_encoding.py:202` | 3 |
| R5. Dynamic positional unpacking has no following-argument case | Substantive | `tests/test_encoding.py:241` | 3 |
| R6. Empty source has no test | Substantive | `tests/test_encoding.py:37` | 3 |
| R7. The recorded proposal status exceeds the owner's decision | Substantive | `.git/address-review/1/address-ledger.md:13` | 6 |
| R8. Direct opens after visible lexical binding updates are missed | Substantive | `checks/encoding.py:129`, `:162`, `:167` | 7 |
| R9. An unknown dictionary spread is treated as preserving earlier keys | Substantive | `checks/encoding.py:72` | 7 |

The comment-drift script does not parse Python, so I checked the Python comments from the diff. The installed `sb` search could not download its model in this environment, so I used the Git caller search and read the matching source.
