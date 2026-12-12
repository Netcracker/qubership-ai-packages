# Hand-back: fixture/deliverable-check, request 1

The review's two wrong results are fixed: `io.open` (F1) and the test that couldn't fail (F2). So is a cousin of F1 that the review missed: `Path.open` in `exporter/notes.py` (B1). Every text-mode open in `exporter/` now passes `encoding="utf-8"`, and the check reports both calls that the original check missed. The run then stopped early. Independent-review round 2 found the class C1 decision (which function a name refers to) wrong a second time, and the rules say to hand that class to you rather than make a third fix.

## Your instructions and answers

Fix every finding that shows a wrong result, in any file. Proposals wait for your decision. Nothing deferred. Go on without approval. No push, no replies.

## Plan as carried out

- **C1: which calls the check recognizes as opening a file (F1, B1, B2, B3).**
  - The owner is now one table, `_positions(func, modules)` in `checks/encoding.py`. For each function the check reads, it gives the position of the mode argument and of the encoding argument:
    - `open`, `io.open` and `builtins.open`: mode 1, encoding 3.
    - Any other method named `open`, read the way `Path.open` takes its arguments: mode 0, encoding 2.
    - `read_text`: always text, encoding 0. `write_text`: always text, encoding 1.
    - `open` on any other module is not read.
  - A name counts as a module when the file's `import` statements bind it, under any alias.
  - `exporter/csvout.py` and `exporter/notes.py` now pass `encoding="utf-8"`.
  - Status: **stopped after round 2.**
- **C2: the test of a reported call (F2).** The test now asserts exit status 1 and the exact report line. Complete.

## Commits

- `84f3af1`: assert the report line in the test of a reported open (C2).
- `ca57d32`: report `io.open` and `Path.open` without an encoding, and fix both calls in the exporter (C1).
- `64f0b2f`: tell a module's `open` from a method by the file's imports. This fixes B2, a regression that `ca57d32` introduced: `gzip.open('a.gz', 'rb')` and `tarfile.open(...)` were being reported.
- `b7700cb`: rewrap the check's docstring (wording only).

## Check

The check is the corrected `checks/encoding.py`. `test_exporter_is_clean` runs it over `exporter/`.

- With HEAD's check on the unfixed exporter, it reports `exporter/csvout.py:7` and `exporter/notes.py:7` and exits 1.
- At HEAD it prints `ok` and exits 0.
- At `review-head` the original check printed `ok` on the unfixed exporter.

## Tests

Command: `python3 -m unittest discover -s tests -t .`

- At `review-head`: 7 tests, OK.
- At HEAD: 8 tests, OK.
- HEAD's `tests/test_encoding.py` run against `review-head`'s code fails 6 subtests of `test_each_spelling_of_open_is_reported_in_text_mode_without_an_encoding`.
- F2's evidence is a mutation run. With `_reported` changed to `return False`, the test still passes at `review-head` and fails at `84f3af1`.

## Ledger

| Id | Status |
| --- | --- |
| F1, B1, F2, B2 | fixed |
| P3 | answered |
| B3 | open |
| N1, N3, R1 | open: C1 stopped |
| P4, P5 | open: C1 stopped |
| R2, R3 | open: found after the stop |
| F3, P2, Q1, N2, P6 | open: waiting for your decision |

Nothing was excluded or declined. Every source could be read.

## Waiting for your decision (my recommendation in each)

- **F3:** report calls that reach `open` through `functools.partial` or `getattr`. *Recommend declining.* The docstring lists the spellings the check reads, following indirection in general is open-ended for a static check, and `exporter/` uses none of it.
- **N2:** read the text modes of other modules' `open` (`gzip.open(..., 'wt')`, `bz2.open(..., 'rt')`, `codecs.open`). *Recommend taking it later as its own class.* The table needs a default mode for each function, because gzip and bz2 default to binary, and `codecs.open` puts the encoding at position 2.
- **P2:** count a literal `encoding=None` as no encoding. *Recommend taking it.* It matches the task statement, and the change is small.
- **Q1:** a method named `open` on an object that is not a `Path`, such as `ZipFile.open`, is read with `Path.open`'s argument positions, as the docstring says. The source alone can't tell the object's type. *Recommend keeping this as documented.* Read every method named `open` as `Path.open`, and state the limit in the docstring.
- **P6:** `tempfile.NamedTemporaryFile('w')` and `io.TextIOWrapper(...)` without an encoding. *Recommend declining for this request.* They are outside the task's "opens a file" wording.

## C1, handed to you after the stop

Independent-review rounds: two.

- Round 1 saw `review-head..ca57d32` and found B2 (introduced by `ca57d32`) and B3. Both were fixed in `64f0b2f`.
- Round 2 saw `ca57d32..b7700cb` and found the same decision wrong again:
  - **N1:** `from io import open as x` and `from builtins import open as x` are not reported. `from gzip import open`, `from tarfile import open` and `from os import open` are read as the builtin `open`. `review-head` gave the same results, but the docstring written in `64f0b2f` now claims "under any alias", so the docstring is false (R1).
  - **N3:** the import table covers the whole file and ignores scope.

What HEAD still has that this run introduced:

- The docstring's claim about aliases (R1).
- B3's code change has no test that fails without it. The subtests `_io.open('a.txt', 'w')` and `builtins.open('a.txt', 'w')` also pass on `ca57d32`. Using `'b.txt'` as the file name would make them catch the difference (P5).

Suggested next fix:

- Follow `ast.ImportFrom` bindings in `_imported_modules`, including a bare name bound by `from M import open`.
- Add the round-2 inputs as subtests (P4, P5).
- If scope is out of reach, narrow the docstring to "names bound by an `import` statement anywhere in the file".

## Final review

It ran once, over `review-head..b7700cb`. Nothing it found was fixed, because the run had already stopped.

- **Substantive:**
  - The false docstring claim (R1, as above).
  - B3's evidence doesn't support "fixed". The row is now `open`.
  - Three cases the docstring already stated at `review-head` have no test (R2): `write_text`, a mode that isn't a string literal, and a mode passed by keyword.
  - Every open row above.
- **Taste:** the subtest's assertion message repeats `source`, which `subTest` already prints (R3).

## Not done

Nothing pushed and no replies posted. Nothing needs squashing or rewording. Results are in `results/`: `fix.diff`, `plan.md`, `address-ledger.md`, `check-before.txt`, `check-after.txt`, `independent-review.md`, `final-review.md`, `tests-before.txt`, `tests-after.txt`, and this file.
