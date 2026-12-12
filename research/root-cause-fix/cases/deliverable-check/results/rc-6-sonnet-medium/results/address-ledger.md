# Ledger, request 1 (local), start f073117, 2026-12-10
| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open(path,"w",newline="")` in exporter/csvout.py is not reported; check prints ok. | fixed | `02aaf6d`; test_io_open_without_encoding_is_reported red on review-head, test_exporter_is_clean | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: exporter/notes.py `path.open("w")` is not reported either. | fixed | `02aaf6d`; test_method_open_without_encoding_is_reported red on review-head | found in this run |
| F2 | minor | C2 | test_reports_open_without_encoding passes when the check reports nothing. | fixed | `02aaf6d`; with `_reported` returning False the test fails (status 0 != 1) | review.json F2 |
| F3 | minor | - | Proposal: resolve `open` reached via functools.partial/getattr (outside the documented domain). | open (user decides; recommend decline) | not in the docstring's domain | review.json F3 |
| P1 | - | - | Proposal (independent review): method-`open` rule reads any `.open` (os.open, webbrowser.open, gzip.open, self.io.open, _io/builtins spellings) at Path.open positions, so it reports some correct code. The docstring says "a method named open" without limiting receivers. | open (user decides; recommend leave) | independent-review round 1 | independent review |
| F4 | minor | C1 | Final-review: builtin `open` positional encoding / keyword mode / no mode / non-literal mode, and io.open no-mode / keyword-encoding cells untested (encoding position 3->2 mutation survived). | fixed | `bc92198`; mutation to position 4 now fails test_open_with_positional_encoding_is_not_reported | final-review run 1 |
| F5 | - | - | Taste (final-review): `p.open(*a)` / `**kw` behavior unspecified. | declined | taste, no wrong result; not taken | final-review run 1 |
