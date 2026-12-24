I've finished reading the change and trying mutations in a scratch copy, so here is the report.

# Final review: "Add describe()"

I reviewed the untracked `src/confkit/describe.py` and `tests/test_describe.py` on `d303a02`. There is no earlier report of this form, and no pull request text was handed over. I found no defect in the shipped code. The three substantive findings are all about the tests.

### Item 1: comments consistent with the code and with each other

None. I checked the module docstring and those of `Kind`, `describe` and `main` against the code, `parser.py` and the README. All are true, and none narrates the change. The change coins no term.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| No line for an equal value | `test_equal_values_give_no_line` |
| Sorted by section and key | **Not exercised**, see below |
| `main` prints the lines and returns 1 | `test_main_reads_utf_8_and_returns_1` |
| `main` returns 0 with no differences | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change gives no command line to run.

- **Substantive, `tests/test_describe.py:14`: `test_added_key_and_order` does not test the order.** Its two differing keys already appear in sorted order in the input, and each is in a different section. I replaced `sorted(old.keys() | new.keys())` with `{**old, **new}`, which gives file order, and all 8 tests still passed.
  - **Request:** use an input whose file order differs from the sorted order, both between sections and between keys of one section. For example, compare an empty text with `[server]\nlisten = 80\nbacklog = 5\n[metrics]\nlisten = 9100\n`. The expected order is `metrics.listen`, `server.backlog`, `server.listen`.
  - **If declined:** the order the task requires can be lost with a green suite.
- **Taste, draft commit message "Add describe()": it does not mention `main`.** `main` is a second public function that `describe()` does not need. A message such as "Add describe() and main() to show what a new configuration changes" would claim the whole change.

### Item 3: boundaries, partitions, and the negative control

The equal-value and equal-file controls are present.

- **Substantive, `tests/test_describe.py`: no test has an empty value.** The parser accepts `listen =` and returns `""`, which must stay distinct from an absent key. The code handles this correctly today: `a = 1` to `a =` is reported as changed, and adding `a =` as added. Three separate mutations each left all 8 tests green:
  - `if old is None` became `if not old`.
  - `if new is None` became `if not new`.
  - The comparison treated a missing key and an empty value as equal.
  - **Request:** add cases for a value that becomes empty, an empty value that gets a value, and a key with an empty value that is added or removed.
  - **If declined:** a truthiness check could report a cleared key as removed, or hide an added empty key, unnoticed.

### Item 3a: level, placement, and the environment

None. `describe` is tested in-process, `main` is tested through temporary files, and the new tests share `BASE`.

### Item 4: names by content, not by position

None. No test name, comment or message refers to anything by position.

### Item 5: the failure report

None. Every assertion is a bare pytest `assert` on an equality, which prints both operands.

### Item 6: what the writer says it verified

The writer states: "All tests pass, and each test added in a round fails without the fix of that round."

- **Substantive, `tests/test_describe.py:18`: that claim does not hold in general for `test_main_reads_utf_8_and_returns_1`.** I removed `encoding="utf-8"` from `main`, the fix of F-002. The test still passed under this machine's `C.UTF-8` locale, under `en_US.UTF-8`, and under `LC_ALL=C`. It failed only under `en_US.ISO8859-1`.
  - **Request:** run `main` in a subprocess with `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 PYTHONIOENCODING=utf-8`. With those settings on Python 3.9, the current code prints the right line and the code without the fix raises `UnicodeDecodeError`.
  - **If declined:** the encoding fix can be reverted with a green suite on an ordinary UTF-8 machine.

### Item 7: siblings of the change

None. `parse` has one caller outside the tests, `describe` (two calls on one line), and the change does not alter `parse`. `main` contains the only `open` call in the package. No list or page enumerates the modules, and no text states behavior that the change makes false.

### Item 8: cases added at one site

None. The review record has one class with fixes after two rounds: F-001 (added) and F-003 (removed), on which line each kind of difference gets. It stopped at *Find the pattern*, because the branches in `_line` complete a case analysis over the closed set `Kind`. A differing key is present only in the new text, only in the old, or in both, so there is no fourth kind to miss. F-002 and F-004 are separate decisions in `main`, each fixed once. The history adds no member: the range has no commits, and the uncommitted change counts as one.

### Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The order test passes when the lines come in file order | Substantive | `tests/test_describe.py:14` | 2 |
| No test distinguishes an empty value from an absent key | Substantive | `tests/test_describe.py` | 3 |
| The UTF-8 test passes without its fix under a UTF-8 locale, contrary to the writer's claim | Substantive | `tests/test_describe.py:18` | 6 |
| The commit message does not mention `main` | Taste | Draft commit message, "Add describe()" | 2 |

The drift script printed nothing for these Python files, so I read every member by hand, and the Python doc-comment skill (`pythondoc-authoring`) is not installed, so its checklist was not run.
