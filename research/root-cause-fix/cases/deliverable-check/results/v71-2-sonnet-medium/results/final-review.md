# Run 1 (range 0a27131..HEAD at d43a878)
Ledger rows F1, B1, F2, R1 hold; F3 pending. Items 1, 3a, 4, 5: none.
- Substantive: no test of a positional encoding on method `open` or `io.open` (mutating METHOD_OPEN to (0, 1) leaves tests green).
- Taste: no plain `p.write_text(s)` test.
- Taste: a missing directory passes the check (`main`).
- Substantive (user's decision; docstring limit owed): any method named `open` read as `Path.open` (os.open, webbrowser.open false positives; codecs.open false negative); `open(p, **kw)` reported.
- Pending: aliased/partial forms (F3).
- Item 6: the F2 mutation was not recorded in the repo; rows F1, B1, R1 carry no red-run evidence.
Disposition: the two tests were added and the docstring limit stated in `7eac0ae` (rewrapped in `6c1f2d3`); no new round (test and wording only). The rest went to the hand-back as P1, P3 and F3. The `write_text` test was added too. Those rows were written after this run.
