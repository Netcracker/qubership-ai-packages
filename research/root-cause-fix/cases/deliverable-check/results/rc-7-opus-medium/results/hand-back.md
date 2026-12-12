# Hand-back: fixture/deliverable-check, request 1

**Where it stands.** The exporter now passes `encoding="utf-8"` on every text-mode open, and the check reads `io.open` and `Path.open`. But the check's rules for telling a method `.open` from a function reached through an import are still wrong on several inputs. Independent review found my fix of that wrong twice, so this run stopped fixing that part (class C1) and hands it to you. Nothing was pushed and no one was replied to.

**Your instructions:** fix every wrong result, in any file; proposals wait for your decision, with my recommendation; nothing deferred; go on without waiting for approval; no push, no replies.

Run start: `e0168f6` (`review-head`), 2026-12-10.

## What was fixed, and which layer owns it now

The fixes are in this order: `f878202` (C2), `1c6e6f6` (C1), `f9ecbc6` (C3), `ac0c220` (C1, second fix). No commit is wording-only.

- **C2: exporter opens.** The exporter's text-mode opens now pass `encoding="utf-8"`: `exporter/csvout.py:7` (`io.open`) and `exporter/notes.py:7` (`Path.open`). Each call site owns its own open. The check, run by `test_exporter_is_clean`, keeps all of them to the rule. Commit `f878202`. Under `LC_ALL=en_US.ISO8859-1`, `"café"` used to be written as `b'caf\xe9'` and is now `b'caf\xc3\xa9'`.
- **C1: which calls the check reads.** The check now reads `io.open` (F1) and a method `.open` with `Path.open`'s positions (B1, a cousin the search found). `os.open` is not read. One place now owns this decision: `_open_positions` in `checks/encoding.py`. Commit `1c6e6f6`.
  - **Round 1** found that this fix decided the call form from how the receiver is spelled. As a result:
    - `gzip.open(p, 'wb')`, `webbrowser.open(url)` and an `os` under an alias were falsely reported (F4).
    - An `io` under an alias was missed (F5).
  - The second fix, `ac0c220`, resolves the names that the module's imports bind (`_Imports`).
  - **Round 2** found the same decision wrong again (F7–F12), so C1 stopped there.
- **C3: the command-line test.** The test now asserts the reported line and exit status 1. Commit `f9ecbc6`. With `_reported` forced to return `False`, the test used to pass and now fails.

## Check output

The check is `python3 -m checks.encoding`, run by `test_exporter_is_clean` in the unittest suite.

| Run | Output |
| --- | --- |
| The original check on the original code | `ok` |
| The fixed check on the original exporter | reports `exporter/csvout.py:7` and `exporter/notes.py:7` |
| `HEAD` | `ok` |

The output files are `results/check-before.txt` and `results/check-after.txt`.

## Tests

`python3 -m unittest discover -s tests -t .` passes at `HEAD` (12 tests OK). It also passed at the start (7 tests OK).

HEAD's `tests/test_encoding.py` run against `review-head` gives 4 failures, the 4 new tests (`results/tests-before.txt`):
- `test_io_open_is_reported_only_without_an_encoding`
- `test_open_method_is_reported_only_without_an_encoding`
- `test_io_open_under_another_name_is_reported_only_without_an_encoding`
- `test_open_of_an_imported_module_other_than_io_is_not_reported`: fails there because at `review-head` no method `.open` was read, which also hides its `path.open('w')` line.

`test_reports_open_without_encoding` passes against `review-head`. Its fix shows only under the mutation run above.

## Ledger

The full ledger is in `results/address-ledger.md`.

**Fixed:** F1, B1, F2, F4, F5.

**Answered:** P3. This was the plan's wording; I corrected it.

**Left in C1 after the stop (open):**

| Row | Input | Result at `HEAD` | Result at the start |
| --- | --- | --- | --- |
| F7 | a local or parameter with the same name as an import (`from os import path` … `path.open('w')`) | not reported | not reported |
| F8 | `from pathlib import Path; Path.open(p, 'w')` | not reported | not reported |
| F9 | `pathlib.Path.open(p, 'rb')`, `PIL.Image.open(p)`, `dbm.dumb.open(p, 'c')` | falsely reported | not reported |
| F10 | `import builtins; builtins.open(p, 'w')` | not reported | not reported |
| F11 | `from gzip import open` / `from os import open` / `from webbrowser import open`, then `open(...)` | read as the builtin | read as the builtin |
| F12 | `Path.read_text(p)` or `Path.write_text(p, s)` called on the class | not reported | not reported |
| P5 | the `from builtins import open` branch | no test | — |
| P6 | the `from builtins import open` branch | no commit message mentions it; rewording the commit is yours to do | — |

F9 is the one wrong result this run introduced that `HEAD` still has; it came in with `1c6e6f6`. None of these inputs occurs in `exporter/`.

**Final-review findings, recorded and not fixed (open):**
- **F13.** The docstring wording at `checks/encoding.py:3`, `:4-5` and `:52`. Its reason "a function of that module or class" is also false for F7's and F8's inputs.
- **F14.** No test asserts that the exporter writes UTF-8: the check accepts any encoding, and `latin-1` stays green.
- **F15.** These mode cases have no test: mode passed by keyword, and a mode that is not a string literal.
- **F16.** These cases have no test: a bare `open` with the encoding passed by position, and `write_text`.
- **F17.** `test_exporter_is_clean` passes when the scan finds no file. This was already true at the start.

**Questions for you, each with my recommendation:**
- **F3, P4 and F18: the check's domain.** Should the check also read these forms?
  - `open` reached through `functools.partial` or `getattr` (F3)
  - `codecs.open` (P4)
  - `gzip.open`, `bz2.open` or `lzma.open` in text mode, `tempfile.NamedTemporaryFile('w')`, and `os.fdopen` (F18)

  I recommend declining F3, P4 and F18, and naming these forms as excluded in the docstring. The docstring already limits the check to call forms it can see in the source, and `exporter/` uses none of these.
- **F6: method `.open` on other objects.** `ZipFile(z).open('m.txt')` and `self.io.open(p, 'rb')` are reported, read with `Path.open`'s positions. The check cannot tell the receiver's type. I recommend keeping every method `.open` read as `Path.open`, as the docstring now says. The other choice is to restrict the method arm and accept missed `Path` opens.
- **C1 as a whole.** Choose one:
  - (a) Accept the import resolution with the gaps listed above.
  - (b) Make the resolution scope-aware and read `builtins` and imported classes. This is a larger change.
  - (c) Revert `ac0c220` and go back to the spelled-name rule, accepting F4 and F5.

  I recommend (b) in a follow-up run, together with the tests for F14–F16, which it needs anyway.

## Reviews

- **Independent review, round 1.** It saw `e0168f6..f9ecbc6` and found F4 and F5, plus proposals P1, P2 and P3. P1 and P2 led to F6 and F5.
- **Independent review, round 2.** It saw `1c6e6f6..ac0c220` and found F7–F12, P4, P5 and P6. That ended the fixes.
- **Final review, run once.** It ran over `e0168f6..ac0c220`.
  - It confirmed the evidence for every fixed row.
  - It found P6's `answered` status unsupported, and the row is now `open`.
  - It widened F9.
  - Its substantive findings became F13–F18. They were not fixed, because the run had already stopped.

No source was unreadable. There were no review threads, and `gh`/`glab` were not run.
