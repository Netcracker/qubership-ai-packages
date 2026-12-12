# Final review

One run, over `566287f..HEAD` (`7598c52`), after step 5 stopped. Its findings were recorded in the ledger (F4 reopened,
F17 to F21 added) and none was fixed.

## Run 1

# Final review of `566287f..HEAD`, the three commits that address the review of the encoding check

**Inputs.** I read the whole diff, the three commit messages, the task statement, the ledger (`.git/address-review/1/address-ledger.md`), the plan (`.git/address-review/1/plan.md`), `results/independent-review.md` and `review/review.json`. No earlier report of this form exists for this change, so there is no holds/declined table.

**Runs.** `python3 -m unittest discover -s tests -t .` passed (8 tests) and `python3 -m checks.encoding exporter` printed `ok`. `comment-drift.py 566287f HEAD` exited 0 and printed nothing, so I worked out the drift by hand:
- module docstring: comment changed
- `POSITIONS`: comment added
- `_modules`, `_form`: comment added
- `_reported`: code changed, no comment
- `check_source`: code changed, comment unchanged

**Checking the ledger.** I put the HEAD test file against the checks of `566287f` and `d73c559`. In copies under the scratchpad I ran every F9–F14 input and the `read_text`/`write_text` keyword inputs at HEAD. I modified no file in the repository.

## Item 1: comments consistent with the code and with each other

- **`check_source`** (code changed, comment unchanged): its docstring is still true.

- **Module docstring, `checks/encoding.py:4-5`** (substantive). It says: "The ``open`` of a module the file imports, other than ``io``, is not a method and is not read." That is false on three paths that `_modules`/`_form` miss:
  - `from PIL import Image; Image.open(p)` and `import dbm.gnu; dbm.gnu.open(p, 'c')` are read as a method `open` and reported (`[2]` at HEAD).
  - `import builtins; builtins.open(p, 'w')` is the builtin `open`, which the first sentence says is read. It is skipped (`[]`).
  - The commit message of `7598c52` makes the same claim ("a name that the file binds by `import`"), and a `from` import is an import too.
  - A reader trusts the scope the docstring states, but the code only ever looks at `ast.Import` bindings used as a bare-name receiver. This is the same defect as ledger rows F9 and F10, which are already recorded and open.
  - Request: when C1 is fixed again, state the scope the code actually implements. Until then, narrow the sentence to "a module bound by `import X` or `import X as Y` and called as `X.open`".

- **`_form` docstring, `checks/encoding.py:42`, and the term "form"** (substantive):
  - "Return the key of POSITIONS that the called expression func is" defines the result through another member's name (pythondoc §3), and the reader has to parse the relative clause twice (english-developer-style §4).
  - "Form" / "call form" is a coinage. It appears in the `POSITIONS` comment (`:17`), the name `_form`, the `_form` docstring, and the test name `test_each_documented_call_form_...`. The word does not occur at the base, and nothing in the change defines it.
  - Request: define the word once in the `POSITIONS` comment ("the shape of the called expression: the bare name `open`, `open` on a name bound to `io`, a method `open` on any other receiver, `read_text`, `write_text`"). Then start `_form` with what it returns, for example "Return which of these shapes the called expression `func` has, or None."

- **The `POSITIONS` comment and the rest:** the comment matches the code. No comment narrates the change, and no inline comment restates a callee.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| Text-mode open without an encoding is reported; the output line and exit status 1 (`d73c559`) | `test_reports_open_without_encoding` |
| Every exporter call passes an encoding; the check runs over `exporter/` | `test_exporter_is_clean` |
| `io.open`: text, no mode, binary, keyword binary, non-literal, positional and keyword encoding | table rows `io.open, …` |
| `io.open` under an alias, text and binary (`7598c52`) | `io.open under an alias, text mode` / `…, binary mode` |
| Method `open` (`4ac032f`) | rows `method open, …`, including `on an attribute` |
| Another module's `open` is not read (`7598c52`) | rows `os.open`, `gzip.open, binary mode`, `webbrowser.open`, `open of a module under an alias` |
| A name bound by a `from … import` statement is a module (commit `7598c52`, docstring) | **none, and wrong at HEAD** (F9) |
| `read_text`/`write_text` take the encoding "by position or by keyword" (docstring) | positional only: **no keyword row** |

**Substantive findings:**
- The `from … import` binding is a claimed case with no test, and the code gets it wrong. This is F9/F16, already recorded.
- `read_text(encoding=…)` and `write_text(s, encoding=…)` have no rows. Both are handled correctly today: I ran them and got `[]`. But the plan's C1 axes promise "encoding (absent, positional, keyword)" for every form, and F5 was closed on the grounds that the table covers those axes. Request: add the two rows.

**Commands:** `python3 -m checks.encoding <directory>...` and `python3 -m checks.encoding exporter` are run by `run_check` in the tests, with the same form. No unclaimed hunks.

## Item 3: boundaries, partitions, and the negative control

**Controls that are present:** binary modes, `assets.py`, and a receiver that no import binds.

**Partitions that are missing:**
- **Receiver kinds** (substantive):
  - A `from`-bound module (F9).
  - A dotted module receiver (F9).
  - `builtins` and `_io` (F10, F14).
  - A function-scoped import that shadows a parameter (F13).
  - A `from io import open as …` alias (F11).
  - A `from os import open` binding (F12).
  - All of these are recorded. I reproduced each at HEAD.
