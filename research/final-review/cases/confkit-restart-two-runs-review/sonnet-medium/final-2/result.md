# Final review: do not commit yet

`restart_needed()` does not meet the task's "exactly when". It compares raw lines containing `listen`, not the value of `listen`, so it both forces restarts that aren't needed and misses ones that are. The 8 tests pass, but 15 of the 16 other inputs I tried gave the wrong answer.

There is no previous report of this form, and no pull request text was handed over.

## 1. Comments consistent with the code and with each other

The docstrings of `restart_needed` (`src/confkit/reload.py:5`) and `_server_lines` (`reload.py:15`) are false for some inputs. The first doesn't compare the value of `listen`, and the second misses sections headed `[Server]` or `[server] # main`. Both come from the finding under item 8, and its fix resolves them.

I found no other problem: no coined term, over-compressed sentence or change narration, and no inline comments.

The drift script printed nothing (exit 0), with and without `--history`, probably because both files are untracked. I read both files whole instead. `pythondoc-authoring` is not among the provided skills, so no doc-comment checklist was applied.

## 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| A changed `[server]` `listen` value returns `True` | `test_changed_address_needs_a_restart` |
| Another key returns `False` | `test_other_key_needs_no_restart` |
| A full-line comment returns `False` | `test_comment_that_names_the_key_needs_no_restart` |
| Spacing around `=` returns `False` | `test_spacing_needs_no_restart` |
| Quoting the value returns `False` | `test_quotes_need_no_restart` |
| `listen` in another section returns `False` | `test_listen_of_another_section_needs_no_restart` |
| The commit message, "Add restart_needed()" | the function exists |

The task's "exactly when" is not met (item 8). The change includes no commands and no unclaimed hunks.

## 3. Boundaries, partitions, and the negative control

Negative controls are present. A missing `listen` (added or removed) and empty text have no tests. The code answers them correctly, and they are listed with the tests owed under item 8. The values users may already have in `server.conf` are also covered there. The change sets no limit and replaces no mechanism.

## 3a. Level, placement, and the environment

None. These are small in-process tests in `tests/`, beside `test_parser.py`, and they need no optional service. I ran them with `PYTHONPATH=src`: 8 passed.

## 4. Names by content, not by position

None. Test and helper names describe their content.

## 5. The failure report

None. pytest prints the call and its result for each `assert ... is True/False`, and the test names state the scenario.

## 6. What the writer says it verified

The writer says all tests pass and that each test added in a round fails without that round's fix. I checked the second claim by disabling each of the four helpers in memory, and it holds for all four tests.

No failing run or mutation result is stated for `test_changed_address_needs_a_restart` or `test_other_key_needs_no_restart`. These results also don't show that the function is correct for inputs the tests leave out.

## 7. Siblings of the change

None beyond item 8. The other reader of this file format is `confkit.parser.parse`, which only the tests call. The new module re-implements part of it, incorrectly. No existing text describes restart behavior.

## 8. Cases added at one site

**Substantive: the helpers approximate the parser one case at a time** (`src/confkit/reload.py:4-42`).

The two review runs added four cases to one decision: comments and spacing (run 1, round 1), then quotes and sections (run 2, round 1). Each was recorded as `removes_cause`, but each only handles one more input.

**Property:** whether the value that the configuration format gives `listen` in `[server]` differs between the two texts. I ran these inputs and used `parse()`, together with the README's format rules, as the expected answer.

**Missed restarts** (returns `False`, should be `True`), which leave the server on the old address:

| Change between old and new text | Round's case it slips past |
| --- | --- |
| `Listen = 80` → `Listen = 81` under `[server]` | sections and keys |
| `listen = 80` → `81` under `[Server]` | sections |
| `listen = 80` → `81` under `[server] # m` | sections and comments |
| `"/run/a b"` → `"/run/ab"` | spacing |
| `a"b` → `ab` | quotes |

**Unneeded restarts** (returns `True`, should be `False`), which drop every open connection:

| Edit that leaves the value at `80` | Round's case it slips past |
| --- | --- |
| Add `# public` after the value | comments |
| Add `backlog = 5 # for listen` | comments |
| Add `listen_backlog = 5` or `name = listener` | none: any line containing `listen` counts |
| Rename the key to `Listen` or the header to `[Server]` | sections |
| Change the header to `[ server ]` or `[server] # main` | sections |
| Add an earlier `listen = 79` that the later line overrides | none: "last line wins" is ignored |
| Repeat `listen = 80` | none: same reason |

The one input answered correctly was a `[server]` section split in two with `listen` unchanged.

**Request:** compare the parsed values rather than adding more cases. `parser.py` already owns this rule:

```python
parse(old_text).get("server", {}).get("listen") != parse(new_text).get("server", {}).get("listen")
```

- **Remove:** `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`.
- **Keep:** the existing tests.
- **Add tests for:**
  - a changed value under `Listen` and under `[Server]`
  - a trailing comment
  - a key such as `listen_backlog`
  - an overridden earlier line
  - a space changed inside quotes
  - `listen` added and removed

**Decide one behavior first:** `parse()` raises `ValueError` on a line without `=`, while the current code returns `False` for a new file containing `garbage`. The task doesn't say what the daemon should get for a malformed file. Either let the error reach the daemon, or catch it and return `False` so the running configuration stays. Add a test for whichever you choose.

**If you decline:** the daemon will drop connections on harmless edits and ignore some real address changes.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares raw lines instead of the parsed `listen` value | Substantive | `src/confkit/reload.py:4-42` | 8 |

I changed no files and committed nothing.
