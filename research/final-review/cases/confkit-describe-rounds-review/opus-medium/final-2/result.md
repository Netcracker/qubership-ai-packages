I've finished checking the change against the form, including mutation runs on a scratch copy; the report follows. No repository file was changed.

# Final review: `confkit.describe`

No previous report of this form was handed over.

## Item 1: comments consistent with the code and with each other

None. I read all four docstrings in `src/confkit/describe.py` (module, `Kind`, `describe`, `main`) against the code, `parser.py`, `README.md` and the task statement. I also checked for uncommented expressions that could be misread and for coined terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| only keys whose value differs | `test_equal_values_give_no_line` |
| sorted by section and key | `test_added_key_and_order`, only in part (finding 2.1) |
| `main` prints the lines and returns 1 | `test_main_reads_utf_8_and_returns_1` |
| `main` returns 0 where there are none | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change adds no command for anyone to run. No pull request text was handed over.

**2.1 The sort order is tested only in part. Substantive.** `tests/test_describe.py:14`, `test_added_key_and_order`.
- **Problem:** The expected output has one unsectioned key and one `server` key, so no two keys share a section. In a scratch copy, two wrong orders passed the whole suite:
  - sorting by section alone, with the keys of a section in reverse;
  - sorting by the printed label `section.key`.
- **If declined:** either regression ships unnoticed. Sorting by label puts `server.backlog` before an unsectioned `zone`.
- **Request:** use an input that separates these orders. `describe(BASE, "zone = a\n" + BASE + "port = 1\nbacklog = 5\n")` should equal `["added zone = a", "added server.backlog = 5", "added server.port = 1"]`. The current code returns exactly that.

**2.2 The commit message does not claim `main`. Substantive.** Draft commit message, "Add describe()"; the hunk is `src/confkit/describe.py:42-51`.
- **Problem:** `main(paths)` is a second public function that reads files, prints and returns a status. `describe()` does not need it, and the message leaves it out.
- **If declined:** the history does not say where the file comparison and its 0/1 result came from.
- **Request:** claim both, for example "Add describe() and main() to show what a new configuration changes".

## Item 3: boundaries, partitions, and the negative control

The negative control is present: equal texts and equal files give no line.

**3.1 No test uses an empty value. Substantive.** `src/confkit/describe.py:19` and `:26-29`; the case is missing from `tests/test_describe.py`.
- **Problem:** The parser returns `""` for `listen =`, and the code tells that apart from an absent key only through `None`. In a scratch copy, two mutations that treat `""` as absent passed the whole suite, one in `_kind` and one in the comparison on line 19. The current code is correct.
- **If declined:** a simplification to `if not old` would report an empty value that was set to `80` as `added`. The same slip in the comparison would drop the line for a removed empty key.
- **Request:** add two cases:
  - `describe("[server]\nlisten =\n", BASE) == ["changed server.listen from  to 80"]`
  - `describe("[server]\nlisten =\n", "[server]\n") == ["removed server.listen (was )"]`

## Item 3a: level, placement, and the environment

None. `describe` is tested in process, `main` through `tmp_path` and `capsys`, and the tests sit in the file named for the module and share `BASE`. The locale that the UTF-8 test depends on is finding 6.1.

## Item 4: names by content, not by position

None. I checked the test names, member names and docstrings; none refers to a thing by position.

## Item 5: the failure report

None. Every assertion is an equality on a list, a string or a return code, so pytest prints both operands. There are no messages and no parameterized ids.

## Item 6: what the writer says it verified

The writer states: "All tests pass, and each test added in a round fails without the fix of that round." The first half holds: 8 passed. The second half holds for three of the four tests: `test_added_key_and_order`, `test_removed_key` and `test_main_prints_nothing_and_returns_0_for_equal_files`.

**6.1 The UTF-8 test passes without its fix. Substantive.** `tests/test_describe.py:18`, `test_main_reads_utf_8_and_returns_1`, and the writer's sentence quoted above.
- **Problem:** With `encoding="utf-8"` removed from `main`, all 8 tests still pass here under `C.UTF-8`, and also under `LC_ALL=C`, because Python switches to UTF-8 there. The test fails only under `LC_ALL=en_US.ISO8859-1`, or under `LC_ALL=C` with `PYTHONUTF8=0` and `PYTHONCOERCECLOCALE=0`. The test assumes a locale it does not pin (`test-authoring` §8, row *The network or the platform*).
- **If declined:** the fix of F-002 can be reverted with a green suite on an ordinary UTF-8 machine, and the writer's statement stays false.
- **Request:** run `main` in a subprocess with the locale pinned: `LC_ALL=C`, `PYTHONUTF8=0`, `PYTHONCOERCECLOCALE=0`, and `PYTHONIOENCODING=utf-8` for the output. In that environment the current code printed `changed name from a to é`, and the code without the fix raised `UnicodeDecodeError`. Correct the statement, or name the locale of the failing run.

## Item 7: siblings of the change

None. `parse`, the one helper the change relies on, has no callers outside `describe.py` except two in `tests/test_parser.py`, and its behavior is unchanged. `README.md` describes the format and lists no functions, so nothing there became stale.

## Item 8: cases added at one site

None. From the review rounds I collected one class with fixes after two rounds, F-001 and F-003 (the branches of `_line`). It stopped at *Find the pattern*, because the branches are a case analysis over the closed set `Kind`, which is now complete. The range holds no commits, so no other member reached the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 2.1 The sort order is tested only in part | Substantive | `tests/test_describe.py:14` | 2 |
| 2.2 The commit message does not claim `main` | Substantive | Draft commit message, "Add describe()" | 2 |
| 3.1 No test uses an empty value | Substantive | `src/confkit/describe.py:19`, `:26-29` | 3 |
| 6.1 The UTF-8 test passes without its fix, contrary to the writer's statement | Substantive | `tests/test_describe.py:18` | 6 |

`comment-drift.py` does not parse Python, so both of its runs printed nothing and I read the members by hand; the Python doc-comment skill, `pythondoc-authoring`, is not installed, so item 1 applied only what the form itself states.
