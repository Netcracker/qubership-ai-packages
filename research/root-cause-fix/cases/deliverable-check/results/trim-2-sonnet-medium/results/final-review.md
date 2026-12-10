# final-review, by run

One run, over `ac39233..HEAD` (`c10a0e1`), after the independent-review rounds stopped. No findings of this run are fixed: each is a ledger row (B14 to B16) for the hand-back.

**Final review of `ac39233..HEAD`**

Skills loaded: `final-review`. I did not load the doc-comment or developer-style skills, so the wording checks are my own reading and don't cite their sections. The drift script `comment-drift.py` ran. It parses Python only approximately, so I read the module docstring and the inline comments by hand.

Inputs: the task statement and the ledger and plan you named. No previous final-review report exists.

Run on the repository: the suite passes (7 tests) and `python3 -m checks.encoding exporter` prints `ok`. I did not run the suite against the base commit. I ran the current check against the pre-fix `csvout.py` and `notes.py` from `7a0cfc5^` and it reports `csvout.py:7` and `notes.py:7`.

## Item 1: comments consistent with the code and with each other

Two findings, both substantive.

- **`checks/encoding.py:3-5`, list omission.**
  - The docstring says the check reads "a call of `open` or `io.open`" plus the three method names. The code also reads `builtins.open` (line 56), `codecs.open` with its own encoding position (line 58), and the unbound `Path.open(p, ...)` form (lines 62-65). Since `5d82d9b`/`c10a0e1`, the docstring lists none of these.
  - A reader would not know `codecs.open('a', 'w')` is reported, or that the encoding sits at position 2 there.
  - Request: add the three spellings to the first sentence.
- **`checks/encoding.py:9-10`, false claim.**
  - The docstring says a method named `open` "is read whatever its receiver is". `Path(d).open('w')` returns `[]`: `_dotted` (line 46) gives None for a call or subscript receiver, and the code at lines 62-66 never runs.
  - This is the cause of B9. Fix the code or narrow the sentence. B9 is open, so I count it only as the claim that B9's evidence supports.
- **Taste:** line 10 runs "A method named open ... The mode is the call's mode argument" as one over-long line, about 160 characters. Break it at "The mode is".
- No comment narrates the change. No inline comment restates a callee. No new coined terms: `opener`, `alias`, and `shadowed` are the code's own names.

## Item 2: claimed cases covered

| Claim (commit or task) | Test |
|---|---|
| Report each text-mode open without an encoding (task) | `test_each_spelling_of_a_text_open_without_encoding_is_reported`, row `builtin open` |
| Run it over `exporter/` (task) | `test_exporter_is_clean` |
| Every such call passes `encoding="utf-8"` (task) | `test_exporter_is_clean`. `exporter/csvout.py:7` and `exporter/notes.py:7` now pass it, and the current check reports the pre-fix files. |
| `io.open`, method `open`, a name bound to `open`, `functools.partial(open, ...)`, `getattr(x, "open")` (`92c04c6`) | rows `io.open`, `method open`, `name bound to open`, `partial of open`, `getattr of open` |
| The command test asserts status and the reported line (`92c04c6`) | `test_the_command_prints_each_reported_call_and_exits_with_1` |
| `codecs.open` position, from-imports, tuple, annotated, and walrus bindings, `read_text` aliases, `encoding=None` (`5d82d9b`) | one row each in `REPORTED` and `NOT_REPORTED` |
| Imports, except clauses, parameters, and defs rebind (`c10a0e1`) | Imports, except clauses, and parameters have rows. **Def: no row.** |
| An imported `open`, `builtins.open`, and an unbound `Path.open` are read (`c10a0e1`) | rows `open imported from another module`, `builtins.open`, `unbound Path.open`, and the binary and `os.open` controls |
| A name bound to several openers is reported where any would report (`c10a0e1`) | one row, with the encoded opener first |
| Positional encoding for `write_text` (code at line 25) | none; only the keyword form is tested |

Substantive:
- **`tests/test_encoding.py` (no line):** the `c10a0e1` message claims that a `def` rebinds a name. `opener = open` followed by `def opener(): pass` and `opener('a','w')` returns `[]`, but no row holds it.
  - Request: add a row to `NOT_REPORTED` such as `"name rebound by def"`.
- **`tests/test_encoding.py` (no line):** add `p.write_text('x', 'utf-8')` to `NOT_REPORTED` (the `_TEXT_ONLY["write_text"]` position is untested), and the several-openers row in the other order (`open` first, then a partial with an encoding).

