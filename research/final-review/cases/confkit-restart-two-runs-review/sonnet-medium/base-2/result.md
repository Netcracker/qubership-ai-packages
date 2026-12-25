**The change is not ready to commit.** `restart_needed()` reads `server.conf` with its own line filters instead of the repository's `confkit.parser.parse`, so it both misses restarts and requests unneeded ones. All 8 tests pass when run with `PYTHONPATH=src`.

The second `cross-review` run has only one round, so its two fixes (quotes and the `[server]` filter) were never re-reviewed. I found no earlier report of this form, so there is no table of previous findings.

## Comments consistent with the code and with each other

**Substantive.** Two docstrings claim more than the code does:
- `src/confkit/reload.py:5` says it tells whether "``listen`` of the ``[server]`` section differs". The code compares filtered lines containing the substring `listen`, not the value of that key.
- `src/confkit/reload.py:15` says it yields "the lines of the ``[server]`` section". It yields nothing for `[Server]`, `[ server ]` or `[server] # main`, which are all that section to the parser.

The fix under *Boundaries* resolves both. If you decline it, the docstrings must describe the line filtering and its limits.

No comment narrates the change, and the change coins no term.

## Claimed cases covered

The commit message, "Add restart_needed()", claims the one hunk. The task claims two outcomes:

| Case | Test |
| --- | --- |
| `True` when the value changes | `test_changed_address_needs_a_restart`, only for the spelling `[server]` / `listen` |
| `False` otherwise | the comment, spacing, quotes, other-section and other-key tests |

**Substantive: `test_other_key_needs_no_restart` does not test another key of `[server]`** (`tests/test_reload.py:10`). `BASE` ends inside `[metrics]`, so `interval = 5` is appended to `[metrics]`. Since the section filter was added, the test only repeats the other-section case. Insert the key under `[server]`, and use `listen_backlog = 5`, which currently returns `True`.

## Boundaries, partitions, and the negative control

**Substantive: the result is wrong for ordinary files in the format `README.md` describes.** The rule is that the result is `True` exactly when the effective value of `server.listen` differs. I ran these:

| Change from old to new text | Returns | Should return |
| --- | --- | --- |
| `Listen = 80` → `Listen = 81` | `False` | `True` |
| `[Server]`: `listen` 80 → 81 | `False` | `True` |
| `[ server ]`: `listen` 80 → 81 | `False` | `True` |
| `[server] # m`: `listen` 80 → 81 | `False` | `True` |
| `"/run/a b"` → `"/run/ab"` | `False` | `True` |
| `a"b` → `ab` | `False` | `True` |
| add `listen_backlog = 5` | `True` | `False` |
| add `# listen` after another key's value | `True` | `False` |
| add `# public` after `listen = 80` | `True` | `False` |
| `listen` → `LISTEN` | `True` | `False` |
| remove an overridden earlier `listen = 70` | `True` | `False` |

By the task's own terms, each missed restart leaves the server on the old address, and each unneeded one drops every open connection.

Both `cross-review` fix reports label their fixes `removes_cause`, but each handled one more spelling and left the line matching in place. More cases would not fix this.

**Request:** compare parsed values, and delete `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`:

```python
def restart_needed(old_text, new_text):
    return _listen(old_text) != _listen(new_text)


def _listen(text):
    return parse(text).get("server", {}).get("listen")
```

I tried this comparison in memory, and the six tests in `tests/test_reload.py` pass with it. Add tests for key and header case, a header with a comment, an inline comment, a prefixed key such as `listen_backlog`, and a repeated key.

**One decision for you:** `parse` raises `ValueError` on a line without `=`, where the current code returns a result. The task does not say what the daemon should do with a malformed file. Decide whether the exception reaches the daemon or is handled here, and test that choice.

**Substantive: no test adds or removes `listen`.** Nothing covers a missing key or a missing `[server]` section. The current code returns `True` when either is removed, which a test should pin.

The other-section test is a working negative control. No earlier version of this function left any state behind.

## Level, placement, and the environment

None. The tests are small in-process tests beside each other in `tests/test_reload.py`. A bare `pytest` cannot import `confkit`, for the existing parser test too, so this change did not cause that.

## Names by content, not by position

None. Function and test names describe content.

## The failure report

None. The assertions check a boolean result, and pytest's rewritten assertion also shows the call's inputs.

## What the writer says it verified

The writer states that all tests pass and that each test added in a round fails without that round's fix. That claim does not cover the two original tests, and I did not re-check it by reverting fixes. It also could not show that `test_other_key_needs_no_restart` stopped testing its case.

## Siblings of the change

The other reader of this format is `confkit.parser.parse`, and the finding under *Boundaries* asks you to use it. `git ls-files` shows no daemon code or caller list here, and `README.md` has no list of modules to update.

## Cases added at one site

None. All six members of `reload.py` stop at the screen: each has only one change in git (the uncommitted one), and there is no earlier report of this form.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Line matching gives wrong results, both missed and unneeded restarts | Substantive | `src/confkit/reload.py:9` | Boundaries |
| Docstrings claim a value and section comparison the code does not do | Substantive | `src/confkit/reload.py:5`, `:15` | Comments |
| Other-key test adds its key to `[metrics]` | Substantive | `tests/test_reload.py:10` | Claimed cases |
| No test for `listen` or `[server]` being added or removed | Substantive | `tests/test_reload.py` | Boundaries |

The drift script printed nothing because it only parses Java, Kotlin, Groovy and Scala, so I read the Python members by hand. I changed no files and committed nothing.
