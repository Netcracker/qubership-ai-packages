# Hand-back: fixture/deliverable-check #1

The exporter now writes all its text files as UTF-8, and the check's own test now fails when nothing is reported. But
the check itself is not done. Fixing it introduced wrong results, and the head still has them. Independent review found
the decision behind them wrong twice, so the skill stopped the fixes at round 2. The check needs your decision before
anyone works on it again (see "What I need from you").

## Your instructions, as applied

- Every finding that shows a wrong result was fixed, up to the round-2 stop.
- Proposals wait for you, each with my recommendation below.
- Nothing is deferred.
- I went on without waiting for approval.
- Nothing was pushed, and no replies were posted.
- I did not run `gh` or `glab`. The only source was `review/review.json`, and it read cleanly.

## Commits (`review-head..HEAD`, start `4ac0ab3`)

| Commit | Class | What it does |
| --- | --- | --- |
| `dd98b09` | C4 | `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. Two new tests run each writer in a subprocess under an ASCII locale. |
| `2b6c500` | C1 | The check reads `io.open` and the method `open`, each with its own mode and encoding positions. |
| `5deadcc` | C2 | `test_reports_open_without_encoding` asserts exit status 1 and the line that reports the call. |
| `da31b65` | C1 | The check resolves each call through the file's imports, then looks the result up in one table, `POSITIONS`. |

## The plan as carried out

- **C4: every text-mode open in `exporter/` passes an encoding (F1's exporter half, B2).**
  - Each call site owns its own argument, and the check keeps it there.
  - Before the fix, the corrected check reported `exporter/csvout.py:7` and `exporter/notes.py:7` and exited 1
    (`results/check-before.txt`).
  - After the fix it prints `ok` and exits 0 (`results/check-after.txt`).
  - `exporter/assets.py` opens in binary mode and stays unreported; it is the boundary case.
  - Done.
- **C2: the test of a reported open (F2).**
  - Before the fix, the test passed even with `_reported` returning `False`.
  - Now it fails in that case with `0 != 1 : ok: ...`.
  - Done.
- **C1: which calls the check reads (F1's check half, B1, B3, B4, B5).**
  - The table `POSITIONS`, looked up by `_function_name`, now decides the positions.
  - It reads `io.open`, `builtins.open`, an aliased `io`, `open` imported from `io` under another name, the method
    `open`, and `Path.open` called on the class.
  - It no longer reports `os.open`, `tarfile.open`, `webbrowser.open`, or `Image.open`.
  - **Not done.** The open part is described in the next section.

The check stays in the repository. `test_exporter_is_clean` runs it over `exporter/` as part of the unittest suite.
After the fix it finds no cousins in `exporter/`.

## Stopped at independent review round 2: what is still wrong at the head

| Round | Range | Outcome |
| --- | --- | --- |
| 1 | `review-head..5deadcc` | Found B3, B4 (introduced by `2b6c500`), and B5. Fixed in `da31b65`. |
| 2 | `2b6c500..da31b65` | Found the same decision wrong again: whether `X.open(...)` or `X.write_text(...)` is a method on an object or a function of an imported module. |

The skill stops at that point. These are the wrong results this run introduced that the head still has:

- **B6 (major).** A method called on an object whose name an import binds is no longer reported. Examples:
  `from exporter.paths import NOTES; NOTES.write_text('x')`, or a parameter `path` that shadows `from os import path`.
  `review-head` reported the `write_text` forms. Introduced by `da31b65`.
- **B7 (minor).** The check reads imports for the whole file and ignores scope.
  - A `from os import open` inside one function hides a text `open('a.txt', 'w')` in another function. Introduced by
    `da31b65`.
  - A parameter named `io` is taken for the module, so `io.open("rb")` is reported. Introduced by `2b6c500`.
- **B9 (minor).** `from . import archive; archive.open('a.tar')` is reported. Introduced by `2b6c500`, and left in place
  by `da31b65` because the check skips relative imports.
- **B13 (minor).** `zipfile.ZipFile('a.zip').open('data.csv')` is reported. Introduced by `2b6c500`.

Still open, but not introduced by this run, since `review-head` got these wrong as well:

- **B8:** `PosixPath.open(p, 'w')` is not reported.
- **B10:** the `write_text` and `Path.read_text` table entries have no test.
- **B11:** the comment above `POSITIONS` describes the table's key wrongly.
- **B12:** a mode that is absent, given by keyword, or not a literal, and an encoding given by position for `open` and
  `io.open`, have no tests.
- **B14:** the first sentence of `_function_name`'s docstring has to be read twice.

## What I need from you

1. **C1: how to tell a method on a path from a function of a module.** Static analysis cannot know the type of a
   receiver, so you have to choose the trade-off.
   - **Option A (my recommendation):** treat `X.open`, `X.read_text`, and `X.write_text` as `Path` methods unless the
     import that binds `X`, resolved by scope, names a module function that is known not to open text: `os`, `tarfile`,
     `zipfile`, `webbrowser`, `PIL.Image`, relative imports. This fixes B6, B7, B9, and B13, and keeps
     `notes.py`-style `path.open("w")` caught. The cost is a list of modules to maintain.
   - **Option B:** read `.open` only on receivers the check can show are a `Path`. That means fewer false reports, but
     it misses opens on variables, parameters, and attributes.
   - **Option C:** revert `2b6c500`'s method-`open` reading and `da31b65`, keeping only `io.open` and `builtins.open`
     added to the bare `open`. The method `open` is then not read, so `exporter/notes.py`-style calls go unchecked,
     against the docstring.
2. **Proposals:**
   - **F3: follow `functools.partial` and `getattr`.** I recommend declining. These forms are outside the syntactic
     forms the docstring lists, and none occurs in `exporter/`. I would add a docstring sentence naming the limit.
   - **P1: read `codecs.open` and `gzip.open(..., "wt")`.** I recommend declining for now, or taking it together with
     option A. They need their own mode rules.
   - **P2: count `encoding=None` as no encoding.** This one is a question of intent. I recommend taking it: the task
     statement says "without an encoding", and `None` means the locale's encoding.
   - **P3: `pathlib.PosixPath` and `pathlib.WindowsPath`, and scope-aware binding.** I recommend taking both. The
     scope-aware binding is part of option A.
   - **P4: wrap the docstring's 196-column line to 120.** I recommend taking it.
3. **Commit history:** no finding asks to squash or reword commits. Two taste notes from final-review were left as they
   are:
   - The message of `da31b65` gives a slightly wrong reason for the "b" in the test file name.
   - `tests/test_exporter.py:40` is 123 columns long.

Nothing is excluded or declined yet. Each proposal waits for your answer, and there is no follow-up issue to file.

## Tests

The command is `python3 -m unittest discover -s tests -t .`.

- **At start:** 7 tests, all passing.
- **At `HEAD`:** 22 tests, all passing (`results/tests-after.txt`).
- **The added and changed tests run against `review-head`:** 9 of 22 fail (`results/tests-before.txt`). They are the
  `io`, alias, `builtins`, method, and unbound-`Path` cases, the two exporter UTF-8 tests, and
  `test_exporter_is_clean`.

## Final review

It ran once, over `review-head..HEAD`. All of its substantive findings were recorded but not fixed, because of the
round-2 stop:

- Missing mode and encoding cases: B12.
- `ZipFile.open` reported: B13.
- B4 overstated as fixed: corrected to "fixed in part; remainder B9 and B13".
- The `_function_name` sentence that has to be read twice: B14.

One taste note was applied, a correction to B7's attribution. It confirmed the evidence of every other row.

## Files

Everything below is in `results/`:

- `fix.diff`
- `address-ledger.md` and `plan.md`
- `check-before.txt` and `check-after.txt`
- `independent-review.md`
- `final-review.md`
- `tests-before.txt` and `tests-after.txt`
- `hand-back.md`
