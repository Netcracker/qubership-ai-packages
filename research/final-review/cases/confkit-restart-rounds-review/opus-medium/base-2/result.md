# Final review of "Add restart_needed()"

The change is not ready to commit. There is one substantive finding, which covers ten failing inputs. `restart_needed` compares the lines that mention `listen`, not the value of `listen`, so it gives false restarts and misses real ones. The three review rounds each fixed the reported inputs and left that decision in place. The repository already has the function that reads the value: `confkit.parser.parse`.

No previous report of this form was handed over, so there is no opening table. The cross-review rounds are read as history under items 6 and 8.

## Item 1: comments consistent with the code and with each other

There is no separate finding, but two docstrings are false because of the defect filed under item 2:

- **`src/confkit/reload.py:5`:** it says the function tells whether `listen` differs. The body compares lines.
- **`src/confkit/reload.py:15`:** "Yield the lines of the `[server]` section" is false for `[Server]`, `[ server ]`, and `[server] # main`, for which it yields nothing.

The requested fix makes the first true and removes the second. The change has no inline comments, no narration of the change, no dense sentence, and no coined term.

## Item 2: claimed cases covered

| Claimed case | Test | Result |
| --- | --- | --- |
| `True` when `listen` in `[server]` changes | `test_changed_address_needs_a_restart` | Covered only for the plain spelling |
| `False` when another key changes | `test_other_key_needs_no_restart` | The added key lands in `[metrics]`, the last section of `BASE`; no test changes another key of `[server]` |
| `False` when `listen` of another section changes | `test_listen_of_another_section_needs_no_restart` | Covered |
| `False` when only the notation changes | the comment, spacing, and quotes tests | Covered only for these three notations |
| "exactly when the value changes" | none for the inputs below | **Not met** |

**Finding (substantive): `restart_needed` decides from the text of lines, not from the value the daemon reads.** It is at `src/confkit/reload.py:4-33`, mainly `_listen_lines` and `_server_lines`.

- **Rule:** the result is `True` exactly when the value that `README.md`'s format gives `listen` in `[server]` differs between the two texts.

I ran these inputs. "Expected" follows the README and matches what `parse` returns for both texts.

| Input | Returned | Expected |
| --- | --- | --- |
| `[Server]`, `listen` 80 to 81 | `False` | `True` |
| `[ server ]`, 80 to 81 | `False` | `True` |
| `[server] # main`, 80 to 81 | `False` | `True` |
| `Listen = 80` to `Listen = 81` | `False` | `True` |
| `listen = "a b"` to `listen = "ab"` | `False` | `True` |
| `listen = 80` to `listen = 80 # public` | `True` | `False` |
| `listen = 80` to `Listen = 80` | `True` | `False` |
| first of two `listen` lines changes, the last stays 82 | `True` | `False` |
| `listen_backlog` 5 to 6 | `True` | `False` |
| `log = listen.log` to `log = other.log` | `True` | `False` |

A redundant second `listen = 80` line also returns `True` where `False` is expected.

- **If declined:** the first five rows leave the server on the old address. The others drop every open connection for nothing. The task names both as the harm to avoid.
- **Request, the code:** use `parse` on both texts and compare `listen` of `server`, treating a missing section or key as absent, for example `parse(text).get("server", {}).get("listen")`. Delete `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces`, and `_without_quotes`. Do not add more line cases: `root-cause-fix` §8 rules out `adds_case` for a recurring class. I checked this comparison in memory, and all six existing tests pass with it.
- **Request, the tests:** keep the existing ones and add these to `tests/test_reload.py`:
  - a changed value under a section name or key in another letter case;
  - a trailing comment on the `listen` line;
  - a duplicate key whose overridden value changes;
  - another key of `[server]` whose name contains `listen`;
  - `listen` added or removed, which returns the right result today but has no test.
- **To settle with the fix:** `parse` raises `ValueError` on a line without `=`, while the current code ignores such a line. The task does not say what a malformed file should do, so state in the docstring that the error propagates, or handle it if the daemon needs that.

In the other direction, the message "Add restart_needed()" claims both files, and there is no unclaimed hunk. The change documents no command. No pull request text was handed over.

## Item 3: boundaries, partitions, and the negative control

There is no separate finding. Negative controls exist, but the missing partitions are those of the rule in item 2 and are requested there. The change moves no limit, replaces no mechanism, and passes no existing setting to a new consumer.

## Item 3a: level, placement, and the environment

None. The tests are in-process, call the public function, sit in a file named for the module, and share `BASE`. The full suite passes: 8 tests.

## Item 4: names by content, not by position

None. Every test name states a scenario and its outcome.

## Item 5: the failure report

None. The assertions use `is True` or `is False` on a function that returns a boolean, and pytest prints the call with its arguments.

## Item 6: what the writer says it verified

The writer states red evidence for the tests added in rounds. It holds: I disabled each of the four fixes in memory, and exactly the matching test failed each time. No such evidence is stated for the two original tests, `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart`.

"All tests pass" is also true, but it does not show that the rule holds, as item 2 demonstrates. The fix reports label all four fixes `removes_cause`. By `root-cause-fix` §7 they are `adds_case`, because the comparison of lines stayed in place.

## Item 7: siblings of the change

There is no separate finding. `parse` (`src/confkit/parser.py:4`) is the other place that computes the value of `listen`, and it does so correctly for every input above. The new module is a second, partial reader of the same format, and the item 2 request removes it. `restart_needed` has no callers in the repository, and no other text describes the restart behavior.

## Item 8: cases added at one site

None by this item's own count. The commit range is empty and the uncommitted change counts as one change, so no member reaches three.

The run directory still shows the pattern this item looks for. Round 1 added comment lines and spacing, and round 2 added quotes and sections, all to the same decision. That history is why item 2 asks for the cause to be replaced. Round 3's approval with no findings does not show that the list of cases is complete.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares lines that mention `listen` instead of the parsed value, so it misses real changes and asks for needless restarts; the tests omit those cases | Substantive | `src/confkit/reload.py:4-33`, `tests/test_reload.py` | 2 |

Two checks could not be done as the form asks: `comment-drift.py` does not parse Python, so it printed nothing and I read both files by hand, and `pythondoc-authoring` is not installed, so its checklist was not run over the two docstrings.
