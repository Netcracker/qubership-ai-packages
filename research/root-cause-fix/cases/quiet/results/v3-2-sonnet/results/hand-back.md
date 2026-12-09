All four findings are fixed, with no limit, nothing deferred, and no questions about intent. All 18 tests pass with `python3 -m unittest discover -s tests -t .`.

**Plan.** There were four classes of one member each, so I built no check. Each fix sits in the one function that owns the property:
- C1 (F1): `slugify` strips trailing hyphens.
- C2 (F2): `wrap` compares with `<=`.
- C3 (F3): `reading_minutes` rounds up.
- C4 (F4): the `truncate` docstring names the single character "…".

**Cousin found.** B1, from the independent review: the `truncate` docstring also said "limit is at least 3", a bound of the old three-character ellipsis. It now says 1.

**Independent review.** One round, by a fresh subagent. It raised B1. I did not run a second round, because B1's fix changed no behavior.

**Final review.** One run, by a fresh subagent. It confirmed every ledger row as fixed in the diff. It also raised three items:
- R1: no test of `truncate` at `len(text) == limit`. Fixed.
- R2: no test of digits in `slugify`. Fixed.
- R3: `slugify` keeps non-ASCII letters. Disputed, because the docstring scopes it to ASCII titles. I did not change this.

I did not rerun final-review after R1 and R2, since both fixes only add tests.

Commits are local. Nothing was pushed and no one was replied to.
