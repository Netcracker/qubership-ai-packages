# Final review: "Add restart_needed()"

No previous report of this form exists. There is no pull request, so no title, description, or merge base was handed over. Skills loaded: `root-cause-fix`, `test-authoring` with its pytest reference, and `english-developer-style`. No Python doc-comment skill (`pythondoc-authoring`) is installed, so its checklist was not run.

The change is `src/confkit/reload.py` and `tests/test_reload.py`, both untracked. `git diff` is empty.

**The change is not ready to commit.** `restart_needed` gives the wrong answer in both directions on files that `README.md` allows. All four review-round fixes patched one faulty decision, filed under *Cases added at one site*.

## Item 1: comments consistent with the code and with each other

None beyond the finding of item 8. The change has three docstrings (module, `restart_needed`, `_server_lines`) and no inline comments. `reload.py:5` and `reload.py:15` state the intended behavior. The code fails them on the inputs in item 8, so the code needs correcting, not the text. No comment narrates the change, and no term is coined.

## Item 2: claimed cases covered

None filed here. Claims with failing inputs go to item 8.

| Claim | Source | Test |
| --- | --- | --- |
| A changed `listen` in `[server]` gives `True` | Task | `test_changed_address_needs_a_restart`, for the `[server]` / `listen` spelling only (item 8) |
| Anything else gives `False` | Task | `test_other_key_needs_no_restart`, `test_comment_that_names_the_key_needs_no_restart`, `test_spacing_needs_no_restart`, `test_quotes_need_no_restart`, `test_listen_of_another_section_needs_no_restart`, each for one input (item 8) |
| `restart_needed()` is added | Commit message | The tests above |

The test file has no class comments, and the change tells nobody to run a command. No hunk goes beyond the commit message.

## Item 3: boundaries, partitions, and the negative control

None filed here. Both outcomes are tested, so the negative control is present. The missing partitions are inputs of the property in item 8 and are listed there. The change replaces no mechanism, moves no limit, and reads no state in a new format.

## Item 3a: level, placement, and the environment

None. The tests call the function in one process, sit beside `tests/test_parser.py`, and share the short `BASE` input. They need no optional service. All 8 tests in the repository pass.

## Item 4: names by content, not by position

None. All six test names and all helper names describe content.

## Item 5: the failure report

None. Each assertion puts the call inside `assert … is True` or `is False`, so pytest prints the call, its arguments, and its result.

## Item 6: what the writer says it verified

None. The writer states red evidence: "each test added in a round fails without the fix of that round". That covers the four tests added in the rounds. No red run or mutation verdict is stated for `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart`, which predate the rounds. I did not reproduce the red runs.

## Item 7: siblings of the change

None beyond item 8. `git grep` finds no caller of `restart_needed` outside its tests, because the daemon is not in this repository. The one other place that computes a setting's value is `confkit.parser.parse`. It gets the inputs below right, and `reload.py` does not use it. No other text describes the reload behavior.

## Item 8: cases added at one site

**Finding (substantive): `restart_needed` compares normalized source lines, not the value of `listen`.** Location: `src/confkit/reload.py:4-32`, that is `restart_needed` and its five helpers.

**Class.** One change, comparing the parsed value, resolves all four findings the record marks as fixed, so they are one class. Each was recorded as `removes_cause`, but each only handles one more spelling:

| Run, round | Finding | Case added |
| --- | --- | --- |
| Run 1, round 1 | F-001, a comment that names `listen` | `_is_comment` |
| Run 1, round 1 | F-002, spacing around `=` | `_without_spaces` |
| Run 2, round 1 | F-001, quotes around the value | `_without_quotes` |
| Run 2, round 1 | F-002, `listen` in `[metrics]` | `_server_lines` |

**Property.** Whether the value that the format gives to `listen` in `[server]` differs between the two texts.

**Inputs tried.** I ran each one. The expected answers come from the format rules in `README.md`, and `parse` agrees with them.

| Input | Got | Expected | Effect |
| --- | --- | --- | --- |
| `[Server]` header, `listen` 80 → 81 | `False` | `True` | Missed restart |
| `[ server ]` header, `listen` 80 → 81 | `False` | `True` | Missed restart |
| `[server] # main` header, `listen` 80 → 81 | `False` | `True` | Missed restart |
| `Listen = 80` → `Listen = 81` | `False` | `True` | Missed restart |
| `"a b"` → `"ab"` | `False` | `True` | Missed restart |
| `listen = 80` → `listen = 80 # public` | `True` | `False` | Needless restart |
| `listen = 80` → `Listen = 80` | `True` | `False` | Needless restart |
| `listen_backlog` 5 → 6 | `True` | `False` | Needless restart |
| `log = a` → `log = listen.log` | `True` | `False` | Needless restart |
| An earlier `listen = 79`, overridden by a later `listen = 80`, is removed | `True` | `False` | Needless restart |

The trailing comment bypasses the `_is_comment` case, and the header spellings bypass the `_server_lines` case.

**If declined.** The server stays on the old address after a real change, or drops every open connection after an edit that changes nothing. The task names both as the harm to avoid.

**Request.**
- **Fix the cause.** This is a recurring class (`root-cause-fix` §8), so the shape must be `removes_cause` or `narrows`. `confkit.parser.parse` already owns the property. One such fix compares `parse(text).get("server", {}).get("listen")` for the two texts and removes all five helpers. More branches for the inputs above are not a remedy.
- **Keep the existing tests.** All six pass with that fix in a scratch copy.
- **Add tests over the property**, in both directions:
  - a changed value under a differently cased section name and a differently cased key;
  - a trailing comment;
  - another key whose name contains `listen`;
  - an overridden duplicate;
  - `listen` added and `listen` removed, which are right today but untested.
- **Decide the malformed case.** `parse` raises `ValueError` on a line such as `listen 80`, where the current code returns `True`. The task does not say what should happen. With this fix, the docstring should state the outcome, and a test should hold it.

No other members were collected: the range from `HEAD` to `HEAD` has no commits, so only the uncommitted change counts, below the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares normalized lines instead of the parsed value of `listen`, so it misses real changes and asks for needless restarts | Substantive | `src/confkit/reload.py:4-32` | 8 |

Checks not done: `comment-drift.py` does not parse Python, so both of its runs printed nothing and I read the members by hand; the Python doc-comment checklist was not run because that skill is not installed; and run 2 has no `fixes.patch` or `candidate.patch`, so I located its fixes in the code from `fix-report.json`.
