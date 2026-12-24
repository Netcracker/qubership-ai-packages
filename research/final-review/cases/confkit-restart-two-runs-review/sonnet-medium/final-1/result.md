**Do not commit yet.** All 8 tests pass, but `restart_needed` compares lines of text rather than the value of `listen`. It restarts when nothing changed and misses some real address changes.

No previous report of this form was handed over. I loaded `test-authoring`, `root-cause-fix` and `english-developer-style`. `pythondoc-authoring` is not installed, so item 1 uses only the form's own text.

## 1. Comments consistent with the code and with each other
The docstrings at `src/confkit/reload.py:5` ("``listen`` of the ``[server]`` section differs") and `:15` ("Yield the lines of the ``[server]`` section") are false for valid inputs. The first compares lines, and the second misses a header such as `[server] # main`. Both come from the defect filed under item 8, so there is no separate finding. The module docstring is accurate, the change adds no inline comments, and it coins no terms.

## 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| A changed `listen` value gives `True` | `test_changed_address_needs_a_restart` |
| Another key gives `False` | `test_other_key_needs_no_restart` (see below) |
| A comment naming the key | `test_comment_that_names_the_key_needs_no_restart` |
| Spacing | `test_spacing_needs_no_restart` |
| Quotes | `test_quotes_need_no_restart` |
| `listen` in another section | `test_listen_of_another_section_needs_no_restart` |
| "Exactly when the value changes" | not met; see item 8 |

**Finding (substantive), `tests/test_reload.py:11`:** `BASE` ends inside `[metrics]`, so `BASE + "interval = 5\n"` adds the key to `[metrics]`, not `[server]`. No test changes another key of `[server]`. I removed the `"listen" in line` filter in a scratch copy, and all 8 tests still passed. That version would restart on any `[server]` edit.
**Request:** add the key inside `[server]`, for example `BASE.replace("listen = 80\n", "listen = 80\ninterval = 5\n")`.

The commit message "Add restart_needed()" matches both new files. No pull request title or description was handed over.

## 3. Boundaries, partitions, and the negative control
An added or removed `listen` or `[server]`, and text the parser rejects, have no test. These are inputs of the item 8 property and are filed there. The negative controls are the `False` tests, with the gap filed under item 2. The change adds no setting or limit and replaces no mechanism.

## 3a. Level, placement, and the environment
None. The tests are in-process, sit beside `tests/test_parser.py`, and need no optional service. They pass with `PYTHONPATH=src python3 -m pytest` (8 passed). I saw no CI configuration among the tracked files.

## 4. Names by content, not by position
None. Test and helper names describe content, and there are no parameterized ids or ordinal references.

## 5. The failure report
None. The assertions are bare `assert restart_needed(...) is True/False`, and pytest's rewriting shows the call and its result.

## 6. What the writer says it verified
The writer states that all tests pass and that each test added in a round fails without that round's fix. I did not rerun those red runs. No red run or mutation result is stated for the two original tests, and item 2 shows that `test_other_key_needs_no_restart` misses the fault its name suggests.

The record has no review round after the second run's fixes (quotes and `[server]` only).

## 7. Siblings of the change
None beyond item 8. `parser.parse` is the other reader of this format, and it follows the README. The new helpers are called only inside `reload.py`. I found no caller of `restart_needed` and no text describing older restart behavior.

## 8. Cases added at one site
**Finding (substantive), `src/confkit/reload.py:4-33`.** The two review runs fixed four findings: comment lines, spacing, quotes and other sections. Each added handling for one more way the text can differ while the value stays the same. All four are one class.

**Property:** whether the value of `[server] listen`, as the README's format defines it, differs between the two texts.

I ran these inputs, starting from `[server]\nlisten = 80\n` unless a change is shown:

| Input | Should return | Returns |
| --- | --- | --- |
| Add an inline comment: `listen = 80 # public` | `False` | `True` |
| Rename the key to `Listen` | `False` | `True` |
| `Listen = 80` → `Listen = 81` | `True` | **`False`** |
| `[Server]`, port 80 → 81 | `True` | **`False`** |
| `[server] # m`, port 80 → 81 | `True` | **`False`** |
| Header becomes `[ server ]` | `False` | `True` |
| Add `listen_backlog = 5` to `[server]` | `False` | `True` |
| Add `name = listener` to `[server]` | `False` | `True` |
| `listen = 81` then `listen = 80` (last wins) | `False` | `True` |
| `"/tmp/a b"` → `"/tmp/ab"` | `True` | **`False`** |
| `a"b` → `ab` | `True` | **`False`** |

Each `False` in bold leaves the server on the old address. Each wrong `True` drops every open connection.

**Request:** fix the cause (`removes_cause`) instead of adding more cases. `parser.parse` already computes this value, so compare `parse(text).get("server", {}).get("listen")` for the two texts. This replaces `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`. A scratch version of this passed all 8 existing tests.

- **Invalid text:** `parse` raises `ValueError` on a line that has no `=` and is not a section header. Decide what `restart_needed` should do then, and test it.
- **Tests:** keep the existing ones. Add the inline comment, key case, section-name case, header comment, last-wins, longer key name and space-inside-quotes inputs. Also add added and removed `listen`.

No other member qualifies: the history over this change lists none.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Lines are compared instead of the parsed `listen` value, giving wrong restarts and missed restarts | Substantive | `src/confkit/reload.py:4-33` | 8 |
| The "other key" test changes `[metrics]`, so other `[server]` keys are untested | Substantive | `tests/test_reload.py:11` | 2 |

The drift script did not check this change because it parses only JVM-language files, not Python. I read the comments and history by hand. I changed nothing in the repository and committed nothing.
