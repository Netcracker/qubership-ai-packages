# Final review

## Run 1

Range: `5eef048..2bdd0a6`, after independent-review round 2 stopped the run. Findings as final-review gave them:

### Ledger rows: does the evidence support the status?

| Row | Status | Supported? | What I ran |
| --- | --- | --- | --- |
| F1 | fixed | Yes | The check at 5eef048, run over the exporter at 5eef048, prints `ok`. The check at b4ff63f and at HEAD reports `csvout.py:7` and `notes.py:7`. The HEAD test row [io.open in text mode] fails against the check at 5eef048. |
| F2 | fixed | Yes | With `_reported` patched to return `False` (on the checks at 5eef048 and b4ff63f), the old test passes and the new test from 75c66f8 fails. |
| F3 | **open** | Yes, it is open | Waiting on "the user's decision". At HEAD, `getattr(io,'open')(...)` gives `[]`. |
| B1 | fixed | Yes | The three method rows that expect a report (no mode, `'w'`, a mode that is not a literal) fail at 5eef048. The other three method rows are controls that expect `[]`. |
| B2 | fixed | Yes | The check at b4ff63f reports `notes.py:7` on the exporter at 5eef048 and prints `ok` on the exporter at 640fba5. |
| B3 | fixed | Yes | [open of a module imported from a package] and [open of a dotted import] fail against the check at 75c66f8. |
| B4 | **open** | Yes, it is open | Waiting on a "question for the user: which domain holds". `zipfile.ZipFile('a.zip').open('data.csv')` gives `[]` at 5eef048 and `[2]` at HEAD, so the range introduced this false positive. |
| B5 | fixed | Yes, with a caveat | Both rows fail against the check at 75c66f8. But a mutant that walks into nested scopes (the cause the row states) still passes the suite, which is part of open row B13. |
| B6 | fixed | Yes | [io.open imported under another name], [builtins.open] and [open of a module imported with from] fail against the check at 75c66f8. |
| B7 | fixed | Yes | `OPEN_FUNCTION = (0, 2)` and "built-in read with `OPEN_METHOD`" each fail exactly three rows. |
| B8 | **open** | Yes, it is open | Waiting on "run stopped after round 2; class put to the user". At HEAD the PIL try/except case gives `[5]` (5eef048 gave `[]`), `builtins` in a try gives `[5]`, and the io/codecs fallback gives `[]` (5eef048 gave `[5]`). These are regressions against review-head. |
| B9 | **open** | Yes, it is open | Same wait as B8. The `global io` case gives `[5]` at 75c66f8 and `[]` at HEAD. |
| B10 | **open** | Yes, it is open | Same wait as B8. An `open` call in a default gives `[2]` at 75c66f8 and `[]` at HEAD. |
| B11 | **open** | Yes, it is open | Waiting on "run stopped after round 2; put to the user". `encoding=None` gives `[]` at every commit. |
| B12 | **open** | Yes, it is open | Same wait as B8. `pathlib.Path.open(p,'w')` gives `[2]` at 75c66f8 and `[]` at HEAD. |
| B13 | **open** | Yes, it is open | Same wait as B8. Each of these mutants passes the whole suite: no class-scope skip, `global` ignored, no multi-binding collapse, walking into nested scopes, no except-handler name. |
| B14 | **open** | Yes, it is open | Same wait as B8. `from gzip import *` followed by `open('a.gz')` gives `[2]` at every commit. |
| B15 | **open** | Yes, it is open | Waiting on "the user's decision". An alias gives `[]`, `**kw` gives `[1]`, `os.fdopen` gives `[]`. |

### The form

Item 1, comments consistent with the code and with each other:
- **1a (substantive), `checks/encoding.py:5`.** "The built-in ``open`` is reached by any name the source binds to it" is false at HEAD. `opener = io.open` is missed (B15), and so is `open` imported in a try with a `codecs` fallback (B8). Request: list what the check resolves (imports and the unbound `open`) and say that an alias made by assignment, a try/except fallback and a star import are not resolved.
- **1b (substantive), `checks/encoding.py:7-8`.** "A method is an attribute of anything other than a name that an ``import`` binds in the call's scope". The double negative has to be parsed twice, and "in the call's scope" is wrong: `_resolve` walks outward through the enclosing scopes and skips class scopes.
- **1c (substantive), `checks/encoding.py:28` `LOCAL = object()`.** Described three ways (`_scope_bindings`, `_qualified_name`, the commit message of 2bdd0a6); no comment; in Python "local" means bound in a function scope, but `LOCAL` also covers module-level assignments and names nothing binds. Request: rename (for example `NOT_IMPORTED`) and define it once.
- **1d (substantive), `checks/encoding.py:32`.** The `_scope_bindings` docstring leaves out that names declared `global` or `nonlocal` get no entry and that a name bound both by an import and by another statement collapses to `LOCAL`.

Item 2, claimed cases covered: each case the commit messages claim has a test row. **2a (substantive), `checks/encoding.py:9-10`.** The docstring claims cases no test covers: `write_text` without and with an encoding (the `"write_text": 1 → 0` mutant passes), `read_text` with an encoding (`"read_text": 0 → 5` passes), the mode by keyword. All three were untested at 5eef048 too.

Item 3, boundaries and controls: each reported form has a binary or with-encoding control; the scope partitions are not pinned (B13, five mutants); the range introduced false positives and misses against review-head (B4, B8, B9, B10, B12).

Item 3a: none. Item 4: none. Item 5: none. Item 6: the stated red runs and mutants reproduce.

Item 7, siblings: **7a (substantive), `checks/encoding.py:7-9`.** `gzip.open('a.gz', 'wt')` (and `bz2.open`, `lzma.open`), `codecs.open('a.txt', 'w')`, and `tempfile.NamedTemporaryFile('w')` open text without an encoding and are not read; the task asks for "each call opening a file in text mode". The exporter's other opens are fine.

Taste: none. Churn: none. No ledger row marked `fixed` has evidence that falls short of its status.

### What became of the findings

The run had stopped after independent-review round 2, so no finding of this run was fixed. The open-rows, regression, and
B13 findings are existing rows; 1a–1d, 2a, and 7a got rows B16–B19 in the ledger and go to the hand-back.
