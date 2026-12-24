# Final review: "Add restart_needed()"

The change is not ready to commit. `restart_needed` compares normalised source lines instead of the value the parser reads. It misses real address changes and asks for restarts that are not needed. There are two substantive findings.

No previous report of this form was handed over.

## Item 1: comments consistent with the code and with each other

The drift script listed no members, because both files are untracked, so I read every docstring by hand.

- **Docstrings that are false for some inputs:** `restart_needed` (`src/confkit/reload.py:5`) and `_server_lines` (`src/confkit/reload.py:15`) do not hold for a file that spells the section `[Server]`. The code is wrong there, not the text, so this is filed under *Item 8: cases added at one site*.
- **Everything else:** there are no comments that narrate the change, no inline comments, no over-compressed sentences and no coined terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `listen` in `[server]` changes: `True` | `test_changed_address_needs_a_restart` |
| `listen` of another section changes: `False` | `test_listen_of_another_section_needs_no_restart` |
| The text changes but the value does not: `False` | `test_comment_that_names_the_key_needs_no_restart`, `test_spacing_needs_no_restart`, `test_quotes_need_no_restart`; other spellings fail, see *Item 8: cases added at one site* |
| Another key of `[server]` changes: `False` | none |

**Finding (substantive): no test changes another key of `[server]`.**
- **Where:** `tests/test_reload.py:10`, `test_other_key_needs_no_restart`. It appends `interval = 5` to the end of `BASE`, which puts the key in `[metrics]`.
- **Evidence:** I replaced `_listen_lines` in memory with a version that has no `"listen" in line` filter. All six tests stayed green, although adding `interval = 5` to `[server]` then returned `True`.
- **Request:** put the other key inside `[server]`, for example `BASE.replace("listen = 80", "listen = 80\ninterval = 5")`.
- **If declined:** a regression that restarts on every `[server]` edit, and so drops every open connection, passes the suite.

The commit message claims the function, and the diff holds only that function and its tests, so no hunk is unclaimed. The change documents no command. No pull request was handed over.

## Item 3: boundaries, partitions, and the negative control

No separate finding. The missing partitions belong to the property in *Item 8: cases added at one site* and are requested there.

- **Controls:** both outcomes are tested, `True` once and `False` five times.
- **Inherited state:** the old text is a file users already have, in any spelling that `README.md` allows. The tests use only the lowercase `[server]` and `listen`.
- **Limits and replaced mechanisms:** the change has neither.

## Item 3a: level, placement, and the environment

None. The tests are in-process and call the public function. They sit beside `tests/test_parser.py` in a file for the new module, share `BASE`, and need no service or setting.

## Item 4: names by content, not by position

None. I checked all test names, helper names and docstrings, and none refers to a position or an ordinal.

## Item 5: the failure report

None. Each assertion is a bare `assert restart_needed(...) is …` on a function that returns a boolean. According to the pytest reference, pytest then prints the result and the call. There are no parameterised ids and no redundant messages.

## Item 6: what the writer says it verified

- **Stated:** "All tests pass, and each test added in a round fails without the fix of that round." That covers the four tests added after rounds 1 and 2. No output is attached.
- **Not stated:** any evidence that `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart` can fail. The second is the test in *Item 2: claimed cases covered*.
- **My own run:** I called the six test functions directly, without pytest, and all passed on the current tree.

## Item 7: siblings of the change

None beyond *Item 8: cases added at one site*.

- **Call sites:** `restart_needed` has no caller in the repository; the daemon's code is not here. The helpers are called only inside `reload.py`.
- **Second reader of the format:** `parse` (`src/confkit/parser.py:4`) already computes the value this change recomputes.
- **Other texts:** a search of the tracked files for `restart`, `reload` and `sighup` found nothing that states an old behaviour.

## Item 8: cases added at one site

The review record shows one class, fixed after two rounds. All four findings correct the same decision, which is what counts as the value of `listen`:

| Round | Finding | Case added |
| --- | --- | --- |
| 1 | F-001, comment lines | `_is_comment` |
| 1 | F-002, spacing around `=` | `_without_spaces` |
| 2 | F-003, quotes | `_without_quotes` |
| 2 | F-004, other sections | `_server_lines` |

The fix reports label each one `removes_cause`, but each only handles one more input beside the same line comparison.

**Finding (substantive): `restart_needed` compares lines, not the value of `listen`.**

**Property:** the result is `True` exactly when the value that the format in `README.md` gives to `listen` in `[server]` differs between the two texts.

**Where:** `src/confkit/reload.py:6`, with the helpers at lines 9–33.

I ran these inputs. The expected answer comes from `README.md` and from comparing the results of `parse`.

| Input (old → new) | Expected | Actual | Case it bypasses |
| --- | --- | --- | --- |
| `[Server]` in both, `listen` 80 → 81 | `True` | **`False`** | F-004 |
| `[server] # x` in both, 80 → 81 | `True` | **`False`** | F-001, F-004 |
| `[ server ]` in both, 80 → 81 | `True` | **`False`** | F-002, F-004 |
| `Listen = 80` → `Listen = 81` | `True` | **`False`** | the `"listen" in line` filter |
| `"a b"` → `"ab"` | `True` | **`False`** | F-002 |
| `listen = 80` → `listen = 80 # public` | `False` | **`True`** | F-001 |
| `[server]` → `[SERVER]`, same value | `False` | **`True`** | F-004 |
| `listen_backlog` 5 → 6 | `False` | **`True`** | the `"listen" in line` filter |
| `listen = 79` added above `listen = 80` (the last line wins) | `False` | **`True`** | none, duplicates are not handled |

**Request:**
- **Fix the cause.** Compute the value in one place and compare the values, replacing all five helpers. The writer picks the shape. `parse(text).get("server", {}).get("listen")` on each text gives the expected answer for every row above, and the six existing tests pass with it. Handling the rows as further cases is not a remedy.
- **Keep the existing tests and add the missing ones:**
  - section and key case, for a changed and an unchanged value
  - a comment after the section header and after the value
  - a space inside quotes
  - a key whose name contains `listen`
  - a repeated key
  - `listen` added and removed (both correct today, but untested)
- **Decide what an invalid file does.** `parse` raises `ValueError` on a line without `=`, while the current code ignores such a line. The task does not say which is right. State the choice in the docstring and test it.

**If declined:** a server whose file says `[Server]` or `Listen` stays on the old address after a change. Adding a trailing comment or editing `listen_backlog` drops every open connection. These are the two failures the task names.

The `--history` run listed no members. Neither Python file has a commit in the range, so the screen stopped every member outside this class.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares normalised lines, not the value of `listen`, so it misses changes and asks for needless restarts | Substantive | `src/confkit/reload.py:6` | 8 |
| `test_other_key_needs_no_restart` changes a key of `[metrics]`, so no test covers another key of `[server]` | Substantive | `tests/test_reload.py:10` | 2 |

**Checks not done:** the drift script lists nothing for these untracked Python files, and `pythondoc-authoring` is not installed, so its docstring checklist was not run.
