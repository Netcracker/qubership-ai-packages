# Final review: `restart_needed()`

The change isn't ready to commit. `restart_needed` compares filtered lines instead of the parsed value of `listen`, so it misses real address changes and asks for restarts that aren't needed. There are three substantive findings; the first covers the defect itself.

This is the first report of this form on the change. Of the two `cross-review` runs, run 1 ended with an approval. Run 2 has only its first round, so nothing in the handover shows a review of its last two fixes.

### 1. Comments consistent with the code and with each other

The first sentence of `restart_needed` (`src/confkit/reload.py:5`) says it tells whether `listen` of `[server]` differs. `_server_lines` (`:15`) says it yields the lines of the `[server]` section. Both match the task, but the code doesn't do what they say, for example under a `[Server]` header. That is finding A in item 2, and its fix makes the first sentence true and removes the second. No added comment narrates the change, and the change coins no term.

### 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| The value of `listen` changes: `True` | `test_changed_address_needs_a_restart`, only for lowercase `listen` under an exact `[server]` header |
| `listen` of another section changes: `False` | `test_listen_of_another_section_needs_no_restart` |
| Another key of `[server]` changes: `False` | none (finding B) |
| Same value, written differently: `False` | comment line, spacing around `=`, and quotes only (findings A and C) |

**A. Substantive: `restart_needed` doesn't compare the value of `listen`** (`src/confkit/reload.py:4-32`)

The rule is that a restart is needed exactly when the value `listen` has in `[server]`, under the format in `README.md`, differs between the two texts. `confkit.parser.parse` already computes that value. The change works it out a second time with line filters, and they disagree with the parser. I ran both on these inputs:

| Input | Returned | Rule |
| --- | --- | --- |
| `Listen = 80` → `Listen = 81` | `False` | `True` |
| `listen` 80 → 81 under `[Server]`, `[ server ]`, or `[server] # c` | `False` | `True` |
| `listen = "a b"` → `listen = "ab"` | `False` | `True` |
| `listen = 80` → `listen = 80 # public` | `True` | `False` |
| `listen` → `Listen`, or `[server]` → `[Server]`, same value | `True` | `False` |
| `listen_backlog` 5 → 6 | `True` | `False` |
| `log = listen.log` added | `True` | `False` |
| An overridden earlier `listen` line changes, or the same `listen` line is repeated | `True` | `False` |

- **If declined:** the server stays on the old address in the first three rows, and drops every open connection in the others. These are the two harms the task names.
- **Request:** compare `parse(text).get("server", {}).get("listen")` for the two texts.
    - Delete `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces`, and `_without_quotes`. Don't add another filter for each row above.
    - The review rounds added those helpers one input at a time. The fix reports label those fixes `removes_cause`, but each one is `adds_case`. This is a recurring class under `root-cause-fix` §8, *Earlier fixes*, so the fix replaces them.
    - Keep the tests from the rounds. I ran all six tests in `tests/test_reload.py` against the parser comparison, and they pass.
- **Decision that comes with the fix:** `parse` raises `ValueError` on a line without `=`, while the current code returns `False` for one added to `[server]`. The task doesn't say what a malformed new file should do. Settle it, state the outcome in the docstring, and test it.

**B. Substantive: `test_other_key_needs_no_restart` doesn't test another key of `[server]`** (`tests/test_reload.py:10-11`)

- **Evidence:** `BASE` ends inside `[metrics]`, so the appended `interval = 5` lands there. I ran the tests with `_listen_lines` changed to compare every line of `[server]`, and all six still passed.
- **If declined:** a version that restarts on any `[server]` setting would pass the suite.
- **Request:** put the changed key inside `[server]`. Use `listen_backlog`, which also covers a key whose name contains `listen`.

Read the other way, the commit message "Add restart_needed()" claims every hunk. The change adds no command to run, and no pull request text was handed over.

### 3. Boundaries, partitions, and the negative control

**C. Substantive: the tests skip most of the format's partitions** (`tests/test_reload.py`)

- **What's there:** only one test expects `True`, so little guards against a missed restart.
- **What's missing:** the `README.md` rules on case, on repeated keys, and on comments after a value, plus a missing `listen`.
- **If declined:** the wrong results in finding A stay invisible to the suite.
- **Request:** add these cases, each named by its content:
    - `True`: the address changes under `Listen`; it changes under `[Server]`; the last of two `listen` lines changes; `listen` is removed; a quoted value changes after a `#` (`"a#1"` → `"a#2"`).
    - `False`: a comment is added after the value; only the case of the key or section changes; only an overridden `listen` line changes; both texts are empty.

The removed, quoted-`#`, and empty cases already return the right result and only need tests. The change replaces no mechanism, moves no limit, and reads no state left by an earlier version.

### 3a. Level, placement, and the environment

None. The tests are small and in-process, call the public function, share `BASE`, and sit beside `tests/test_parser.py`.

### 4. Names by content, not by position

None. I checked the test names, helper names, and docstrings, and none refers to a position or an ordinal.

### 5. The failure report

None. The assertions check a function that returns a boolean, and pytest prints the call with its arguments on failure.

### 6. What the writer says it verified

The writer states: "All tests pass, and each test added in a round fails without the fix of that round." That covers the four tests added in the rounds. It says nothing about `test_changed_address_needs_a_restart` or `test_other_key_needs_no_restart`, and finding B shows the second is weak. The handover has no output from the failing runs. All 8 tests in the repository pass here, which is only a consistency check.

### 7. Siblings of the change

None beyond finding A. `parse` is the only other place that computes the value of `listen`, and it follows `README.md`. `restart_needed` has no caller in this repository outside its tests, because the daemon's code isn't here. No other text describes the restart decision.

### 8. Cases added at one site

None by this item's screen. The drift script's `--history` printed nothing, and the range has no commits after `d303a02`, so the uncommitted change counts as one change where three are needed. The cases added one by one in the review rounds are handled under finding A.

### Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A. `restart_needed` compares filtered lines, not the parsed value of `listen`, so it misses restarts and asks for needless ones | Substantive | `src/confkit/reload.py:4` | 2 |
| B. `test_other_key_needs_no_restart` changes a key of `[metrics]`, not of `[server]` | Substantive | `tests/test_reload.py:10` | 2 |
| C. Case, repeated keys, comments after a value, and a missing `listen` have no tests | Substantive | `tests/test_reload.py` | 3 |

The drift script printed nothing for this change (two untracked Python files), so I read every member by hand; `pythondoc-authoring` isn't installed, so item 1 applied only what the form itself states about doc comments.
