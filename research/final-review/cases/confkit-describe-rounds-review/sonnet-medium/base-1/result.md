# Final review: `describe()` and `main()` (uncommitted, on `d303a02`)

The code does what the task asks on the inputs I tried, and the 8 tests pass (Python 3.9.12, pytest 8.4.2). **The writer's claim that each round's tests fail without that round's fix is not true here.** `test_main_reads_utf_8_and_returns_1` still passes with the encoding fix removed. There are also gaps in the tests, one input that gives wrong output (a byte-order mark), and a commit message that omits `main()`.

I changed no repository files. The deliberately broken variants ran on copies in the scratchpad.

## Item 1: Comments consistent with the code and with each other

The drift script printed nothing because it parses only JVM languages, so I read the docstrings by hand. The module, `Kind`, `describe` and `main` docstrings match the code. There are no inline comments or coined terms.

- **Taste, `src/confkit/describe.py:43`:** `main`'s docstring does not say that `paths` is the old file, then the new one. Swapping them turns "added" into "removed". Saying "the old file and the new file" would make the order explicit.

## Item 2: Claimed cases covered

| Claimed case | Test |
| --- | --- |
| `added …` line | `test_added_key_and_order` |
| `removed … (was …)` line | `test_removed_key` |
| `changed … from … to …` line | `test_changed_value` |
| No line for equal values | `test_equal_values_give_no_line` |
| Sorted by section and key | `test_added_key_and_order`, only in part (below) |
| `main` prints the lines and returns 1 | `test_main_reads_utf_8_and_returns_1` (one line only) |
| `main` returns 0 and prints nothing | `test_main_prints_nothing_and_returns_0_for_equal_files` |

The change tells nobody to run a command.

- **Substantive, `tests/test_describe.py:14`: the sort order is only partly tested.** No test has two keys in one section. The input is also already in sorted order, apart from what the set union shuffles. Sorting by the printed label, or by section alone, passes all 8 tests (four hash seeds each). If declined, a regression in the order goes unnoticed. Add `describe("", "zeta = a\n[server]\nlisten = 80\nbacklog = 5\n")`, expecting `zeta`, then `server.backlog`, then `server.listen`.
- **Substantive, commit message "Add describe()": `main()` is not claimed.** The message leaves out a second public function, its output and its exit result. If declined, someone reading `git log` cannot tell that this commit added them. For example: "Add describe() and main() to report what a new configuration changes", plus a body sentence: "`main(paths)` prints one line per differing key of two files and returns 1 if there are any, else 0; `tests/test_describe.py` covers both results."

## Item 3: Boundaries, partitions, and the negative control

The unchanged-value control is present. This is a new feature, so there is no bug rule to test over, and it replaces no mechanism, limit or stored state.

- **Substantive, `src/confkit/describe.py:27-29`: the empty value is untested.** `key =` is valid and parses to `""`. Changing `is None` to a truthiness check would report an emptied value as removed, and all 8 tests still pass. Add `describe(BASE, "[server]\nlisten =\n")`, expecting `["changed server.listen from 80 to "]`, and the reverse direction.
- **Substantive, `src/confkit/describe.py:46`: a byte-order mark produces false differences.** `describe("\ufeffname = a\n", "name = a\n")` returns `['added name = a', 'removed \ufeffname (was a)']`, although no value differs. `main` passes a UTF-8 BOM through to this. By reading the parser, a BOM before `[section]` would raise `ValueError` instead. If declined, files saved with a BOM are misreported or rejected. Open with `encoding="utf-8-sig"` and test a file with a BOM against one without.

## Item 3a: Level, placement, and the environment

None. The tests are small, in-process (using `tmp_path` for files), in the file named for the module, and need no optional service.

## Item 4: Names by content, not by position

None. No name, comment or message refers to anything by position.

## Item 5: The failure report

None. Every assertion is an equality that prints its operands, and there are no parameterized cases.

## Item 6: What the writer says it verified

The writer reports that all tests pass and that each round's tests fail without that round's fix. I checked this by removing each fix by hand, since the round snapshot refs are not in this repository.

| Fix removed | Result |
| --- | --- |
| `added` branch | `test_added_key_and_order` fails |
| `removed` branch | `test_removed_key` fails |
| Per-line `print` | the equal-files test fails |
| `encoding="utf-8"`, default (UTF-8) and `C` locales | **all 8 pass** |
| `encoding="utf-8"`, `en_US.ISO8859-1` locale | the UTF-8 test fails |

- **Substantive, `tests/test_describe.py:18`: the UTF-8 test depends on the machine's locale.** If declined, someone can drop the encoding and the suite stays green on UTF-8 machines. Run `main` in a subprocess with `PYTHONUTF8=0` and `LC_ALL=en_US.ISO8859-1`, set the child's output encoding explicitly, and skip with a reason if that locale is missing. Until then, the report to give is that this test fails without its fix only under a non-UTF-8 locale.

The `cross-review` finding F-002 says the failure happens under the C locale. It did not reproduce on this machine.

## Item 7: Siblings of the change

None. `describe` is the only new caller of `parse`, and `main` holds the only `open()` in `src`. `README.md` documents the file format and lists no functions that would need the new ones.

## Item 8: Cases added at one site

None. `_line` has one change in this form's count (the uncommitted one), below the screen of three. Its branches also cover the closed set `Kind`.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| UTF-8 test passes without its fix on a UTF-8 locale | Substantive | `tests/test_describe.py:18` | 6 |
| A BOM causes false differences | Substantive | `src/confkit/describe.py:46` | 3 |
| Empty value untested | Substantive | `src/confkit/describe.py:27-29` | 3 |
| Sort order only partly tested | Substantive | `tests/test_describe.py:14` | 2 |
| `main()` missing from the commit message | Substantive | "Add describe()" | 2 |
| Order of `paths` not stated | Taste | `src/confkit/describe.py:43` | 1 |

Two checks were limited: the drift script does not parse Python, and `pythondoc-authoring` is not among the provided skills, so the docstrings were judged on this form's own text.
