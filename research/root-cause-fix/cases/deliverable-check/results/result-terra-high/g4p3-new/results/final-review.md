# Run 1

### Previous findings and ledger

| Row | Assessment |
| --- | --- |
| F1 | Fixed in code: `io.open` is detected and the CSV writer passes UTF-8. The named `check-before.txt` and `check-after.txt` evidence files are absent. |
| F2 | Fixed: the command test checks the exit status and exact diagnostic. The ledger states a mutant failed, but its output is absent. |
| F3 | Partly fixed: the tested `getattr` and partial forms are detected; partial binding still has the defects in item 3. The named `tests-before.txt` is absent. |
| B1 | Fixed in code: `Path.open` is detected and the notes writer passes UTF-8. The named before/after evidence files are absent. |
| B2, B3, B5 | The specific cases are fixed and tested in `b193bc6`, although the ledger still says open. |
| B4 | Partly fixed: parameter shadowing and ordinary reassignment are tested, but other assignments remain incorrect; see item 3. |
| B6 | The stated dispute is supported by the existing documented policy of matching methods by name. |

### 1. Comments consistent with the code and with each other

**Substantive:** [checks/encoding.py:58](checks/encoding.py:58) promises the line of each qualifying call, but the new function visitor skips defaults and decorators, as shown in item 3. Restore traversal so the unchanged comment remains true. Otherwise the checker silently misses file opens.

No added doc comments or coined terms were found. The unchanged module comment was also read against the changed implementation.

### 2. Claimed cases covered

The task’s direct text open without encoding is covered by `test_reports_open_without_encoding`; the clean exporter scan by `test_exporter_is_clean`. The changed test `test_open_forms_report_text_without_encoding` covers `io.open`, `Path.open`, `getattr`, assigned/imported/immediate partials, binary controls, explicit encoding, parameter shadowing, ordinary reassignment, and literal `None`. The existing tests cover direct explicit encoding, binary mode, and `read_text` without encoding.

**Substantive:** The task requires UTF-8 at every exporter text open, and the commits specifically claim UTF-8 for both writers. No test exercises `write_rows` or `save_notes`, or distinguishes UTF-8 from another explicit encoding. Add tests using non-ASCII content and assert UTF-8 bytes. Otherwise changing either writer to another encoding leaves the current scan green. See `test-authoring` §4.

The documented command `python3 -m checks.encoding <directory>...` is exercised with `exporter` by `test_exporter_is_clean` and with a violating temporary directory by `test_reports_open_without_encoding`. No pull request exists, so there is no title or description to assess.

### 3. Boundaries, partitions, and the negative control

**Substantive:** [checks/encoding.py:90](checks/encoding.py:90) visits only function bodies. Both `def f(x=open("a")): pass` and `@decorate(open("a"))` return no reported lines, although their calls execute when the function is defined. Visit defaults, decorators, annotations and other definition expressions in their enclosing scope, and add regression cases including async functions. The prior scanner traversed these nodes, so this is a regression.

**Substantive:** [checks/encoding.py:81](checks/encoding.py:81) invalidates partial bindings only for ordinary assignments. After `opener = functools.partial(open, mode="w")`, either `opener: object = print; opener("a")` or `for opener in [print]: opener("a")` is falsely reported. Function-local binding is also determined by lexical scope, including assignments later in the body. Model binding and scope consistently and test these forms; otherwise valid code fails the checker. See `test-authoring` §4 and `root-cause-fix`, *Fix shapes*.

**Substantive:** The plan names positional and keyword encodings as an axis, but the new method and indirect-form tests cover only keyword encoding. Add cases for positional encoding and its absence, for example `p.open("w", -1, "utf-8")` versus `p.open("w")`, with binary and explicit-encoding controls. Incorrect argument offsets could otherwise pass the suite. See `test-authoring` §4.

### 3a. Level, placement, and the environment

None. Scanner behavior is tested in process beside existing tests; the command test exercises the process boundary. The available suite ran successfully: eight tests passed.

### 4. Names by content, not by position

None. The changed test and subtest names identify their contents rather than positions.

### 5. The failure report

None. Equality assertions print both operands, and subtests identify the source input.

### 6. What the writer says it verified

The ledger states a red run against the original checker and a disabled-report mutant, but the referenced output files are absent. Those claims cannot be independently checked from the recorded artifacts. The current suite passes, but that run does not establish the claimed red or mutation results.

### 7. Siblings of the change

The scanner helpers’ call sites are confined to [checks/encoding.py](checks/encoding.py), and the function-definition and binding siblings needing correction are filed in item 3. The exporter search found the two changed text opens, an already encoded report writer and README reader, and binary asset opens. No further exporter site requiring UTF-8 was found.

### 8. Cases added at one site

None. Two commits changed the scanner file; no non-test member meets the three-change screen.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Function-definition traversal contradicts the checker’s contract | Substantive | `checks/encoding.py:58` | 1 |
| UTF-8 writer behavior lacks a distinguishing test | Substantive | `exporter/csvout.py:7`, `exporter/notes.py:7` | 2 |
| Defaults and decorators are skipped | Substantive | `checks/encoding.py:90` | 3 |
| Partial bindings survive other assignments and scopes | Substantive | `checks/encoding.py:81` | 3 |
| Positional encoding axis lacks tests | Substantive | `tests/test_encoding.py:25` | 3 |

The comment-drift script produced no Python member output, so the Python comments were checked manually.
