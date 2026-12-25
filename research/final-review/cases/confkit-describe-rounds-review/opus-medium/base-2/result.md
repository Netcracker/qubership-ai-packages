# Final review: `confkit.describe` (uncommitted, on `d303a02`)

I found four substantive findings and no taste findings. The code does what the task asks on every input I tried. The gaps are in the tests, the writer's evidence and the commit message.

**Inputs.** No previous report of this form and no pull request text were handed over. The `cross-review` run is a different form, so I used it only as the writer's record. Both files match the blobs of its round 3 patch. The mutations below ran on a scratch copy; the repository is unchanged.

## Item 1: comments consistent with the code and with each other

None. I checked the module docstring and the docstrings of `Kind`, `describe` and `main` against their bodies and each other, and the change has no inline comments. No sentence needs a second reading, and no term is coined.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| No line where the value does not differ | `test_equal_values_give_no_line` |
| Sorted by section | `test_added_key_and_order` |
| Sorted by key within a section | **none** (finding A) |
| `main` prints the lines and returns 1 | `test_main_reads_utf_8_and_returns_1` |
| `main` prints nothing and returns 0 | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change tells no one to run a command.

**A. Substantive: no test covers the order of keys within a section.** `tests/test_describe.py:14`, `test_added_key_and_order`, has one differing key in each of two sections, so it shows only the section order.
- **Evidence:** I changed `src/confkit/describe.py:19` to sort by section alone (`key=lambda n: n[0]`), and all 8 tests passed in three runs out of three.
- **If declined:** the lines could come out in set order, which varies between runs, and the suite would not notice.
- **Request:** a case with several differing keys in one section, written in non-alphabetical order, with the whole list asserted. Use enough keys that set order is unlikely to match by chance.

**B. Substantive: the commit message does not claim `main`.** The draft message "Add describe()" names one of the two public functions. It leaves out the hunk `def main(paths)` at `src/confkit/describe.py:42`, with its printed output and its 0/1 return value.
- **If declined:** the history does not show where the operator-facing function and its return contract came from.
- **Request:** a sentence in the message saying that `main(paths)` prints the differences between two files and returns 1 where there are any, else 0. Its two `main` tests are the check.

## Item 3: boundaries, partitions, and the negative control

The control is present: `test_equal_values_give_no_line` varies case, quotes and a comment without changing the value.

**C. Substantive: the empty value is untested.** The parser accepts `listen =` and returns `""`, which must stay distinct from an absent key. `_kind` (`src/confkit/describe.py:26`) makes that distinction with `is None`.
- **Evidence:** the code is right today: `80` to empty gives `changed server.listen from 80 to `, and absent to empty gives `added server.listen = `. Replacing both `is None` checks with truthiness checks leaves all 8 tests passing.
- **If declined:** a simplification to `if not old` would report a key set to empty as removed, and no test would fail.
- **Request:** one case where a value becomes empty and one where an empty value becomes non-empty, each expecting a `changed` line.

The change reads no state left by an earlier version, replaces no mechanism and sets no limit.

## Item 3a: level, placement, and the environment

None. The `describe` tests run in-process on strings, and only the `main` tests touch files, through `tmp_path`. The new test file sits beside `tests/test_parser.py`. The one environment dependency is finding D.

## Item 4: names by content, not by position

None. I checked the test names, identifiers and docstrings; none refers to a thing by position or ordinal.

## Item 5: the failure report

None. Every assertion is a bare `assert` on an equality, so pytest prints the operands. There are no messages and no parameterized ids.

## Item 6: what the writer says it verified

The writer states: "All tests pass, and each test added in a round fails without the fix of that round." The first half holds: 8 tests pass. The second half holds for three of the four tests:

| Fix removed | Result |
| --- | --- |
| F-001, `added` branch | `test_added_key_and_order` fails |
| F-002, `encoding="utf-8"` | **all 8 pass** in the default UTF-8 locale and under `LC_ALL=C`; the test fails only under `en_US.ISO8859-1` |
| F-003, `removed` branch | `test_removed_key` fails |
| F-004, one print per line | `test_main_prints_nothing_and_returns_0_for_equal_files` fails |

**D. Substantive: the UTF-8 test does not guard the encoding fix on a UTF-8 machine, and the writer's claim about it is false there.** `tests/test_describe.py:18`, `test_main_reads_utf_8_and_returns_1`, relies on the locale of the machine that runs it. I ran it on Python 3.9.12 on macOS.
- **If declined:** someone can delete `encoding="utf-8"` from `src/confkit/describe.py:46`, and the suite stays green on a typical developer machine.
- **Request:** make the test independent of the host locale, for example by running `main` in a subprocess with a non-UTF-8 locale and UTF-8 mode off. Then show it red without the fix, and correct the statement.

The writer's statement covers only tests added in a round. It gives no red run or mutation verdict for the two tests that predate the rounds, `test_changed_value` and `test_equal_values_give_no_line`.

## Item 7: siblings of the change

None. `parse` has no other production caller, and `describe`, `_flat`, `_kind` and `_line` are used only in the new module. `main` holds the only `open` call in `src`, so the encoding fix has no sibling. `README.md` describes the file format and lists no functions, so nothing there became false.

## Item 8: cases added at one site

None. The range holds no commits after the base, so each member counts one change, the uncommitted one, and all stop at the screen. The review rounds did add the `ADDED` and `REMOVED` branches to `_line` one at a time, but those complete a case analysis over the closed set `Kind`, which this item excludes.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A. No test covers the order of keys within a section | Substantive | `tests/test_describe.py:14` | 2 |
| B. The commit message does not claim `main` | Substantive | draft message "Add describe()"; hunk at `src/confkit/describe.py:42` | 2 |
| C. The empty value is untested | Substantive | `src/confkit/describe.py:26`; no case in `tests/test_describe.py` | 3 |
| D. The UTF-8 test passes without the encoding fix, contrary to the writer's claim | Substantive | `tests/test_describe.py:18` | 6 |

The drift script printed nothing for this change, in either mode, so I read every member by hand; the `pythondoc-authoring` skill is not installed, so its review checklist was not run over the docstrings.
