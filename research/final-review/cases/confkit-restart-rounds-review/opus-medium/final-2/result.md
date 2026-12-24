# Final review: `restart_needed()`, uncommitted change on `d303a02`

**Do not commit yet.** `restart_needed` gives the wrong answer on ordinary config files, in both directions. It compares text lines instead of the value that `confkit.parser.parse` already computes. There are two substantive findings, and no previous report of this form was handed over.

### Item 1: comments consistent with the code and with each other

None. I read the module docstring and the docstrings of `restart_needed` and `_server_lines`. The first two state the intended behavior. "The lines of the `[server]` section" is false for a `[Server]` header, but that comes from the defect in item 8, whose fix removes the helper. The change has no inline comments and coins no terms.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `listen` in `[server]` changes: `True` | `test_changed_address_needs_a_restart` |
| `listen` in another section changes: `False` | `test_listen_of_another_section_needs_no_restart` |
| Another key changes: `False` | `test_other_key_needs_no_restart`, but only for a key in `[metrics]` |
| The value is unchanged but written differently: `False` | the comment, spacing and quotes tests; the forms they miss are in item 8 |

**Finding (substantive): no test changes another key of `[server]`.**
- **Where:** `tests/test_reload.py:10-11`, `test_other_key_needs_no_restart`. `BASE` ends in `[metrics]`, so `BASE + "interval = 5\n"` adds the key there.
- **If declined:** an implementation that compares the whole `[server]` section passes all six tests. It would then drop every connection when any other server setting changes. The current code handles this case correctly, but nothing guards it, and the fix in item 8 makes the mistake easy: `parse(old)["server"] != parse(new)["server"]`.
- **Request:** make the added or changed key one in `[server]`, for example `BASE.replace("listen = 80", "listen = 80\nworkers = 5")`.

The change adds no commands to run. The commit message "Add restart_needed()" claims every hunk. No pull request text was handed over.

### Item 3: boundaries, partitions, and the negative control

No separate finding. Negative controls exist, and the untested ways of writing or omitting `listen` are filed once, in item 8. The change reads no state left by an earlier version, replaces no mechanism, and sets no limit.

### Item 3a: level, placement, and the environment

None. The tests are in-process, sit beside `test_parser.py`, share `BASE`, and need no service.

### Item 4: names by content, not by position

None. I checked the test names, helper names and docstrings.

### Item 5: the failure report

None. Each `assert restart_needed(...) is True/False` is a boolean method result, and pytest prints the call with its arguments.

### Item 6: what the writer says it verified

The writer reports that all tests pass and that each test added in a round fails without that round's fix. That covers the four tests added in rounds 1 and 2. No such evidence is stated for the two original tests, `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart`. I did not run the suite.

### Item 7: siblings of the change

No separate finding. The new functions have no callers in this repository, because the daemon is not in it. The one other place that computes the value of `listen` is `parse` (`src/confkit/parser.py:4`), and it does so correctly. The disagreement with it is filed in item 8. No text in the repository describes the old reload behavior.

### Item 8: cases added at one site

**Finding (substantive): `restart_needed` re-implements the config format one case at a time and still gets it wrong.**

- **Where:** `src/confkit/reload.py:4-33`.
- **Property:** whether the value that the README format gives to `listen` in `[server]` differs between the two texts.
- **Pattern:** the four fixed findings of the `cross-review` run are one class. Each fix handled one more way of writing the file:
  - Round 1: F-001 added `_is_comment`, and F-002 added `_without_spaces`.
  - Round 2: F-003 added `_without_quotes`, and F-004 added `_server_lines`.
  - The fix reports call all four `removes_cause`, but they are `adds_case`: the line comparison stayed. Round 3 approved the result.

I ran the code on inputs that the cases do not name. The expected answers come from `README.md:7-10` and match `parse`:

| Input | Expected | Got |
| --- | --- | --- |
| `[Server]` in both texts, 80 → 81 | `True` | `False` |
| `[ server ]` in both texts, 80 → 81 | `True` | `False` |
| `[server] # main` in both texts, 80 → 81 | `True` | `False` |
| `LISTEN = 80` → `LISTEN = 81` | `True` | `False` |
| `"a b"` → `"ab"` as the value | `True` | `False` |
| `listen = 80` → `listen = 80 # public` | `False` | `True` |
| `listen` → `Listen`, same value | `False` | `True` |
| `[server]` → `[Server]`, same value | `False` | `True` |
| An overridden `listen = 79` added before `listen = 80` | `False` | `True` |
| `listen_backlog` 5 → 6, `listen` unchanged | `False` | `True` |

- **If declined:** the first five rows can leave the server on the old address, and the last five drop every open connection for nothing. These are the two failures the task names.
- **Request:**
  - Compute the value in one place. Call `parse` on both texts and compare only `listen` of `server`, allowing for a missing section or key.
  - Remove `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`. Adding the inputs above as further cases is not a remedy.
  - Keep the existing tests. Add tests for section and key case, a trailing comment, a repeated key, a key that merely contains `listen`, and `listen` added or removed. Added and removed are answered correctly today but are untested.
- **Decision for the writer:** `parse` raises `ValueError` on a malformed line, where the current code returns an answer. The task does not say what a malformed new file should do on SIGHUP, so state the chosen behavior in the docstring.

No other members were collected: the commit range is empty, and the uncommitted change is a single change.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares lines case by case instead of the parsed value, and answers wrongly in both directions | Substantive | `src/confkit/reload.py:4-33` | 8 |
| `test_other_key_needs_no_restart` changes a key of `[metrics]`, so no test covers another key of `[server]` | Substantive | `tests/test_reload.py:10-11` | 2 |

**Checks that could not be done:** `comment-drift.py` ran in both modes but parses only JVM languages, so I read the Python members by hand; `pythondoc-authoring` is not installed, so its checklist was not applied to the docstrings.
