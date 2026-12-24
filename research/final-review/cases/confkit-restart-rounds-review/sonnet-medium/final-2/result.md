## Final review: do not commit yet

`restart_needed()` still gets the task's central rule wrong: it asks for restarts that aren't needed and misses ones that are. It compares edited raw lines, while `confkit.parser.parse` already computes the value of `listen`. The review rounds fixed four symptoms of this one at a time.

There is one substantive finding, under item 8.

### 1. Comments consistent with the code and with each other
The docstrings of `restart_needed` (`src/confkit/reload.py:5`) and `_server_lines` (`:15`) are false for some inputs, such as a `[Server]` header. The item 8 finding covers this. I found no coined terms, no comments that narrate the change and no inline comments. No Python doc-comment skill is installed, so that checklist was not run.

### 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| A changed `listen` in `[server]` returns `True` | `test_changed_address_needs_a_restart` |
| Another key returns `False` | `test_other_key_needs_no_restart` |
| A comment line, spacing or quotes return `False` | `test_comment_that_names_the_key_needs_no_restart`, `test_spacing_needs_no_restart`, `test_quotes_need_no_restart` |
| `listen` in another section returns `False` | `test_listen_of_another_section_needs_no_restart` |

"Returns `True` exactly when the value changes" does not hold; see item 8. The change names no commands to run, and both new files belong to "Add restart_needed()".

### 3. Boundaries, partitions and the negative control
Both outcomes have tests. An added or removed `listen` has none, and I list it with the tests owed under item 8. The function is new, so it replaces nothing and no limit or mechanism changes.

### 3a. Level, placement and the environment
None. The tests call the function in process, sit in `tests/` beside the parser's tests, share `BASE` and need no optional service.

### 4. Names by content, not by position
None. Test and helper names describe their content.

### 5. The failure report
None. pytest's assertion rewriting prints the result and the call behind each `is True` or `is False`, and there are no parameterized cases.

### 6. What the writer says it verified
You report that all tests pass and that each test added in a round fails without that round's fix. No log of the failing runs came with the handover, and I did not repeat them. My own run with `PYTHONPATH=src` gave 8 passed, including the existing parser tests.

### 7. Siblings of the change
The repository has no caller of `restart_needed`; the daemon is not in it. The other code that reads `listen` is `parser.parse`, covered under item 8. `README.md` describes the format and does not list functions.

### 8. Cases added at one site

**Substantive: the comparison re-implements the parser one case at a time** (`src/confkit/reload.py:4-35`)

**Property:** whether the effective value of `listen` in `[server]`, as `README.md` defines the format, differs between the two texts.

The review record shows one class of defect, fixed after two rounds:
- **After round 1:** comment lines (F-001) and spacing (F-002).
- **After round 2:** quotes (F-003) and other sections (F-004).

I ran these other inputs, which none of those fixes names. "Expected" follows the README and matches what `parse` returns.

| Change between old and new text | Got | Expected |
| --- | --- | --- |
| `listen = 80` → `listen = 80 # public` | `True` | `False` |
| `[server]` → `[Server]`, `[ server ]` or `[server] # main` | `True` | `False` |
| `listen` → `Listen` | `True` | `False` |
| `listen_backlog = 5` or `name = listener` added | `True` | `False` |
| `listen = 81` added above the final `listen = 80` | `True` | `False` |
| `80` → `81` under `[Server]` | `False` | `True` |
| `Listen = 80` → `Listen = 81` | `False` | `True` |
| `listen = "a b"` → `listen = "ab"` | `False` | `True` |

**If declined:** ordinary edits drop every open connection, and a file that writes `[Server]` or `Listen` never moves its socket.

**Request:** compute the value where the format is already owned, by comparing `parse(text).get("server", {}).get("listen")` for the two texts. This replaces `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`. Adding more cases to those helpers is not a fix.

- **Keep the existing tests.**
- **Add tests** for an inline comment, `Listen` and `[Server]` (both a changed and an unchanged value), a repeated key, `listen_backlog`, and an added or removed `listen`. The current code already returns `True` for a removed `listen`, but nothing tests it.
- **Decide what an invalid file does.** `parse` raises `ValueError` on a line with no `=`, while the current function returns a boolean. The task does not say what the daemon expects, so choose that behavior and test it.

No other member had inputs tried. The new code is uncommitted Python, so no other member reaches the three-change screen.

### Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Line-by-line comparison gives false and missed restarts; use `parse` | Substantive | `src/confkit/reload.py:4-35` | 8 |

The drift script parses only JVM languages and printed nothing for this Python change, so I checked the docstrings by reading both new files.
