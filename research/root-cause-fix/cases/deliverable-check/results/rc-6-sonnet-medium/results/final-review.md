# final-review, run 1 (range f073117..0bd17c3)

Verdict: the check works, but the tests leave the builtin `open` call form unprotected. 18 tests OK; one mutation run in a scratchpad copy.

Ledger evidence: F1 mostly supported (C1 partly tested, finding 1). B1 supported. F2 supported (reasoned, not rerun by the reviewer). F3 consistent. False positives of the method-open rule consistent. Note: `check-before.txt` says "ok", true of the old check since it missed `io.open` and `path.open`; nothing there says which commit it ran on.

1. Comments consistent with code: Substantive none. Module docstring and `_open_positions` docstring match the code; README matches.
2. Claimed cases covered: all listed forms have named tests (builtin open, io.open, method open, read_text, clean output, exporter clean). `write_text` has no test but was not changed.
   - Finding 1 (substantive), tests/test_encoding.py (code at checks/encoding.py:20-30): untested are builtin `open` positional encoding, keyword mode, no mode; `io.open` no mode and keyword encoding; non-literal mode (`open('a', m)`, which the docstring says is reported). Changing the builtin encoding position from 3 to 2 left all 18 tests passing. Request: add `open('a', 'w', -1, 'utf-8') == []`, `open('a', mode='w') == [1]`, `open(p, m) == [1]`, one no-mode and one keyword-encoding case for `io.open`.
3. Boundaries, partitions, negative control: controls present for each form (with encoding, binary mode). Taste: `p.open(*a)` / `**kwargs` is reported; no test or docstring says so.
3a. Level, placement, environment: none.
4. Names by content: none.
5. Failure report: none.
6. What the writer says it verified: partly stated; the red run on the base shows the new tests failing; F2's mutation is in the ledger; finding 1 shows a surviving mutation.
7. Siblings: other opens in `exporter/` (readme, report, assets) are clean. Aliases are F3.

Index: Finding 1, Substantive (items 2, 3). `p.open(*a)`, Taste (item 3).

# Resolution
Finding 1: fixed in bc92198 (6 tests added); a mutation of the builtin encoding position to 4 now fails test_open_with_positional_encoding_is_not_reported. Taste item: declined (F5). No second run (fix touched tests only).
