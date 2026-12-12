I fixed the review's one finding (F2) and the same defect in `timeout`. Both settings now go through a single parser,
`parse_duration`, so they accept the same forms. Three commits are on `main`; nothing is pushed and no replies were
posted. Two items are still open for you: one wording gap on the docs page and one missing test row.

**Your instructions.** Fix every finding, add a lint rule or a test if useful, defer nothing, don't wait for approval,
don't push or reply.

**What was wrong.** Each setting parsed its own value. `retry_interval` accepted no unit suffix at all, which is F2:
`2h` raised `ValueError`. `timeout` accepted only `m`, which is B1, found by searching for the same defect: `2h` and
`90s` raised `ValueError` there too. The earlier fix for F1 (`da1fa96`) had added the `m` suffix to `timeout` alone.
Since the same defect had come back, I fixed where the parsing happens rather than adding the missing suffixes.

**Plan as carried out.** One function, `app.config.parse_duration`, now decides how a duration setting becomes seconds.
It holds the only table of unit factors. `parse_timeout` and `parse_interval` just call it, and the `m` branch from
`da1fa96` became a row of that table. Review round 1 then found that `int()` let through `-1h`, `5 m`, `+2h` and `1_0s`
(F3, F4). The parser now accepts ASCII digits followed by at most one of `s`, `m`, `h`, and refuses everything else.
One behavior change goes beyond the documented forms: a bare `-5`, ` 5`, or `1_0` was accepted at `review-head` and is
now refused.

**Commits**

- `65a4b59` Convert every duration setting through one parser
- `f7836bc` Refuse a duration that is not digits with an optional unit
- `cbc09dd` Pin the duration grammar in the tests and the settings page

**Check added.** `tests/test_duration_owner.py` runs with the normal test suite. It walks `app/*.py` and fails on any
function whose docstring says it returns a setting in seconds but does not go through `parse_duration`. On
`review-head` it flags `config.py:parse_timeout` and `scheduler.py:parse_interval`, and on HEAD it passes
(`results/check-before.txt`, `results/check-after.txt`). `parse_port` is its control and is not flagged. It finds
parsers only by that docstring wording.

**Tests.** `python3 -m unittest discover -s tests -t .` gives 17 tests, OK on HEAD; at `review-head` it gave 5 tests,
OK. The new cases for F2 and B1 fail on `review-head` with `ValueError` (`results/tests-before.txt`). One caveat: on
`review-head` the updated `tests/test_config.py` cannot import `parse_duration`, so its `parse_timeout` cases are also
shown in a separate run with that import removed.

**Ledger** (`results/address-ledger.md`)

- Fixed: F2, B1, F3, F4, F5 (empty value and bare suffix rows), F6 and F7 (rows for `"5\n"` and `"٥"`, each confirmed by
  a mutation run), F9 (docs wording), F11 (plan test count), F13 (B1's evidence now cites the run that shows the
  defect).
- Answered: F8 and F14. Both suggest rewording the message of `f7836bc` to say that `5\n`, ` 5`, `+5`, `1_0` and
  non-ASCII digits are now refused too, not just `-5`. That needs a history rewrite, so it's your call.
- Excluded or declined: none.
- **Open, for you:**
  - F10: `docs/settings.md` line 9 says "a whole number" but doesn't say the digits must be ASCII, while the code
    refuses `٥`. Suggested wording: "takes a whole number of seconds in the digits 0–9, or such a number with a unit
    suffix".
  - F12: no test sends two suffixes. The code refuses `5ms` today, but a regex widened to `[smh]{0,2}` passes every
    test. Suggested fix: add `"5ms"` to the refusal subtests in `tests/test_config.py`.

  I didn't fix these. The docs change needed a fourth review round, and address-review stops after three. After that
  stop, final-review's findings are handed back instead of fixed, so F12 is in the same position.

**Independent review.** Three rounds (`results/independent-review.md`): `review-head..65a4b59`, `65a4b59..f7836bc`, and
`f7836bc..cbc09dd`. Only round 1 found wrong results (F3, F4), and both were fixed. My brief for round 2 went out with
an unfilled placeholder where the ledger text should have been. That reviewer still had the class record, the rows by
name, and the repository.

**Final review.** One run over `review-head..cbc09dd` (`results/final-review.md`) found three substantive issues: F10
still open, F12, and F13. F13 was resolved by correcting the ledger; F10 and F12 are listed above. Its three taste
findings are F14, the `results/` paths (which do exist, in the working tree), and how narrowly the ownership check
matches. Ledger rows written after that run: F12, F13, F14, plus the corrected B1 evidence.

All sources were readable; there were no review threads.
