Start: bfcae45 (review-head), 2026-12-10. Task: check reporting text-mode opens without encoding, run over exporter/, every such call passes encoding="utf-8".

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path, "w")` without encoding is not reported and csvout.py opens without one. | fixed | a83e78d; `test_io_open_*`, `test_exporter_is_clean` | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: `path.open("w")` in notes.py:7 has no encoding; the check ignored method `open` though its docstring reads it. | fixed | a83e78d; `test_path_open_*`; check-before.txt | found by search |
| F2 | minor | C2 | test_reports_open_without_encoding passes when the check reports nothing. | fixed | a83e78d; with `_reported` stubbed to return False the test fails (run in this session, not recorded in the repo) | review.json F2 |
| F3 | minor | — | Proposal: also resolve `functools.partial(open)` and `getattr(io,"open")`. Outside the documented calls; no such call in exporter/. | open | awaiting user decision; recommend decline | review.json F3 |
| B2 | minor (rated here) | C1 | Cousin of F1, introduced by this run's fix: `os.open(...)` and `webbrowser.open(...)` were reported as text opens (not at review-head). | fixed for `os.open` and `webbrowser.open` only | 1e71f64; `test_os_and_webbrowser_open_are_not_reported`; other receivers (`gzip.open`, `zf.open`, ...) remain, see P1 | independent review round 1 W1 |
| P1 | — | — | Proposal: only read `.open` on receivers known to be a Path (also avoids `ZipFile.open`, `os.open` with 3 args); and resolve `from io import open as o`, `os.fdopen`, `NamedTemporaryFile`, `encoding=None`. | open | awaiting user decision; recommend decline, rule stays as documented | independent review rounds 1 and 2, final-review S1 |
| S2 | minor | C1 | Untested cells of the check's grid (io.open binary/no mode/positional encoding; Path.open non-literal mode). | fixed | 076a716; four tests added | final-review run 1 |
