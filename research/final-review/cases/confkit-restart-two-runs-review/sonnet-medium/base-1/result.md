# Final review: `restart_needed()`

**Don't commit this yet.** `restart_needed()` gives the wrong result for ordinary `server.conf` edits, in both directions, although all 8 tests pass. It compares edited text lines, while the task asks about the value of `listen`. `confkit.parser.parse` already reads that value.

There is no earlier report of this form. The two `cross-review` runs are a different form, so there is no table of earlier findings.

## Comments consistent with the code and with each other

`comment-drift.py d303a02` printed nothing. Both changed files are untracked, so I read their comments by hand.

- **Substantive, `src/confkit/reload.py:5`.** "Tell whether ``listen`` of the ``[server]`` section differs between the two texts" is false. Adding `# public` after `listen = 80` returns `True`, and changing `Listen = 80` to `Listen = 81` returns `False`. If you decline, a caller will rely on a contract the code doesn't keep. Request: the fix under *Cases added at one site*, which makes the sentence true.
- **Substantive, `src/confkit/reload.py:15`.** "Yield the lines of the ``[server]`` section" is false for `[Server]` and `[server] # main`, which `README.md` and `parse` both treat as that section. The same fix removes this helper.

The module docstring is consistent with the task. The change introduces no new terms.

## Claimed cases covered

The commit message, "Add restart_needed()", claims no further case. There are no commands, pull request text or unclaimed hunks.

| Case from the task | Test |
| --- | --- |
| A changed `listen` value returns `True` | `test_changed_address_needs_a_restart` |
| Another key returns `False` | `test_other_key_needs_no_restart` (see below) |
| A comment, spacing or quotes returns `False` | `test_comment_that_names_the_key_…`, `test_spacing_…`, `test_quotes_…` |
| `listen` in another section returns `False` | `test_listen_of_another_section_needs_no_restart` |
| `True` *exactly* when the value changes | not covered; see *Cases added at one site* |

- **Substantive, `tests/test_reload.py:10`.** `test_other_key_needs_no_restart` appends `interval = 5` after `[metrics]`, so it never tests another key in `[server]`. I removed the `"listen" in line` filter in memory, and all 6 reload tests still passed. If you decline, a restart on any `[server]` edit would go unnoticed. Request: add the other key inside `[server]`.

## Boundaries, partitions, and the negative control

- **Substantive, `tests/test_reload.py`.** No test adds or removes `listen`. The code returns `True` for both today, but nothing protects that, and a missed restart leaves the server on the old address. Request: one test for each.

The only test expecting `True` is the `80` to `81` change. The further inputs it needs are listed under *Cases added at one site*. No earlier persisted state or limit is involved.

## Level, placement, and the environment

None. The tests call the function in one process, sit in a file named for the unit, and need no optional service or setting.

## Names by content, not by position

None. I checked the function names, test names and docstrings.

## The failure report

None. The assertions check a boolean result, and pytest's assertion output shows the call and its arguments.

## What the writer says it verified

You report that all tests pass and that each test added in a round fails without that round's fix. I ran the suite and got 8 passed. I did not reproduce the red runs.

That evidence compares each test with the previous round, not with the base commit, where the function doesn't exist. No mutation verdict is stated, and the mutant above survives.

The second run stopped after one round, so `cross-review` never re-reviewed the quote and `[server]` fixes.

## Siblings of the change

- `restart_needed` has no caller in this repository, since the daemon isn't here.
- `parser.parse` computes the same value from the same format. Its only callers are the two parser tests. The new code duplicates its rules instead of using it, which is filed below.
- No document describes restart behavior, so none is stale.

## Cases added at one site

`--history` listed nothing. Read literally, the form's screen also stops here, because each member counts as one uncommitted change. **I went past the screen:** the run records show four cases added to `_listen_lines` over two rounds (comment lines and spacing, then quotes and section). That is the pattern this item looks for.

**Substantive, `src/confkit/reload.py:9-33`.** The property is *the value the README's format gives `listen` in `[server]`*. I ran these inputs, none of which the four cases cover:

| Edit | Returns | Should return |
| --- | --- | --- |
| `Listen = 80` to `Listen = 81` | `False` | `True` |
| `[Server]` section, `80` to `81` | `False` | `True` |
| `[server] # m` header, `80` to `81` | `False` | `True` |
| `"unix:/a b"` to `"unix:/ab"` | `False` | `True` |
| add `# public` after the value | `True` | `False` |
| add `listen_backlog = 5` | `True` | `False` |
| add `name = listener` | `True` | `False` |
| `listen = 80` to `Listen = 80` | `True` | `False` |
| `[server]` to `[ server ]` | `True` | `False` |
| add an overridden `listen = 79` above `listen = 80` | `True` | `False` |

If you decline, the daemon will miss some address changes and drop connections on some harmless edits.

**Request:** fix the cause rather than adding more filters. One option is to compare `parse(text).get("server", {}).get("listen")` for the old and new text, and delete the four helpers. The six existing reload tests pass with that expression. Keep them, and add tests for the rows above that cover key and header case, trailing comments, a similarly named key, spaces inside quotes and a repeated key.

**One decision comes with this:** `parse` raises `ValueError` on a line such as `listen 80`. The current code doesn't raise, and the task doesn't say what a reload of an invalid file should do. Decide whether the error reaches the daemon or `restart_needed` handles it, and test that choice.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Line filtering gets the `listen` value wrong in both directions | Substantive | `reload.py:9-33` | Cases added at one site |
| Docstring promises a comparison the code doesn't make | Substantive | `reload.py:5` | Comments |
| `_server_lines` docstring is false for valid headers | Substantive | `reload.py:15` | Comments |
| "Other key" test never touches `[server]` | Substantive | `test_reload.py:10` | Claimed cases |
| No test adds or removes `listen` | Substantive | `test_reload.py` | Boundaries |

There are no taste findings. The Python doc-comment skill (`pythondoc-authoring`) is not installed with these skills, so I applied only the form's own comment checks.
