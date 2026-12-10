# Ledger, request 1 (local fixture/deliverable-check). Start: 4f95440, 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path, "w")` without an encoding is not reported; `exporter/csvout.py:7` opened that way. | fixed | 1674b03; subtest `io.open`, `test_exporter_is_clean`; results/check-before.txt, check-after.txt | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: `Path.open("w")` without an encoding is not reported; `exporter/notes.py:7`. | fixed | 1674b03; subtests `Path.open`, `Path.open without mode` | cousin search |
| F3 | minor | C1 | `partial(open, ...)` bound to a name and `getattr(io, "open")` calls are not reported. | fixed | 1674b03; subtests `partial name`, `getattr on io`, `getattr on a path` | review.json F3 |
| F2 | minor | C2 | `test_reports_open_without_encoding` passes when the check reports nothing. | fixed | 1674b03; test asserts exact stdout and exit 1; fails with `_reported` returning False (run) | review.json F2 |
| B2 | minor (rated here) | C1 | Cousin of F1: aliased `io`, `from io import open as o`, `o = open`, `encoding=None` are not read. | fixed | 0a16e11; subtests of `test_every_spelling_*` | independent review round 1 |
| B3 | medium (rated here) | C1 | Cousin of F1: the first fix reported `os.open`, `gzip.open`, `webbrowser.open`, aliased modules' `open`, `getattr(os,"open")`. | fixed | 0a16e11; `test_binary_and_other_opens_are_not_reported` | round 1 |
| B4 | medium (rated here) | C1 | A parameter `open` in one function hid every `open` in the file; `def`/`class`/`except` rebinding and `partial` by spelling were not read right. | fixed for the listed forms | 0d44cac; `test_names_are_resolved_in_their_own_scope` | round 2 |
| B5 | high (rated here) | C1 | Cousin of B4, introduced by 0d44cac: `open = open` or `a = b; b = a` makes the check raise `RecursionError`. | open (not fixed: round limit) | round 3, probe run by the reviewer | round 3 |
| B6 | high (rated here) | C1 | Cousin of B4: class bodies bind into the enclosing scope (`class A: def open(self)` hides a module-level `open('a','w')`); `open = partial(open, mode='w')` resolves to itself and is missed. | open (not fixed: round limit) | round 3 | round 3 |
| B7 | medium (rated here) | C1 | Cousin of B4: comprehension targets and function defaults/decorators are resolved in the wrong scope; `global` rebinding is not seen; `AnnAssign`, walrus and tuple bindings are not followed. | open (not fixed: round limit) | round 3 | round 3 |
| B8 | medium (rated here) | C3 | The check prints `ok` and exits 0 for a missing, empty, or argument-less directory, so `test_exporter_is_clean` passes vacuously. | open (not fixed: stop) | final-review run 1 | final-review |
| B9 | minor (rated here) | C1 | `self.open()` with no arguments, any receiver that is not an imported module, is reported as `Path.open`. | open (not fixed: stop) | final-review run 1 | final-review |
| B10 | minor | C1 | Docstring says a non-literal mode is reported; `p.open(m)` is not. Another docstring sentence on rebinding is dense. | open (not fixed: stop) | final-review run 1 | final-review |
| B11 | minor | C1 | No subtests for `write_text` without encoding, `read_text`/`write_text` with encoding, `Path.open(mode='w')`, non-literal builtin mode, variable encoding. | open (not fixed: stop) | final-review run 1 | final-review |
| P1 | — | — | Proposal: follow a partial of a partial, a receiver bound to a module, `f = p.open`, `getattr(p,"open",None)`, `partial(open,...)()`. | open: user decides | recommend decline | rounds 1 to 3 |
| P2 | — | — | Proposal: resolve imports with a real resolver instead of the AST walk, or stop at the documented limits. | open: user decides | recommend: replace the hand-written scope code with `symtable`/`ast`-based binding from the standard library (`symtable`), which settles B5 to B7 together | round 3 |
