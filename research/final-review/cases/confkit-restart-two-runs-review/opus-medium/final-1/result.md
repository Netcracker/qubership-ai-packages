# Final review: `restart_needed()`

This is the first pass of this form, and no previous report was handed over. I loaded `test-authoring` (with its pytest reference), `root-cause-fix` and `english-developer-style`. No doc-comment skill for Python is installed, so item 1 applies only what its own text states.

**The change is not ready to commit.** `restart_needed` compares normalized lines where it should compare the parsed value. It misses required restarts and asks for ones that are not needed.

### Item 1: comments consistent with the code and with each other

None filed here. I checked the module docstring and the docstrings of `restart_needed` and `_server_lines`.
- The two function docstrings state the intended contract, and the code breaks it for some inputs. For example, `_server_lines` yields nothing for `[Server]`. The defect is in the code, so it is filed under item 8.
- The change coins no term, narrates no change and adds no inline comment.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `listen` in `[server]` changes: `True` | `test_changed_address_needs_a_restart` |
| `listen` in another section changes: `False` | `test_listen_of_another_section_needs_no_restart` |
| The value stays and its spelling changes: `False` | `test_spacing_needs_no_restart`, `test_quotes_need_no_restart`, `test_comment_that_names_the_key_needs_no_restart`; other spellings are under item 8 |
| Another setting changes: `False` | `test_other_key_needs_no_restart`, which only adds a key to `[metrics]`; the `[server]` case is under item 8 |

- The function covers "exactly when the value changes" only in part. That finding is filed once, under item 8.
- The change adds no command line, and both files are claimed by the message "Add restart_needed()".
- No pull request was mentioned, so there is no title or description to check.

### Item 3: boundaries, partitions, and the negative control

None filed here. Both outcomes are tested, so the suite has its negative control. The missing partitions are all inputs of the property in item 8, which takes them over.

### Item 3a: level, placement, and the environment

None. The tests call the pure function in one process, need no service, and sit in a file of their own beside `tests/test_parser.py`. They share `BASE`.

### Item 4: names by content, not by position

None. I checked every function name, test name and docstring, and none refers to a position.

### Item 5: the failure report

None. Each test puts the call inside the `assert`, so pytest prints the call with both texts and the returned value.

### Item 6: what the writer says it verified

None. The writer states that each test added in a round fails without that round's fix, which covers four tests. The statement does not cover the two tests that predate the rounds, `test_changed_address_needs_a_restart` and `test_other_key_needs_no_restart`. I did not verify the claim.

### Item 7: siblings of the change

None filed here.
- `restart_needed` has no caller in the repository, and no text at `HEAD` mentions restart, reload or SIGHUP.
- The one sibling is `confkit.parser.parse`, which already computes the same property correctly. Item 8 uses it.

### Item 8: cases added at one site

**Finding (substantive): `restart_needed` recognizes spellings of `listen` one by one instead of comparing its value.**

**Where:** `src/confkit/reload.py:4-33`, that is `restart_needed` and its helpers.

**Pattern:** the review record shows four fixes, made after two rounds in two runs. One change resolves all four, so they form one class (`root-cause-fix` §1).

| Fix | Case added |
| --- | --- |
| Run 1, round 1, F-001 | `_is_comment` drops whole-line comments |
| Run 1, round 1, F-002 | `_without_spaces` drops spaces |
| Run 2, round 1, F-001 | `_without_quotes` drops quotes |
| Run 2, round 1, F-002 | `_server_lines` selects the section |

The fix reports label each one `removes_cause`, but each handles one more input beside the same line comparison, which is `adds_case`.

**Property:** whether the value that the configuration format gives `listen` in `[server]` differs between the two texts. `README.md:7-10` defines the format.

**Inputs tried:** I ran each pair through `restart_needed` and took the expected answer from the README rules and `parse`.

| Input | Returned | Expected |
| --- | --- | --- |
| Under `[Server]`, `listen` goes from 80 to 81 | `False` | `True` |
| `Listen = 80` becomes `Listen = 81` | `False` | `True` |
| Under `[server] # main`, `listen` goes from 80 to 81 | `False` | `True` |
| `listen = 80` becomes `listen = 80 # public` | `True` | `False` |
| `listen = 80` becomes `Listen = 80` | `True` | `False` |
| `[server]` becomes `[Server]`, same value | `True` | `False` |
| `listen = 80` then `listen = 81` becomes only `listen = 81` | `True` | `False` |
| `listen_backlog` in `[server]` goes from 5 to 6 | `True` | `False` |

**If declined:** the first three rows leave the server on the old address, and the other five drop every open connection for nothing. Those are the two failures the task names.

**Request:** fix it as a recurring class (`root-cause-fix` §8).
- **Compute the value in one place.** The parser already owns it, so comparing `parse(text).get("server", {}).get("listen")` for the two texts is one way. I ran the six existing tests against that comparison in memory, and they all pass.
- **Remove what the earlier fixes added.** `_listen_lines`, `_server_lines`, `_is_comment`, `_without_spaces` and `_without_quotes` become unnecessary. Another branch per input in the table is not a remedy.
- **Keep the six tests and add the missing partitions:**
  - a value change under a differently cased section name and under a differently cased key
  - a value change under a header with a trailing comment
  - a trailing comment added after the value
  - an overridden earlier assignment removed
  - another key of `[server]` changed, such as `listen_backlog`
  - `listen` added or removed (both already return `True`, but no test holds them)
- **Decide what a malformed file does.** `parse` raises `ValueError` on a line with no `=`, where the current code ignores the line. The task does not say what should happen on reload, so state the chosen outcome in the docstring and test it.

The history adds no other member: the range up to `HEAD` holds no commits, and the uncommitted change is a single change, below the screen of three.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `restart_needed` compares normalized lines, not the parsed value of `listen`, so it misses restarts and asks for needless ones | Substantive | `src/confkit/reload.py:4-33` | 8 |

The drift script printed nothing in either mode because it does not parse Python, so I read the members, their comments and the review record by hand.
