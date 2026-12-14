# Round 1 (0bfa20b..9086fe8)

## 1. Comments consistent with the code and with each other

**Substantive — checks/encoding.py:12:** The new docstring says the check reads calls through an assigned `functools.partial`, but it misses nested assigned partials:

```python
opener = functools.partial(open, mode="w")
other = functools.partial(opener)
other("a")
```

`check_source` returns `[]`. `_partial` stores the first binding as a tuple, and `visit_Call` unwraps only one tuple. Resolve the partial chain and test this case. The unchanged `check_source` docstring is consistent with its intended contract; no other changed or adjacent comments introduced a finding.

## 2. Claimed cases covered

- Missing `io.open` and `Path.open` encodings: `test_direct_open_forms`.
- Missing `read_text` and `write_text` encodings: `test_read_text_without_encoding` and `test_direct_open_forms`.
- Binary and encoded calls: `test_binary_open_is_not_reported`, `test_open_with_encoding_is_not_reported`, and the direct and indirect form cases.
- The reported `getattr` and assigned partial forms: `test_indirect_open_forms`.
- CLI diagnostic and failure status: `test_reports_open_without_encoding`; clean exporter status: `test_exporter_is_clean`.
- **Substantive — tests/test_encoding.py:66:** The task requires UTF-8 in every exporter text call, but the exporter check accepts any explicit encoding. Replacing either changed UTF-8 argument with `ascii` leaves that check green. Add a test that distinguishes UTF-8, such as a non-ASCII output case or a structural UTF-8 check.

The changed module documents `python3 -m checks.encoding <directory>...`; `test_exporter_is_clean` runs that module on `exporter` and verifies its successful status. No pull request title, description, or merge base was handed over, so those claims were not reviewed. The commit subjects cover the behavioral hunks.

## 3. Boundaries, partitions, and the negative control

The C1 rule covers bare and attribute calls, mode and encoding positions, text, binary, and unknown modes. The tests cover representative cases and binary and encoded controls. The C2 rule has missing-encoding and clean controls. The C3 rule has text, binary, encoded, bound, and call-time argument cases.

**Substantive — checks/encoding.py:73 and checks/encoding.py:95:** Binding tracking does not respect shadowing or all reassignments. Both of these report line 3 even though `opener` can refer to an unrelated callable:

```python
opener = functools.partial(open, mode="w")
def f(opener):
    opener("a")
```

```python
opener = functools.partial(open, mode="w")
opener: object = other
opener("a")
```

Track bindings according to the scope and assignment forms, and test shadowing and reassignment alongside a valid inherited binding. The nested-partial case is filed under item 1.

## 3a. Level, placement, and the environment

The checker has direct unit tests and a subprocess integration test. The exporter check runs in the existing unittest suite. `python3 -m unittest discover -s tests -t .` passed all nine tests.

## 4. Names by content, not by position

None. Test names and parameterized cases identify their contents rather than an ordinal.

## 5. The failure report

None. The changed assertions use equality assertions, and the parameterized cases include the source in the failure context.

## 6. What the writer says it verified

The plan records that replacing `_reported` with `return False` makes the CLI regression test fail, and that the indirect cases fail against the review head and pass after the fix. It also records the exporter check before and after the two encoding changes.

## 7. Siblings of the change

The changed checker helpers are used within `checks/encoding.py`; `check_source` is called by the CLI and tests. The exporter search found the changed `io.open` and `Path.open` calls, encoded `read_text`, and binary asset calls. The nested-partial and shadowing siblings are filed above. No stale description of the old behavior was found.

## 8. Cases added at one site

None. Three commits changed the checker file, but they did not each add cases to the same decision: one addressed direct calls, one changed a test, and one added indirect-call handling.

## Ledger assessment

| Row | Assessment |
| --- | --- |
| F1 | Supported: `io.open` is recognized, the CSV call passes UTF-8, and direct-call and exporter tests cover the original finding. |
| B1 | Supported: `Path.open` is recognized, the notes call passes UTF-8, and direct-call and exporter tests cover the original finding. |
| F2 | Supported: the test asserts both the exact diagnostic and status; the plan records a failing mutation. |
| F3 | The two original reported examples are fixed and tested. The broader C3 rule is not fully met because nested partials are missed and binding shadowing can produce false reports. The ledger should reflect those remaining defects until they are fixed. |

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Nested assigned partials are missed | Substantive | checks/encoding.py:65 | 1 |
| Exporter tests do not establish UTF-8 | Substantive | tests/test_encoding.py:66 | 2 |
| Partial bindings survive shadowing and annotated reassignment | Substantive | checks/encoding.py:73 | 3 |

The comment-drift script produced no Python member output; I inspected the Python diff and per-file commit history directly.

# Round 2 (9086fe8..867153e)

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| Nested assigned partials are missed | Reshaped | Nested partials are covered at `tests/test_encoding.py:69`, but other reachable bindings remain missed, as described under item 3. |
| Exporter tests do not establish UTF-8 | Holds | `test_text_operations_use_utf8` checks non-ASCII reads and writes; the plan records an ASCII mutation. |
| Partial bindings survive shadowing and annotated reassignment | Reshaped | The reported parameter and annotated-assignment cases pass at `tests/test_encoding.py:70–71`; nested scope and loop cases remain under item 3. |

## 1. Comments consistent with the code and with each other

**Substantive — `checks/encoding.py:12`:** The module docstring says the check reads calls through an assigned partial, but reachable calls are still missed in nested-scope and loop cases. Correct the binding analysis described in item 3 so the statement holds. This is the same contract problem identified in the previous review, reshaped by the new implementation. Python docstring contract: `pythondoc-authoring` §1 and §3.

