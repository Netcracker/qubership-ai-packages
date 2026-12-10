# Independent review, round 1 (range 318db03..a6a0ae1+58f0ff6)

**Review of 318db03..HEAD: no wrong results found.** Each helper was run at HEAD and at 318db03 in a scratch script; the suite gave 15 tests, OK.

## (1) Wrong results from the commits
- Introduced or left in a fixed class: none.
- Proposals (none required):
  - `slugify`, `textutil/text.py:16`: `str.isalnum()` accepts non-ASCII characters (`"Café Olé"` gives `café-olé`), at both commits. Docstring limits input to ASCII, so outside the stated domain. Low.
  - Add a test that digits are kept in a slug (`"Top 10 Tips"` -> `top-10-tips`).
  - `truncate` with `limit < 3`: `limit=0` gives `text[:-1] + "…"`, longer than the limit. Docstring says limit is at least 3. Low.

## (2) Rules on all paths; named test red without the fix
- F1: rule holds on every path (`pending_hyphen` is the only place a hyphen is added). `test_trailing_punctuation_gives_no_trailing_hyphen` fails at 318db03.
- F2: holds; single `<=` decides every join. `test_line_exactly_width_is_kept` fails at 318db03.
- F3: holds; ceiling division plus `max(1, ...)`. `test_partial_minute_rounds_up` fails at 318db03 (its 201-word line is not reached there because the 300-word assertion fails first).
- F4: wording only; no test fails at 318db03, as expected.
- Negative controls pass at 318db03 as well. No over-fit to the reported input.

## (3) Other places deciding the same property
None for slug hyphens, line width, reading time, or the ellipsis; no other "..." in docs.

Round outcome: proposals assessed in the ledger (P1 taken, P2 and P3 declined). No further round: the only fix prompted was a test.
