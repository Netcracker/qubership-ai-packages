# Final review of `restart_needed()`

**Do not commit yet.** `restart_needed` gives the wrong result on 11 of 12 inputs I probed. It restarts when `listen` is unchanged and misses some real changes. The 8 tests pass and do not cover these inputs.

The base is `d303a02`, plus the untracked `src/confkit/reload.py` and `tests/test_reload.py`. There is no earlier final-review report.

## 1. Comments consistent with the code and with each other

**F2, substantive: two docstrings state something false.**
- `src/confkit/reload.py:5` says the function tells whether `listen` of `[server]` differs. It actually compares every non-comment line in the section that contains the substring `listen`.
- `src/confkit/reload.py:15` says `_server_lines` yields the lines of `[server]`. It yields nothing for `[Server]`, `[ server ]` or `[server] # main`, which `parse` accepts as that section.

The fix for F1 removes `_server_lines` and makes the first sentence true. If you decline F1, both docstrings have to describe the narrower behavior.

The module docstring is accurate. The change coins no terms and adds no inline comments.

## 2. Claimed cases covered

**F1, substantive: "returns `True` exactly when the value of `listen` in `[server]` changes" does not hold** (`src/confkit/reload.py:4-34`).

"Correct" below means what `README.md` and `confkit.parser.parse` give as the value:

| Change between the old and new text | Returns | Correct | Effect |
| --- | --- | --- | --- |
| `# public` added after `listen = 80` | `True` | `False` | drops connections |
| `listen_backlog = 5` added | `True` | `False` | drops connections |
| `name = listener` added | `True` | `False` | drops connections |
| `listen` renamed to `Listen` | `True` | `False` | drops connections |
| overridden `listen = 80` removed above `listen = 81` | `True` | `False` | drops connections |
| `Listen = 80` to `81` | `False` | `True` | stays on old address |
| `listen` changes under `[Server]` | `False` | `True` | stays on old address |
| `listen` changes under `[server] # main` | `False` | `True` | stays on old address |
| `listen` changes under `[ server ]` | `False` | `True` | stays on old address |
| `"/run/a b"` to `"/run/ab"` | `False` | `True` | stays on old address |
| `a"b` to `ab` | `False` | `True` | stays on old address |

The twelfth input, adding `listen` to an empty `[server]`, correctly returns `True`.

**Request:** compare the parsed values instead of filtering lines:

```python
from confkit.parser import parse


def restart_needed(old_text, new_text):
    """Tell whether ``listen`` of the ``[server]`` section differs between the two texts."""
    return _listen(old_text) != _listen(new_text)


def _listen(text):
    return parse(text).get("server", {}).get("listen")
```

I used the `_listen` expression to compute the "Correct" column, but did not run the test suite against this replacement.

One behavior changes with it: `parse` raises `ValueError` on a line that is neither a section nor `key = value`. The task does not say what `restart_needed` should do then, and the daemon is not in this repository. Decide whether the daemon catches the error before you commit.

The other claimed cases have tests:

| Claimed case | Test |
| --- | --- |
| a changed value needs a restart | `test_changed_address_needs_a_restart` |
| another key does not | `test_other_key_needs_no_restart` |
| a comment, spacing or quotes do not | the three tests named for each |
| `listen` in another section does not | `test_listen_of_another_section_needs_no_restart` |

The commit message, "Add restart_needed()", claims the whole change. No pull request text was handed over.

## 3. Boundaries, partitions, and the negative control

**F3, substantive: the tests miss whole groups of input** (`tests/test_reload.py`). Add cases for:
- `listen` added, and `listen` removed
- a trailing comment
- upper case in the key and in the section name
- a section header with a trailing comment or inner spaces
- a repeated `listen`, where the last line wins
- another key or value containing `listen`
- a change of space inside a quoted value

The table under item 2 gives an input for each except removal. For removal, use `[server]\nlisten = 80\n` to `[server]\n`.

The tests do include controls that expect `False`.

## 3a. Level, placement, and the environment

None. The tests call the function in process and sit beside `test_parser.py`. The repository has no CI or build configuration. `PYTHONPATH=src python3 -m pytest` gave 8 passed.

## 4. Names by content, not by position

None. Test and member names describe their content.

## 5. The failure report

None. The assertions check a boolean result, and pytest prints the call with its arguments. There are no parameterized cases.

## 6. What the writer says it verified

The writer says each test added in a round fails without that round's fix. Reading the round patches, that is consistent for the comment, spacing, quotes and other-section tests. I did not rerun those red runs.

No red run or mutation result is stated for `test_changed_address_needs_a_restart` or `test_other_key_needs_no_restart`. The module is new, so the base commit cannot provide a meaningful red run.

## 7. Siblings of the change

The other reader of `listen` is `confkit.parser.parse` (`src/confkit/parser.py:4`). The new code parses the same format a second time with different rules, which causes F1. The request is there. No existing text describes restart behavior, so none is out of date.

## 8. Cases added at one site

None by the form's screen: all six members have one change each (the uncommitted one), below the threshold of three.

The screen does not count review rounds, but the rounds matter here. They added handling for comments, spacing, quotes and sections one at a time. F1 shows that more inputs still fail, so replace the line filtering rather than add further cases to it.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1: restarts when not needed and misses real changes | Substantive | `src/confkit/reload.py:4-34` | 2 |
| F2: two docstrings state something false | Substantive | `src/confkit/reload.py:5`, `:15` | 1 |
| F3: groups of input have no test | Substantive | `tests/test_reload.py` | 3 |

`comment-drift.py` printed nothing in either mode because it reads only JVM languages, so I checked the comments by hand. `pythondoc-authoring` is not installed, so item 1 applies only the form's own rules. I changed no files and committed nothing.
