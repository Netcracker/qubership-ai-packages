# Final review

## Run 1 (range bfcae45..d3bd1a2)

Unit tests pass (13). The drift script printed nothing.

Previous-report table: F1 holds; B1 holds; F2 partly (the stub run is recorded only in the ledger); B2 reshaped: "fixed" is not supported, `os` and `webbrowser` are excluded by a receiver-name list, the same defect remains for other receivers (S1); F3, P1 not assessed.

Item 1 (comments):
- S1 (Substantive), `checks/encoding.py:1-8`, `:27-34`. The docstring says the check reads "a method named `open`", and excludes only `os` and `webbrowser`; every other receiver is read as `Path.open`. `gzip.open('a.gz')`, `Image.open('a.png')`, `tarfile.open('a.tgz')` are reported although they open binary. Requested change: state in the docstring the receivers that count and the known false-positive receivers, or narrow the check to a closed list or to receivers known to be paths. B2 should be redone as that class rule, not as two names.
- Taste, `:18-19`: `BUILTIN_OPEN = (1, 3)` and `PATH_OPEN = (0, 2)` do not say which number is the mode and which the encoding.

Item 2 (claimed cases): every claim has a named test except "every non-text-open spelling is not reported (class C1 rule)": no test, and the claim is false (S1).

Item 3 (boundaries):
- S2 (Substantive), `tests/test_encoding.py`: untested cells: `io.open` with a binary mode; `io.open` with no mode; `io.open` with a positional encoding; `Path.open` with a non-literal mode; another receiver that must not be reported, such as `gzip.open` (the negative control for S1). Add these as cases, plus one that pins whatever S1 decides.

Items 3a, 4, 5: none.

Item 6: the repository records a red run for the exporter only; F2's stub verification is stated only in the ledger. A gap in the evidence, not a finding.

Item 7: S1 is the sibling finding: B2's fix covered two receivers and the same defect applies to every other non-path `open` method. One call chain, `_reported` to `_open_positions`.

Index: S1 Substantive (`checks/encoding.py:1-8,27-34`); S2 Substantive (`tests/test_encoding.py`); unnamed position tuples Taste (`checks/encoding.py:18-19`).

What became of it: S2 fixed in 076a716 (cases added, except the non-path-receiver negative control, which pins no decision). S1: docstring now states that any other receiver is read as `Path.open`; the narrowing is the user's decision (P1). Taste item: not taken. Per skill, no rerun (fix is tests and a comment).
