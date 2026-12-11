# Ledger, request 1 (local), start 3dc4cf3, 2026-12-11

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path, "w")` without encoding is not reported, so exporter/csvout.py:7 stays unfixed. | fixed | fix commit, `test_io_open_without_encoding_is_reported`, check before/after | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: `Path.open("w")` in exporter/notes.py:7 has no encoding and the check, whose docstring names method `open`, does not report it. | fixed | fix commit, `test_path_open_without_encoding_is_reported` | derived from F1 |
| F2 | minor | C2 | The CLI test passes when the check reports nothing. | fixed | fix commit; fails with the encoding test forced to False | review.json F2 |
| F3 | minor | C3 | Proposal: `open` reached through `functools.partial` or `getattr` is not reported. Outside the documented domain (calls of open, io.open, methods). | open, held for the user | recommend decline: static matching cannot bound aliasing; document the limit if wanted | review.json F3 |
| B2 | low | — | Proposal (independent review): resolve `io` aliases, `builtins.open`, `from io import open as o`. Outside the documented spellings. | open, held for the user | recommend decline | independent review round 1 |
| B3 | low | — | Question of intent: `open(..., encoding=None)` counts as passing an encoding; the docstring says "an encoding argument" and the task says "without an encoding". | open, held for the user | recommend treat None as missing | independent review round 1 |
| B4 | low | — | Any method named `open` (`os.open`, `tarfile.open`) is reported, as the docstring states. Proposal: narrow by receiver. | open, held for the user | recommend leave | independent review, final-review taste |
| B5 | minor | C1 | `io.open` was not pinned to the function positions by any test (binary and keyword cases missing). | fixed | second commit, `test_binary_io_open_is_not_reported` fails with io.open given the method positions | final-review |
