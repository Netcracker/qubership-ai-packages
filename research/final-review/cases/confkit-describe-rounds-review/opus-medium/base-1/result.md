# Final review: `confkit.describe`

I found no defect in the shipped code. There are five substantive findings: four about the tests and one about the commit message. The writer's statement about the round tests is false for one test on a host with a UTF-8 locale.

No previous report of this form was handed over. I read the `cross-review` run directory as the writer's evidence. No pull request title or description was handed over.

## Item 1: comments consistent with the code and with each other

None. I checked the docstrings of the module, `Kind`, `describe`, and `main` against their bodies and against `parse`'s docstring. They are true and agree with each other. No comment narrates the change, and the change coins no term.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| No line for an equal value | `test_equal_values_give_no_line` |
| Sorted by section | `test_added_key_and_order` |
| Sorted by key within a section | none (finding 2a) |
| `main` prints the lines, returns 1 | `test_main_reads_utf_8_and_returns_1`, one line only (finding 2b) |
| `main` returns 0 and prints nothing | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change tells nobody to run a command.

**2a. Substantive: no test covers the order of keys within a section** (`tests/test_describe.py:14`, `test_added_key_and_order`).
- **Evidence:** its two output lines come from different sections. I changed `describe` to sort sections forward and keys in reverse, and all 8 tests passed.
- **Request:** add a case with several differing keys in one section, written out of order. For `describe("", "[server]\nport = 1\nlisten = 2\nbacklog = 3\n")`, expect the `backlog`, `listen`, and `port` lines in that order. The current code returns this.
- **If declined:** a regression in half of the specified order goes unnoticed.

**2b. Substantive: no test has `main` print more than one line** (`tests/test_describe.py:18` and `:30`).
- **Evidence:** the two `main` tests cover one line and no lines. I replaced the loop with `if lines: print(*lines)`, which puts every difference on one line, and all 8 tests passed.
- **Request:** a `main` case with two differences that asserts the whole output, for example `"added a = 1\nadded b = 2\n"`. The current code prints this.
- **If declined:** the "one line per key" output of `main` can break unnoticed. Round 2 already rewrote this printing code once (F-004).

**2c. Substantive: the commit message does not claim `main`.**
- **Where:** the message "Add describe()" leaves out the `main` hunk, `src/confkit/describe.py:42`. That hunk adds a second public function, which reads files, prints, and returns a status. `describe()` does not need it.
- **Request:** name it, for example "Add describe() and main() to show what a new configuration changes".
- **If declined:** a reader of the history does not learn that this commit added the function that compares files.

## Item 3: boundaries, partitions, and the negative control

The control for equal values is present (`test_equal_values_give_no_line`). It also covers case, quotes, and comments.

**3a. Substantive: the empty value is untested** (`src/confkit/describe.py:26`, `_kind`).
- **Evidence:** `parse` accepts `a =` and returns `""`, which `_kind` must keep apart from an absent key (`None`). I replaced both `is None` checks with `not old` and `not new`, and all 8 tests passed. The current code is right: `describe("a =\n", "a = 1\n")` returns `changed a from  to 1`.
- **Request:** add a case from an empty value to a non-empty one, and a case the other way. Both must be `changed` lines.
- **If declined:** a simplification to a truthiness check would report a key that is set to an empty value as `added` or `removed`.

## Item 3a: level, placement, and the environment

No separate finding. The `describe` tests run in one process on strings, and only the `main` tests use files. They sit in one file for the unit and share `BASE`. The UTF-8 test depends on the locale of its host; that is filed under item 6.

## Item 4: names by content, not by position

None. I checked the test names, helper names, and docstrings, and none refers to a thing by its position.

## Item 5: the failure report

None. Every assertion is a plain equality, so pytest prints both operands.

## Item 6: what the writer says it verified

The writer states: "All tests pass, and each test added in a round fails without the fix of that round." The first half holds: 8 tests pass on Python 3.9.12. For the second half, I removed each fix alone from a copy of the final code:

| Fix removed | UTF-8 locale (this host) | C locale, UTF-8 mode off |
| --- | --- | --- |
| F-001, `added` line | `test_added_key_and_order` fails | fails |
| F-002, `encoding="utf-8"` | **all 8 pass** | `test_main_reads_utf_8_and_returns_1` fails |
| F-003, `removed` line | `test_removed_key` fails | fails |
| F-004, one print per line | `test_main_prints_nothing_and_returns_0_for_equal_files` fails | fails |

**6a. Substantive: the UTF-8 test cannot fail where the locale is UTF-8** (`tests/test_describe.py:18`).
- **What is wrong:** `open()` without an encoding already reads UTF-8 there, so the test does not guard the fix of F-002. The writer's statement is false on such a host. `test-authoring` §8 asks a test to pin the locale.
- **Request:** run `main` in a child process with `LC_ALL=C`, `PYTHONUTF8=0`, `PYTHONCOERCECLOCALE=0`, and `PYTHONIOENCODING=utf-8`, and assert both the exit status and the output. The status alone is not enough, because an uncaught exception also exits with 1. I ran this form on this host: it prints the expected line on the current code, and raises `UnicodeDecodeError` with `encoding="utf-8"` removed. Then correct the statement, or repeat it after the new red run.
- **If declined:** someone can delete `encoding="utf-8"`, the suite stays green on a UTF-8 machine, and `main` fails for operators under the C locale.

The writer makes no claim about `test_changed_value` and `test_equal_values_give_no_line`, which were there before the first fix.

## Item 7: siblings of the change

None. `describe` is the only non-test caller of `parse`, and `main` is the only non-test caller of `describe`. The change alters no existing behavior. `README.md` describes the format and lists no modules or functions, so no list omits the new ones.

## Item 8: cases added at one site

None. The range `HEAD..HEAD` has no commits, so each member has one change, the uncommitted one, and the screen of three stops them all.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The UTF-8 test passes without its fix under a UTF-8 locale, so the writer's statement is false there | Substantive | `tests/test_describe.py:18` | 6 |
| The order of keys within a section is untested | Substantive | `tests/test_describe.py:14` | 2 |
| `main` is never tested with more than one line | Substantive | `tests/test_describe.py:18`, `:30` | 2 |
| An empty value, as opposed to an absent key, is untested | Substantive | `src/confkit/describe.py:26` | 3 |
| The commit message does not claim `main` | Substantive | draft message "Add describe()", hunk `src/confkit/describe.py:42` | 2 |

`comment-drift.py` printed nothing in either mode because it does not parse Python, so I collected the members by hand; no doc-comment skill for Python is installed here, so item 1 applies only what the form itself states; and the snapshot commits of the `cross-review` rounds are not in this repository, so I tested each fix by removing it from the final code, not by running the code of each round.
