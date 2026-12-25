I've finished the checks and am now writing up the report.

# Final review: uncommitted `describe()` / `main()` on `d303a02`

The code meets the cases in the task statement, and the 8 tests pass with `PYTHONPATH=src`. Without it, both test files fail to import `confkit`. The problems are in what the tests can catch, in one claim in your report, and in the commit message.

`comment-drift.py HEAD` and `--history HEAD` printed nothing, apparently because both files are untracked, so I read the members by hand. I used `final-review`, `test-authoring`, `english-developer-style` and `root-cause-fix`. No Python doc-comment skill (`pythondoc-authoring`) is installed in the skills directory.

## 1. Comments consistent with the code and with each other
None. I checked the module, `Kind`, `describe` and `main` docstrings against the code and `parser.py`. There are no inline comments, and the change coins no terms.

## 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| No line for an equal value | `test_equal_values_give_no_line` |
| Sorted by section and key | **none that can tell** (finding A) |
| `main` prints the lines and returns 1 | `test_main_reads_utf_8_and_returns_1`, one line only (finding D) |
| `main` returns 0 when there are no differences | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change adds no commands for anyone to run.

**A. Substantive: the sort order is not really tested** (`tests/test_describe.py:14`). The input's file order already equals the expected order, and sorting by the printed label gives the same result. I replaced the sort with `{**old, **new}` (file order), and separately with a sort by label. All tests passed both times.

Request: add this case, where file order, label order and (section, key) order differ:

```python
describe("", "z = 1\n[b]\nk = 1\n[a]\ny = 1\nx = 1\n") == ["added z = 1", "added a.x = 1", "added a.y = 1", "added b.k = 1"]
```

If declined, a regression in the ordering goes unnoticed.

**B. Substantive: the commit message leaves out `main`** (`src/confkit/describe.py:45`). "Add describe()" does not claim the second function, which reads files, prints and returns a status. Request: claim it, for example "Add describe() and main() to show what a new configuration changes". If declined, the history does not show where `main` came from.

## 3. Boundaries, partitions, and the negative control
The negative control (equal values) is present.

**C. Substantive: no test has an empty value or an invalid line.**
- The parser accepts `listen =`. If `_kind` used `if not old` instead of `if old is None`, an empty value changed to `80` would be reported as `added`, and all tests still pass. Request: `describe("[server]\nlisten =\n", BASE) == ["changed server.listen from  to 80"]`.
- A line with no `=` makes `describe` raise `ValueError`. Request: a `pytest.raises(ValueError)` case. If declined, a change that silently skips bad lines would not be caught here.

**D. Substantive: `main` is never tested with two differences** (`tests/test_describe.py:18`). Replacing the loop with `if lines: print("".join(lines))` passes every test. Request: give one `main` test two differing keys and assert both lines.

**E. Taste: a file with a UTF-8 byte order mark** (`src/confkit/describe.py:49`). `main` raises `ValueError` on a file that starts with a BOM followed by `[server]`; I ran this. `encoding="utf-8-sig"` would accept it. Neither the task nor the README mentions a BOM.

**F. Taste: some labels are ambiguous** (`src/confkit/describe.py:36`). Key `b.c` in `[a]` and key `c` in `[a.b]` both print as `a.b.c`. Moving one to the other prints `removed a.b.c (was 1)` and `added a.b.c = 1`. An empty key in `[s]` prints as `s`. The task's `section.key` format causes the first, so changing it is your call.

## 3a. Level, placement, and the environment
None. The tests are small, in-process, and in the unit's own test file; `tmp_path` is enough for `main`. The repository has no CI configuration.

## 4. Names by content, not by position
None. I checked the member names, test names and messages.

## 5. The failure report
None. Every assertion is an equality that prints its operands, and there are no parameterized cases.

## 6. What the writer says it verified

**G. Substantive: "each test added in a round fails without the fix of that round" is false for the UTF-8 test.** With `encoding="utf-8"` removed, `test_main_reads_utf_8_and_returns_1` still passes under the default `C.UTF-8` locale and under `LC_ALL=C` (Python 3.9.12). It failed only when I forced a Latin-1 locale. The round 1 finding's "under the C locale" does not reproduce here either.

Request: make the test independent of the locale, then correct the claim. This patch inside the test failed without the fix and passed with it:

```python
monkeypatch.setattr(confkit.describe, "open", functools.partial(open, encoding="latin-1"), raising=False)
```

If declined, someone can remove the encoding and the tests stay green on a UTF-8 machine.

## 7. Siblings of the change
None. `describe` is the only caller of `parse` outside the parser tests, `main` is the only code in `src` that opens files, and the README states no behavior that this change makes false.

## 8. Cases added at one site
None. The review record has one class with fixes from two rounds (F-001 and F-003, the branches in `_line`). Those branches cover the closed three-member `Kind` set, which is the property itself, so it stops at the "find the pattern" step. F-002 and F-004 are separate single fixes, and there is no commit history for these files.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A. Sort order not really tested | Substantive | `tests/test_describe.py:14` | 2 |
| G. UTF-8 test passes without its fix | Substantive | `tests/test_describe.py:18` | 6 |
| C. Empty value and invalid line untested | Substantive | `tests/test_describe.py` | 3 |
| D. `main` untested with two differences | Substantive | `tests/test_describe.py:18` | 3 |
| B. Commit message leaves out `main` | Substantive | message "Add describe()" | 2 |
| E. BOM file raises `ValueError` | Taste | `src/confkit/describe.py:49` | 3 |
| F. Ambiguous labels | Taste | `src/confkit/describe.py:36` | 3 |

I changed nothing in the repository and committed nothing; the trial edits were made on a copy in the scratchpad.
