**The change is not ready to commit.** `restart_needed` compares raw lines that contain `listen`, not the value of `listen`. I ran 14 inputs through it, with `confkit.parser.parse` on `[server]` `listen` as the expected answer, and all 14 came out wrong. Some restart without need, and others miss a restart. The existing 8 tests pass.

### 1. Comments consistent with the code and with each other

**Substantive: two docstrings are false.**
- `src/confkit/reload.py:5` says it tells "whether `listen` of the `[server]` section differs". Adding `listen_backlog = 5` to `[server]` returns `True` although `listen` did not change.
- `src/confkit/reload.py:21` says `_server_lines` yields "the lines of the `[server]` section". It yields nothing for `[Server]` or `[server] # main`, which `README.md` and `parse` accept as that section.

The request is the fix under item 2. It makes the first sentence true and removes `_server_lines`. No inline comments or coined terms.

### 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| A changed address needs a restart | `test_changed_address_needs_a_restart` |
| Another key needs no restart | `test_other_key_needs_no_restart`, which does not test it (below) |
| A comment, spacing or quotes need no restart | `test_comment_that_names_the_key_…`, `test_spacing_…`, `test_quotes_…` |
| `listen` of another section needs no restart | `test_listen_of_another_section_needs_no_restart` |
| `True` **exactly** when the value changes | Not met |
| "Add restart_needed()" | All of the above |

**Substantive: the result is wrong in both directions** (`reload.py:4-37`). In the table, `[server]` comes before each line unless a header is shown.

| Old → new | Got | Correct |
| --- | --- | --- |
| `Listen = 80` → `Listen = 81` | `False` | `True` |
| `[Server]`, `listen` 80 → 81 | `False` | `True` |
| `[server] # m`, `listen` 80 → 81 | `False` | `True` |
| `listen = a"b` → `listen = ab` | `False` | `True` |
| `listen = "a b"` → `listen = ab` | `False` | `True` |
| `listen = 80` → `listen = 80 # public` | `True` | `False` |
| `listen = 80` → `Listen = 80` | `True` | `False` |
| `[server]` → `[Server]`, same value | `True` | `False` |
| `[server]` → `[server] # main`, same value | `True` | `False` |
| `[server]` → `[ server ]`, same value | `True` | `False` |
| `listen_backlog = 5` added | `True` | `False` |
| `log = /var/log/listen.log` added | `True` | `False` |
| `listen = 81` added above `listen = 80` (the last one wins) | `True` | `False` |
| A second `[server]` block repeats `listen = 80` | `True` | `False` |

A missed restart leaves the server on the old address, and an extra one drops every connection.

**Request:** compare `parse(text).get("server", {}).get("listen")` for the two texts, using the existing `confkit.parser.parse`, and delete the five private helpers. More special cases in the line filter would not fix this, because it is a second, partial parser of the same format.

This has one consequence to decide on: `parse` raises `ValueError` on a line without `=`. The daemon's SIGHUP path then has to handle that error, or `restart_needed` has to define an answer for it. The task does not say which.

**Substantive: `test_other_key_needs_no_restart` never adds a key to `[server]`** (`tests/test_reload.py:10-11`). `BASE` ends inside `[metrics]`, so the appended `interval = 5` lands there. A version that restarted on any change within `[server]` would still pass this test. **Request:** add the key after `listen = 80`.

No command lines are claimed, and no hunk goes beyond the task.

### 3. Boundaries, partitions, and the negative control

**Substantive: these partitions have no test:**
- `listen` added, and `listen` removed
- a key or section name in another case
- a trailing comment after the value or the header
- a longer key such as `listen_backlog`
- a repeated `listen`
- a value that contains `#` or a space inside quotes

**Request:** a test for each, with both outcomes where the input can change the value. Positive and negative controls exist today only for the plain spelling. The change reads no earlier persisted state and sets no limits.

### 3a. Level, placement, and the environment

None. The tests run in process, sit in `tests/test_reload.py` beside `tests/test_parser.py`, share `BASE`, and need no optional service.

### 4. Names by content, not by position

None. I checked the test names and member names; none refers to a position or ordinal.

### 5. The failure report

None. The `is True` and `is False` assertions are on a function that returns a boolean, and pytest shows the call in the failure.

### 6. What the writer says it verified

The writer states that all tests pass and that each test added in a round fails without that round's fix. No failing output or mutation verdict came with it. From reading the round patches, the claim looks right for the four tests added with fixes, but I did not run them against the older code. It does not cover the two original tests, and it says nothing about inputs no test has.

### 7. Siblings of the change

The other reader of this setting is `parse`, which handles the inputs above as `README.md` describes. The finding is that `reload.py` does not use it (item 2). `git ls-files` and the repository text show no daemon caller, and no other text describes restart behavior.

### 8. Cases added at one site

`none`: all 6 new members have only one change in the range (the uncommitted one), so they stop at the three-change screen.

The `cross-review` snapshots do show `_listen_lines` gaining comment, spacing, quote and section handling over its rounds. The form does not count those as changes, but they point the same way as item 2: replace the line filter rather than extend it. The round 3 `approve` missed all the inputs above.

### Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Compares lines, not the value: extra and missed restarts | Substantive | `src/confkit/reload.py:4-37` | 2 |
| "Other key" test adds the key to `[metrics]` | Substantive | `tests/test_reload.py:10-11` | 2 |
| Added, removed, case, comment, longer-key and repeated-key inputs untested | Substantive | `tests/test_reload.py` | 3 |
| Two docstrings state something false | Substantive | `src/confkit/reload.py:5`, `:21` | 1 |

Two checks were limited: `comment-drift.py` printed nothing for these untracked files, so I read the members by hand, and no Python doc-comment skill was in the provided skills directory. I changed no files and committed nothing.
