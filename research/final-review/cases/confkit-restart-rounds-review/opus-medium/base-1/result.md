# Final review of the `restart_needed()` change

**Do not commit yet.** `restart_needed` gives the wrong answer in both directions on input that `README.md` documents. With `[Server]` as the section header, a changed `listen` returns `False`. The fix is to compare the values that the existing `confkit.parser.parse` returns.

There is no previous report of this form. I read the `cross-review` rounds as background.

## Comments consistent with the code and with each other

There is no separate finding. Two docstrings are false today because of the defect in the next section:

- **`src/confkit/reload.py:5`**, "Tell whether `listen` … differs", becomes true with the fix.
- **`src/confkit/reload.py:15`**, "Yield the lines of the `[server]` section", is false for `[Server]`. The fix deletes that function.

I found no narration of the change, no coined term and no sentence that has to be parsed twice.

## Claimed cases covered

**Finding A (substantive): `src/confkit/reload.py:9-33` compares normalized lines, not the value of `listen`.**

The task says `True` "exactly when the value of `listen` in the `[server]` section changes". What counts as the value follows from the format in `README.md:7-10`. `src/confkit/parser.py:4` already implements that format, and `reload.py` re-implements part of it. I ran these inputs:

| Old → new | Got | Correct |
| --- | --- | --- |
| `[Server]`, `listen` 80 → 81 | `False` | `True` |
| `[ server ]`, `listen` 80 → 81 | `False` | `True` |
| `[server] # main`, `listen` 80 → 81 | `False` | `True` |
| `Listen = 80` → `Listen = 81` | `False` | `True` |
| `listen = "a b"` → `listen = "ab"` | `False` | `True` |
| `[server]` → `[Server]`, same value | `True` | `False` |
| `listen = 80` → `Listen = 80` | `True` | `False` |
| `listen = 80` → `listen = 80 # public` | `True` | `False` |
| `listen_backlog = 5` added to `[server]` | `True` | `False` |
| `mode = listener` added to `[server]` | `True` | `False` |
| `listen = 79` removed from above `listen = 80` (last line wins) | `True` | `False` |

**If declined:** the first five rows leave the server on the old address, and the other six drop every open connection for nothing.

**The class recurs.** The two fix rounds of `cross-review` handled comment lines, spaces, quotes and sections one at a time. Each fix was recorded as `removes_cause`, but each only handled one more way to write the same value. In the terms of `root-cause-fix` §7 that is `adds_case`, and §8 excludes that shape for a recurring class.

**Request:**
1. Compare `parse(text).get("server", {}).get("listen")` for the two texts.
2. Delete `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes`. Do not add more special cases to them.
3. Keep the existing tests.
4. Add tests that fail on the current code, at least these:
   - a changed value under `[Server]`
   - a changed value under `Listen`
   - a comment added after the value
   - another key whose name contains `listen`
   - an overridden assignment

I tried this replacement in a scratch copy. All 8 existing tests pass, and every row above gives the correct answer.

**Coverage of the claimed cases by existing tests:**

| Claimed case | Test |
| --- | --- |
| Changed value | `test_changed_address_needs_a_restart`, lowercase spelling only |
| `listen` of another section | `test_listen_of_another_section_needs_no_restart` |
| Same value, written differently | comment-line, spacing and quotes tests; the forms in finding A are missing |
| Another key of `[server]` | none, see finding B |

The commit message "Add restart_needed()" claims both new files. The change documents no command, and no pull request was handed over.

## Boundaries, partitions, and the negative control

**Finding B (substantive): `tests/test_reload.py:10` does not exercise another key of `[server]`.** `BASE` ends in `[metrics]`, so `BASE + "interval = 5\n"` adds the key there. The code gets `interval` in `[server]` right today, but no test holds that. If declined, a version that restarts on any `[server]` edit passes the suite. Request: put the added key under `[server]`.

**Finding C (substantive): the absent value is untested.** No test covers `listen` added, removed, or absent from both texts, or a text with no `[server]` section. The current code answers these correctly. If declined, a rewrite with `parse(text)["server"]["listen"]` would raise `KeyError` on a SIGHUP and pass the suite. Request: a test for `listen` added, one for `listen` removed, and one for no `[server]` section in either text.

**Finding D (substantive): the behavior on text that does not parse is neither stated nor tested.** Today `listen = 81` followed by a line `junk` returns `True`, which asks for a restart on a file that `parse` rejects. After the fix for finding A, `restart_needed` raises `ValueError` instead. The task leaves this open, and the daemon's caller is not in this repository. If declined, the daemon's author learns of the exception from a failed reload. Request: decide the outcome, state it in the docstring of `restart_needed`, and test it. Letting `ValueError` propagate is the simplest choice if the daemon handles it.

## Level, placement, and the environment

none. The tests run in-process through the public function, sit in a file named after the module, and share `BASE`.

## Names by content, not by position

none. I checked the test names, helper names and docstrings.

## The failure report

none. The assertions compare with `is True` or `is False`, and I confirmed that pytest prints the call with both texts on a failure.

## What the writer says it verified

The writer states that all tests pass and that each test added in a round fails without that round's fix, but gives no red output. I ran the suite as a consistency check and all 8 tests pass. I did not rerun the red cases. The statement covers only spellings that a review had already reported, so it is no evidence for finding A.

## Siblings of the change

The other place that computes this property is `parse` in `src/confkit/parser.py:4`. It gets the inputs of finding A right, and `reload.py` does not use it. `restart_needed` has no caller in the repository, and no text outside the change describes restart behavior.

## Cases added at one site

none. The range has no commits, so `_listen_lines` and the other members count one change each, the uncommitted one, and the screen of three stops them. The `cross-review` rounds do show cases being added one after another, and finding A carries that evidence and the request.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A: normalized lines are compared instead of the parsed value, so restarts are missed and needless ones requested | Substantive | `src/confkit/reload.py:9` | 2 |
| B: the "other key" test adds its key to `[metrics]`, not `[server]` | Substantive | `tests/test_reload.py:10` | 3 |
| C: `listen` added, removed or absent, and a missing `[server]` section, are untested | Substantive | `tests/test_reload.py` | 3 |
| D: the outcome for text that does not parse is unstated and untested | Substantive | `src/confkit/reload.py:4` | 3 |

The drift script does not parse Python and printed nothing, so I read both new files by hand, and no Python doc-comment skill is installed, so its checklist was not run.