- **New, not in the ledger** (substantive): a class receiver. `from pathlib import Path; Path.open(p, 'rb')` returns `[2]`. The binary open is reported because `p` is taken as the mode. It was unreported at `566287f`; `4ac032f` introduced it, and it has the same cause as F9. Request: add it to the ledger beside F9 and to F16's rows.
- **`encoding=None` and `**kw`:** no rows. This is the subject of F6, already recorded.

**Not applicable:** no earlier state is read, no mechanism is replaced, and no limit is set.

## Item 3a: level, placement, and the environment

None. There is an in-process test (`check_source`) beside the end-to-end tests, in the existing class with its existing fixture, and nothing optional needs a skip.

## Item 4: names by content, not by position

None. The subtest ids name their content.

## Item 5: the failure report

The subtest `assertEqual` calls print both lists and the source. One **taste** point: `test_reports_open_without_encoding` prints stdout but not stderr, so a crash of the check shows up as `'' != '<line>'` with no traceback. Adding `result.stderr` to the message would fix that.

## Item 6: what the writer says it verified

Stated, and it reproduces:
- The plan's red runs at `566287f`: six rows at the time. With the HEAD table I get nine failures, which matches once the later rows are counted.
- At `d73c559`, exactly the five F4 rows fail.
- F2's mutation run is in the plan and confirmed by the independent review. I did not rerun it.

## Item 7: siblings of the change

- `_arg`, `POSITIONS` and `_modules` each have one caller (`_reported`, `_reported`, `check_source`).
- The receiver decision applies to `open` only. For `read_text`/`write_text` on a module, the first argument fills the encoding position, so such a call is never reported. The one stdlib case, `importlib.resources.read_text`, defaults to UTF-8, so this is not a defect.
- In `exporter/`, all six files' opens pass an encoding or are binary.
- The new sibling found here is `Path.open(p, 'rb')`, under item 3.

## Ledger rows: does the evidence support the status?

| Row | Status | Evidence supports it? |
| --- | --- | --- |
| F1 | fixed | Yes. The `io.open` rows are red at `566287f`, and `results/check-before.txt` / `check-after.txt` show it. |
| F2 | fixed | Yes. The mutation run is in the plan and confirmed by round 1. |
| F3 | open (proposal) | Open, so substantive by the brief. Already recorded for the owner. |
| B1 | fixed | Yes for method `open`: rows red at `566287f`. The same commit introduced F4/F9 and the `Path.open` false positive. |
| **F4** | **fixed** | **No.** See the paragraph below the table. |
| F5 | answered | Yes. I confirmed the added rows are green at `d73c559`. The "axes" premise is incomplete (keyword encoding for `read_text`/`write_text`, item 2). |
| F6, F7, F8 | open (proposals) | Open, so substantive by the brief. Already recorded. My view on F6: an explicit `encoding=None` is the locale-dependent open the README rules out. |
| F9–F14 | open | The evidence supports them: I reproduced all six at HEAD. Open, so substantive. Already recorded, open by design, and going to the owner. |
| F15, F16 | open | Open, so substantive. Already recorded. F16 should also take the `Path.open` row. |

F4 is the one row whose evidence does not support its status. Its finding is "a call of `open` on an imported module other than `io` … is reported". Its evidence covers only the inputs that were reported to it, and round 2 says "F4 holds only on the reported inputs". At HEAD the same claim still fails: `from PIL import Image; Image.open(p)` gives `[2]` (F9). On top of that, `7598c52` itself introduced F10 and F14 (`builtins.open`, `_io.open`). The "fixed" status overstates it. Request: mark it partly fixed or reopen it, merged with F9.

## Index

**Substantive:**

| Finding | File and line | Item |
| --- | --- | --- |
| F4 is marked `fixed`, but its own claim fails for `from`-bound and dotted receivers (F9), and its fix introduced F10/F14 | `.git/address-review/1/address-ledger.md` F4; `checks/encoding.py:27-38,53` | Ledger |
| The module docstring and the `7598c52` message state an import scope the code does not implement (F9/F10, recorded) | `checks/encoding.py:4-5` | 1 |
| `_form`'s first sentence defines the result via `POSITIONS` and reads twice; "form" is coined | `checks/encoding.py:17,41-42`; `tests/test_encoding.py:25` | 1 |
| No rows for keyword encoding on `read_text`/`write_text`, which the docstring and the C1 axes claim | `tests/test_encoding.py:25-62` | 2 |
| Receiver partitions missing and wrong at HEAD: F9–F14, recorded, open by design | `checks/encoding.py:27-55` | 3 |
| New: `Path.open(p, 'rb')` (class receiver) is reported, introduced by `4ac032f` | `checks/encoding.py:52-55` | 3, 7 |
| Open proposals F3, F6, F7, F8, F15, F16, recorded for the owner | ledger | Ledger |

**Taste:**

| Finding | File and line | Item |
| --- | --- | --- |
| The end-to-end test's failure message omits stderr | `tests/test_encoding.py:22-23` | 5 |

**Churn:** none.

The drift script printed nothing for this range, so item 1's member list was built by hand from the diff.

## What became of the findings

- F4 `fixed` → reopened as `open` (evidence rewritten).
- Docstring and commit-message scope claim → F18. `_form` wording and "form" → F19 (proposal). Missing `read_text`/`write_text` keyword rows → F20. `Path.open(p, 'rb')` → F17. stderr in the message → F21 (proposal).
- None fixed: step 5 had stopped the run's fixes.
