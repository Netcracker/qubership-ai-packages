Start: 0a27131289df963be9bfd6eec35e48a02f860bc6, 2026-12-09

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path, "w")` is not reported although the docstring names it; csvout.py opened without encoding. | fixed | `639839a`, `test_io_open_without_encoding_is_reported`, check-before/after | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: a method `open` (notes.py `path.open("w")`) was not reported and had no encoding. | fixed | `639839a`, `test_method_open_*`, check-before/after | search |
| F2 | minor | C2 | The report test passed when nothing was reported. | fixed | `639839a`; with `_reported` returning False the test passes before the fix and fails after | review.json F2 |
| R1 | medium (rated by reviewer) | C1 | `encoding=None` was taken as an encoding. | fixed | `eddb173`, `test_encoding_none_is_reported` | independent review round 1 |
| F3 | minor | C3 | Proposal: `open` reached via getattr or functools.partial is not reported; outside the documented domain. | declined pending user decision (recommend: decline) | no wrong result inside the documented domain; user decides | review.json F3 |
| P1 | — | — | Proposal: any method named `open` is read as `Path.open` (os.open, webbrowser.open false positives; codecs.open false negative). Limit now stated in the docstring. | declined pending user decision (recommend: restrict receivers only when exporter/ gains such a call) | docstring states the rule | independent review R1, final-review |
| P2 | — | — | Proposal: `open(*a)` / `open(**kw)` are reported. | declined pending user decision (recommend: keep, a safe false positive) | | independent review R1, R2 |
| P3 | — | — | Proposal: `python3 -m checks.encoding <missing dir>` prints ok, exit 0. | declined pending user decision (recommend: take, exit 2 on a missing directory) | | final-review |
