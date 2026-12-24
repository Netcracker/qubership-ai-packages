# Final review: "Add restart_needed()"

**The change isn't ready to commit.** `restart_needed` compares normalized lines instead of the value of `listen`, so it gives wrong answers in both directions the task warns about. I found two substantive problems: this one (item 8) and gaps in the tests (item 3).

There is no previous report of this form, so there is no table of earlier findings. The two `cross-review` runs are used as history in item 8.

### Item 1: comments consistent with the code and with each other

None beyond the item 8 finding. I read the module docstring and the docstrings of `restart_needed` and `_server_lines` against their bodies, `parser.py` and `README.md`.
- `restart_needed`'s docstring (`src/confkit/reload.py:5`) states the right contract, and the code doesn't meet it. Keep the sentence and fix the code.
- `_server_lines`'s docstring (`:15`) is untrue for `[Server]`. The requested fix deletes that helper.
- The change coins no terms and adds no inline comments.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `listen` in `[server]` changes: `True` | `test_changed_address_needs_a_restart` |
| Another key changes: `False` | `test_other_key_needs_no_restart`, only for a key in `[metrics]` (see item 3) |
| `listen` of another section changes: `False` | `test_listen_of_another_section_needs_no_restart` |
| The text changes but the value doesn't: `False` | `test_comment_that_names_the_key_needs_no_restart`, `test_spacing_needs_no_restart`, `test_quotes_need_no_restart`; other forms fail (see item 8) |

The word "exactly" in the task isn't met, which is filed once under item 8. The commit message claims nothing further, the change gives no commands to run, and every hunk belongs to the claimed change. No pull request text was handed over.

### Item 3: boundaries, partitions, and the negative control

**Substantive: two partitions have no test** (`tests/test_reload.py`).

1. **Another key of `[server]`.** `test_other_key_needs_no_restart` (`:10`) appends `interval = 5` after `[metrics]`, so the key lands in that section. I replaced the function with one that compares the whole `[server]` section, and all six tests still passed. Request: add a test in which only another key of `[server]` changes, expecting `False`.
2. **`listen` absent.** No test removes or adds the key, or leaves it out of both texts. The current code gets the removed and absent-from-both cases right. Request: test that removing it gives `True`, and that a text without it on both sides gives `False`.

If declined, a later version that restarts on every `[server]` edit, or that fails when `listen` is missing, would pass the suite.

The remaining untested inputs belong to the item 8 finding.

### Item 3a: level, placement, and the environment

None. The tests call the function in process, need no service, sit in a file named for the module, and share the short `BASE` text.

### Item 4: names by content, not by position

None. All test and helper names, and the docstrings, name their content.

### Item 5: the failure report

None. Each assertion keeps the call and the `is True` or `is False` comparison in the `assert` statement, so pytest prints the operands.

### Item 6: what the writer says it verified

None. The writer states that all tests pass and that each test added in a round fails without that round's fix. No output of the red runs was handed over. The claim doesn't cover the two original tests, `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart`. I did not run the suite to supply that evidence.

### Item 7: siblings of the change

None beyond item 8. The one other place that computes this property is `confkit.parser.parse`, which already does it correctly. `restart_needed` has no callers in this repository besides its tests, and no text outside the diff describes the old behavior.

### Item 8: cases added at one site

**Substantive: `restart_needed`, through `_listen_lines` (`src/confkit/reload.py:4-33`), re-implements the configuration format one case at a time.**

**History.** Git shows only one uncommitted change, so the commit count alone wouldn't reach this item's threshold of three. I read further because the handed-over runs record four fixes to this same decision, now folded into that change:

| Fix | Case added |
| --- | --- |
| Run 1, round 1, F-001 | `_is_comment` |
| Run 1, round 1, F-002 | `_without_spaces` |
| Run 2, round 1, F-001 | `_without_quotes` |
| Run 2, round 1, F-002 | `_server_lines` |

**Property.** Whether the value that the README's format gives `listen` in `[server]` is the same in both texts.

**Inputs tried.** I ran each one. The expected answers come from `README.md` and match a comparison made through `parse`.

| Input | Got | Expected |
| --- | --- | --- |
| `Listen = 80` becomes `Listen = 81` | `False` | `True` |
| Under `[Server]`, `listen` 80 becomes 81 | `False` | `True` |
| Under `[server] # main`, `listen` 80 becomes 81 | `False` | `True` |
| Under `[ server ]`, `listen` 80 becomes 81 | `False` | `True` |
| `listen = "a b"` becomes `listen = "ab"` | `False` | `True` |
| `listen = 80` becomes `listen = 80 # public` | `True` | `False` |
| `listen = 80` becomes `Listen = 80` | `True` | `False` |
| `listen_backlog` 5 becomes 6 | `True` | `False` |
| `name = listener` is added to `[server]` | `True` | `False` |
| `listen = 80` is removed where a later `listen = 81` already wins | `True` | `False` |

These inputs bypass all four fixes. If declined, the first five leave the server on the old address, and the last five drop every open connection for nothing.

**Request.** Fix the cause, as `root-cause-fix` §8 (*Earlier fixes*) asks for a recurring class; don't add these inputs as further cases.
- Compare `parse(text).get("server", {}).get("listen")` for the two texts. `parse` already handles case, comments, quotes, sections and repeated keys.
- Delete `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`.
- Keep all six tests. They pass with a `parse`-based comparison, which I ran.
- Add tests for key case, section-name case, a comment after the value, a key whose name contains `listen`, and a repeated `listen`.
- Decide what a malformed file should do. `parse` raises `ValueError` on a line without `=`, while the current code ignores that line. The task doesn't say which is right, so state the choice in the docstring or the commit message.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares patched-up lines instead of the parsed value, so it misses needed restarts and asks for unneeded ones | Substantive | `src/confkit/reload.py:4-33` | 8 |
| No test changes another key of `[server]`, or covers an absent `listen` | Substantive | `tests/test_reload.py:10` | 3 |

The drift script printed nothing for this change, with or without `--history`, so I read both untracked files and their docstrings by hand.
