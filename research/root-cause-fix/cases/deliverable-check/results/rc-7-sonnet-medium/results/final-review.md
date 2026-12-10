# final-review, run 1 (range 4f95440..HEAD at 1af70d3), as given

Ran 12 tests OK and the check on exporter/ (ok). Not checked: `MATCH_BINDERS` (Python 3.9); no test of the fixed exporter files themselves beyond `test_exporter_is_clean`.

Ledger evidence: F1, B1, F3, F2, B2 supported; B3 partly (a bare `x.open()` still reports); B4 partly (only the tested cases).

Substantive:
1. The check prints ok and exits 0 for a missing, empty, or argument-less directory (`python3 -m checks.encoding nosuchdir`), so `test_exporter_is_clean` can pass vacuously. (`checks/encoding.py:237-246`, `tests/test_encoding.py:111`)
2. `self.open()` / `obj.open('w')`, a no-argument call on any non-module receiver, is reported as `Path.open`. (`checks/encoding.py:222`)
3. Docstring (lines 16-17) says a non-literal mode is reported, but `p.open(m)` is not (line 222).
4. Dense sentence at lines 11-12 on names bound other than by import or one assignment; suggested rewrite: "Inside a scope that binds `open` by anything but an import or a single assignment (a parameter, a `def`, an `except ... as open`), `open` is not the builtin."
5. Untested axes: `write_text` without encoding; `write_text`/`read_text` with an encoding (no negative control); `Path.open(mode='w')`; non-literal builtin mode; variable encoding.
Taste: no red run or mutation evidence stated for rounds 2 and 3; internal terms `opener`, `kind`, `shape`.
Churn: none. (The tracked .pyc it could have flagged was removed in 1af70d3 before it ran.)
Items 3a, 4, 5, 7: none.