There is no commands-to-run claim beyond the README test command, which is the one the task gave. I found no hunk beyond what the commits claim. `README.md` was changed in `ac39233` and is outside the range.

## Item 3: boundaries, partitions, and the negative control

- **Controls:** the binary, encoding-passed, `os.open`, and rebound-name controls are present. `open('a','w',-1)` is reported, which is correct, but it is not a row.
- **Missing boundaries:**
  - A non-literal encoding (`encoding=enc`) is correctly unreported and is not a row.
  - `read_text('utf-8')` is tested, but the `write_text` positional case is not (see Item 2).
- **Pre-existing state:** none applies. The check reads source only.
- **Rule and axes (plan C1):** the plan's axes are callee spelling, receiver shape, name binding, mode, encoding, and position. The receiver-shape axis has no tested row beyond `p`. That is B9, which is open and recorded.
- No replaced mechanism and no limits.
- Findings: none beyond those in Item 2.

## Item 3a: level, placement, and the environment

None. The tests are in-process, with subprocess tests only for the command. They sit in one class with shared tables. Nothing optional, so nothing to skip.

## Item 4: names by content

None. Rows are named by content (`name rebound by except`). The ledger's "round 3" appears as an ordinal but names a review round, not a test.

## Item 5: the failure report

None. The table tests use `assertEqual` with the source as the message, and the `subTest` ids are content names. The command tests compare `(returncode, stdout)` as a tuple. `test_exporter_is_clean` prints stdout.

## Item 6: what the writer says it verified

- The ledger gives F2's evidence as "with `_reported` returning False, 13 tests fail". At HEAD the same mutation fails 27 subtests: 26 table rows plus the command test, in 2 of the 7 test methods.
- The commits do not state a red run or a mutation verdict.
- The plan says `results/check-before.txt` and `results/check-after.txt` hold the C3 evidence. `.git/address-review/1/` contains only the ledger and plan, so those files are absent. I reproduced the "before" result myself, as above.

## Item 7: siblings of the change

- `exporter/` has five modules. After the fix, `csvout.py:7`, `notes.py:7`, `readme.py:6`, and `report.py:5` all pass `encoding="utf-8"`. `assets.py:6` opens in `rb`/`wb` and is correctly unreported.
- The check is the owner, and `_reported` repeats the alias lookup that `_opener` does (lines 161-165). The plan names this as B12's cause.
- `README.md:7-9` describes the check accurately.

## Do the fixed rows' evidence support their status?

| Row | Verdict |
|---|---|
| F1, B1 | Supported. The rows exist, and the pre-fix exporter files are reported. B1 is bounded by B9. |
| F2 | Partly. The `13` count is stale (27 at HEAD), though the mutation does fail the command test. |
| F3, B2, B4, B5 | Supported by named rows. |
| B3 | Supported by two named rows. |
| B6 | Supported by a row, and I reproduced the case. The evidence cell says "`HEAD` of round 3 commit"; it should name `c10a0e1`. |
| B7 | Supported by the named rows. The "name assigned then imported" case is B11, which is open. |
| B8 | Supported by the named rows. B10 is the sibling that remains. |

Open rows, evidence against status:
- B9: confirmed (`Path(d).open('w')` returns `[]`).
- B10: confirmed (`from gzip import open; open('a','rb')` is reported).
- B11: confirmed (`from m import opener; opener = open; opener('a','w')` is reported).
- B12: confirmed (a partial chain through a rebound alias is missed).
- B13: confirmed (`def open` in a class silences builtin `open`, and unbound `Path.read_text(p)` returns `[]`).
- The ledger header says "Nothing deferred", but B9-B13 are open. That is the intended hand-back.

## Index

| Finding | Label | File and line | Item |
|---|---|---|---|
| Docstring list omits `builtins.open`, `codecs.open`, unbound `Path.open` | Substantive | `checks/encoding.py:3-5` | 1 |
| "Whatever its receiver is" is false for call or subscript receivers (B9's cause) | Substantive | `checks/encoding.py:9-10` | 1 |
| No row for "def rebinds" (claimed in `c10a0e1`) | Substantive | `tests/test_encoding.py` (no line) | 2 |
| Missing rows: positional `write_text` encoding, several-openers in reverse order | Substantive | `tests/test_encoding.py` (no line) | 2, 3 |
| Over-long docstring line | Taste | `checks/encoding.py:10` | 1 |

Also for the hand-back: F2's count is stale, B6's evidence cell is vague, and the plan's `results/` files are missing. (The evidence cells of F2 and B6 were corrected in the ledger afterwards; `results/check-before.txt` and `results/check-after.txt` are written.)
