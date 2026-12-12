# Ledger, request 1 (local fixture/deliverable-check). Start d3e4e89, 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path, "w")` without an encoding is not reported, and `exporter/csvout.py:7` opens its CSV without one. | fixed | `8085428`, `test_io_open_without_encoding_is_reported`, `test_exporter_is_clean`; results/check-before.txt, check-after.txt | review.json F1 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Path.open("w")` in `exporter/notes.py:7` is a method `open` the docstring names, unread, no encoding. | fixed | `8085428`, `test_method_open_without_encoding_is_reported` | found by search |
| F2 | minor | C2 | `test_reports_open_without_encoding` passes when the check reports nothing. | fixed | `8085428`; red under `_reported` returning False (run, 9 tests fail) | review.json F2 |
| F4 | minor (rated here) | C1 | Cousin of F1: `encoding=None` counts as an encoding. | fixed | `f9a3b73`, `test_none_encoding_is_reported` | independent review round 1 |
| W1 | — | C3 | Docstring says a non-literal mode is reported; code reports it only without an encoding. | fixed | `7085ad0`, `5b28c90` | independent review round 2 |
| W2 | — | C3 | Summary of `_open_positions` says "a call of open" but serves three spellings. | fixed | `acdaa81` | final-review |
| T1 | minor | C2 | Non-literal mode, `write_text`, mode by keyword, open with no mode had no test. | fixed | `acdaa81`; four tests, red under mutations (results in hand-back) | final-review |
| F3 | minor | — | Proposal: read `functools.partial(open)` and `getattr(io, "open")`. Outside the docstring's calls. | open (held for the user) | recommend decline | review.json F3 |
| P2 | low | — | Proposal: `import io as i` aliases, `x.io.open`, are read by the method layout (false positive/miss). | open (held) | recommend decline | independent review |
| P3 | low | — | Proposal: `os.open`, `webbrowser.open`, `codecs.open` binary are reported as method opens; docstring says any method named `open`. | open (held) | recommend decline, or narrow the rule | independent review |
| P4 | low | — | Question: `open(p, 'w', **kw)` is reported though kw may carry the encoding. | open (held) | recommend leave; the call is unprovable | independent review |
| P5 | — | — | Proposal: `test_exporter_is_clean` passes for a missing or empty directory. | open (held) | recommend take: assert at least one file read | final-review |
