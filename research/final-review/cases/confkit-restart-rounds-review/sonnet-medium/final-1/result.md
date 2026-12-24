# Final review: `restart_needed()`

**Don't commit this yet.** `restart_needed()` compares lines of text, not the value of `listen`. It asks for restarts that aren't needed and misses some that are. All 8 tests pass, but they cover only the spellings that earlier review rounds reported.

Reviewed: the untracked `src/confkit/reload.py` and `tests/test_reload.py` on `d303a02`. No pull request text or earlier report of this form was handed over.

## Item 1: comments consistent with the code and with each other
The `restart_needed` docstring (`reload.py:5`) says it tells whether `listen` "differs between the two texts". That is false for the inputs under item 8. The `_server_lines` docstring (`reload.py:15`) is also false for `[Server]` or `[server] # main`, where it yields nothing. The fix under item 8 makes the first true and removes the second, so neither is filed separately.

Otherwise none: no comment narrates the change or coins a term, and there are no inline comments. The drift script printed nothing for these untracked files, so I checked the comments by hand.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| A changed `listen` returns `True` | `test_changed_address_needs_a_restart` |
| Another key returns `False` | `test_other_key_needs_no_restart` |
| A comment naming `listen` returns `False` | `test_comment_that_names_the_key_needs_no_restart` |
| Spacing returns `False` | `test_spacing_needs_no_restart` |
| Quotes return `False` | `test_quotes_need_no_restart` |
| `listen` of another section returns `False` | `test_listen_of_another_section_needs_no_restart` |

The task's "exactly when the value changes" does not hold; see item 8. The commit message "Add restart_needed()" claims nothing further, and the change tells nobody to run a command.

## Item 3: boundaries, partitions, and the negative control
The untested partitions belong to the same property, so they are filed under item 8. They include a `listen` line that is added or removed, and the other spellings the format allows. The function reads no stored state and sets no limit.

## Item 3a: level, placement, and the environment
None. The tests are small, in-process tests in `tests/test_reload.py`, and need no optional service.

## Item 4: names by content, not by position
None. Test and member names describe their content.

## Item 5: the failure report
None. pytest's assertion rewriting shows the compared result in these `is True` and `is False` assertions.

## Item 6: what the writer says it verified
The claim holds. In a scratch copy, I undid each of the fixes for comments, quotes, spacing and section separately. Each time, the matching test failed and the other five passed.

That shows the tests detect those four fixes being removed. It does not show that the function meets the task.

## Item 7: siblings of the change
`git grep` finds no caller of `restart_needed` in this repository. The other code that reads this format is `confkit.parser.parse`, which the new code does not use (item 8). I did not run `sb search`; I read the tracked source, tests and README directly.

## Item 8: cases added at one site

**Substantive: the comparison should use the parsed value.**

The review record shows one class of fixes spread over two rounds:
- **After round 1:** comment lines (F-001) and spacing (F-002).
- **After round 2:** quotes (F-003) and other sections (F-004).

**Property:** whether the effective value of `listen` in `[server]`, as the README's format defines it, differs between the two texts.

I ran these inputs against the current code. The base has `listen = 80` in `[server]` unless the row says otherwise.

| New text | Returns | Should return |
| --- | --- | --- |
| `listen = 80 # public` | `True` | `False` |
| `Listen = 80` | `True` | `False` |
| `[Server]`, `[ server ]` or `[server] # main` | `True` | `False` |
| added `listen_backlog = 5` or `name = listener` | `True` | `False` |
| `listen = 81`, then `listen = 80` (last line wins) | `True` | `False` |
| a second `[server]` section repeating `listen = 80` | `True` | `False` |
| `Listen = 80` changed to `Listen = 81` | `False` | `True` |
| `"unix:/a b"` changed to `"unix:/ab"` | `False` | `True` |
| `a"b` changed to `ab` | `False` | `True` |

**If declined:** each wrong `True` drops every open connection, and each wrong `False` leaves the server on the old address.

**Request:** don't add more cases. Compare what the existing parser returns:

```python
def restart_needed(old_text, new_text):
    """Tell whether the value of ``listen`` in ``[server]`` differs between the two texts."""
    return _listen(old_text) != _listen(new_text)


def _listen(text):
    return parse(text).get("server", {}).get("listen")
```

- **Import and cleanup:** add `from confkit.parser import parse`. This replaces `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`.
- **Existing tests:** all six pass with this comparison.
- **Tests to add:** the rows above, plus `listen` added and removed.
- **Decision for you:** `parse` raises `ValueError` on a malformed line anywhere in either file, while the current code ignores such lines. The task doesn't say what a bad reload should do. Check that the daemon catches the error and keeps running, or handle it here, and test whichever you choose.

No other member reached the history screen of three changes, since both files are new and uncommitted.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Line matching gives wrong restart decisions; compare parsed values | Substantive | `src/confkit/reload.py:4-33` | 8 |

The `pythondoc-authoring` skill is not among the supplied skills, so its comment checklist was not applied.