No added comments or docstrings appear in this diff. I checked the unchanged module and `check_source` docstrings against the changed code.

## 2. Claimed cases covered

- Conditional reassignment, nested partials, shadowing parameters, annotated reassignment, and a path named `io`: `test_bindings_and_shadowing`.
- Non-ASCII README input and notes, report, and CSV output: `test_text_operations_use_utf8`.
- Binary copying: `test_asset_is_copied_byte_for_byte`.
- Direct, indirect, binary, and encoded calls and CLI diagnostics: `test_direct_open_forms`, `test_indirect_open_forms`, `test_binary_open_is_not_reported`, `test_open_with_encoding_is_not_reported`, and `test_reports_open_without_encoding`.
- The documented command `python3 -m checks.encoding <directory>...` is exercised on `exporter` by `test_exporter_is_clean`.

No pull request title, description, or merge base was supplied. The commit subjects cover the changed behavior.

## 3. Boundaries, partitions, and the negative control

**Substantive — `checks/encoding.py:128`:** The local-name scan descends into nested scopes. With a module-level partial and an assignment to its name inside a nested function, the outer function’s call is omitted even though it reaches the module binding:

```python
opener = functools.partial(open, "a", "w")
def outer():
    def inner():
        opener = other
    opener()
```

`check_source` returns `[]` instead of `[5]`. Respect lexical scope when collecting local names and test this case with a shadowing control. This is ledger row R6.

**Substantive — `checks/encoding.py:89` and `checks/encoding.py:96`:** `io_is_path` is shared across branches. An assignment to `io` in one branch changes argument classification in the other; for example, `io.open("a", "w", -1)` in the `else` branch after `io = Path("a")` in the `if` branch is missed. Track receiver bindings by control-flow path and test both branches. This is R7.

**Substantive — `checks/encoding.py:42`:** A path passed as a parameter named `io` is treated as the module. `def f(io): io.open("w", -1, "utf-8")` reports line 2 even though the positional encoding is present. Resolve the receiver within its scope and test both a path parameter and the module. This is R8.

**Substantive — `checks/encoding.py:81`:** A loop body is visited as though it necessarily runs. An assignment in `for x in []` removes a partial binding used after the loop; `check_source` returns `[]` instead of `[4]`. Merge bindings for zero and executed iterations and test both paths. This is R9.

**Substantive — `checks/encoding.py:42`:** An alias of the `io` module is classified as a path receiver. For `import io as streams; streams.open("a", "w", -1)`, the third positional argument is mistaken for an encoding, hiding the missing one. Resolve module aliases and test missing and explicit positional encodings. This is R10.

These cases fall on the plan’s stated scope, branch, receiver, and binding axes. The tests provide encoded and binary controls, but do not cover the paths above. See `test-authoring` §4, “A bug fix is tested over the rule the bug broke.”

## 3a. Level, placement, and the environment

The checker is tested through `check_source` and through its subprocess CLI; exporter behavior is tested through its public functions. The check runs in the existing suite. `python3 -m unittest discover -s tests -t .` passed all 11 tests.

## 4. Names by content, not by position

None. The changed test names and subtest inputs identify their contents.

## 5. The failure report

None. Changed assertions compare operands with `assertEqual`; source-based cases include the source in the subtest and assertion context.

## 6. What the writer says it verified

The plan records before-and-after failures for the five binding cases, a mutation returning `False` from `_reported`, and an ASCII mutation of CSV output. These supply failure evidence for the stated tests.

## 7. Siblings of the change

`_resolve_func` is called by `_partial` and `visit_Call`; `_partial` is called by `visit_Assign`; `_reported` is called by `visit_Call`; `check_source` is called by the CLI and tests. The reachable binding and receiver siblings found in those paths are filed under item 3.

The exporter search found four text operations with explicit UTF-8 and binary asset calls. No stale description of the old exporter behavior was found.

## 8. Cases added at one site

None. The reviewed range has one commit changing `checks/encoding.py`; the previous report’s binding request is carried by that commit. This range does not have three separate steps adding cases to one decision.

## Ledger assessment

| Row | Assessment |
| --- | --- |
| F1, B1 | Supported for the reported direct calls: CSV and notes pass UTF-8, and direct-call and exporter tests cover them. |
| F2 | Supported by the exact CLI diagnostic and status assertions and the recorded mutation. |
| F3 | Supported for the reported indirect forms by `test_indirect_open_forms`; broader reachable-binding defects remain open in R6 and R9. |
| R1 | Supported for the reported conditional reassignment by `test_bindings_and_shadowing`. |
| R2 | Supported for the reported nested partial by `test_bindings_and_shadowing`. |
| R3 | Supported for the reported parameter and annotated-assignment examples by `test_bindings_and_shadowing`. |
| R4 | Supported for the reported assigned path named `io`; other receiver-binding cases remain open in R7, R8, and R10. |
| R5 | Supported by the non-ASCII exporter test and the recorded ASCII mutation. |
| R6–R10 | Open and substantive. Each remains reproducible or follows directly from the receiver classification, as detailed in item 3. |

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Partial-call documentation overstates coverage | Substantive | `checks/encoding.py:12` | 1 |
| Nested scope assignments hide an outer binding | Substantive | `checks/encoding.py:128` | 3 |
| An `io` assignment changes the other branch’s classification | Substantive | `checks/encoding.py:89` | 3 |
| A path parameter named `io` uses module argument positions | Substantive | `checks/encoding.py:42` | 3 |
| A loop assignment hides a binding when the loop does not run | Substantive | `checks/encoding.py:81` | 3 |
| An `io` module alias uses path argument positions | Substantive | `checks/encoding.py:42` | 3 |

The comment-drift script produced no Python member output; I inspected the Python diff and per-file history directly.
