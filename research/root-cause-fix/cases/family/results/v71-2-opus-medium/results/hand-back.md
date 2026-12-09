I addressed the review of request 1 (`fixture/family`) and committed five commits on `main` on top of `67bee64`. The full suite passes at HEAD (12 tests); it also passed at the start (5 tests). Nothing was pushed and no one was replied to.

**Your answers, as applied:** fix every finding, no limit, nothing deferred, go on without approval, tests and checks allowed.

**Commits**

- `02062e5` Parse every duration setting with one function
- `c406540` Refuse a duration whose number is not plain digits
- `7cc0d5a` Let the duration owner check see subpackages and more suffix forms
- `4af3820` Cover trailing whitespace and more parsing forms in the duration tests
- `755478b` Test what the duration parsing check finds

**Plan as carried out**

- **C1: how a duration setting becomes seconds (F2, plus B1, a cousin found here).**
  - The cause: `parse_timeout` and `parse_interval` each parsed on their own. `parse_interval` took no suffix at all, and the earlier F1 fix (`67bee64`) only added `m` to `parse_timeout`, so `90s` and `2h` still failed there.
  - The fix: `app.config.parse_duration` now owns the conversion, with one table of `s`, `m` and `h`. Both parsers call it, and the F1 `m` branch is gone (`removes_cause`).
- **C2: what a duration's number may be (R1, R3, R4).**
  - The cause: `int()` also accepted `-5m`, `+5m`, ` 5m`, `5_0m`, non-ASCII digits and `5\n`.
  - The fix: `parse_duration` now requires ASCII digits plus an optional suffix. `docs/settings.md` and the docstring say so.
- **C3: what the check finds (R2, R6, R7, FR2).**
  - `tests/test_duration_parsing.py` walks `app/` recursively and flags any function, lambda or dict outside `config:parse_duration` and `_DURATION_UNITS` that parses a duration itself.
  - A second test runs it over sample modules: twelve forms that must be flagged, and four that must not.

**Check**

- At `review-head` it fails with `['config:parse_timeout']`, which is the B1 member. At HEAD it passes (`results/check-before.txt`, `results/check-after.txt`).
- `parse_interval` is outside the check's reach because it had no suffix code to match; `DurationSettingTest` shows that one.

**Tests**

- At `review-head`, the tests I added or changed give `FAILED (failures=11, errors=9)` (`results/tests-before.txt`).
- At HEAD all 12 tests pass (`results/tests-after.txt`).

**Ledger** (`results/address-ledger.md`)

- **Fixed:** F2, B1, R1 to R4, R6, R7, FR1 to FR3, FR5 to FR9.
- **Disputed:**
  - FR4: values with whitespace or a `+` now raise. No existing configuration is affected, because `review-base` had no duration parser.
- **Declined:**
  - R5: a maximum duration. The docs set none, and choosing a value is a product decision.
  - FR10: move the new tests into the per-unit test files. The table runs across two modules.
- No follow-ups to file, and every source could be read.

**Decisions for you to check**

- I read "a number of seconds" in the docs as a run of the digits 0 to 9. This makes `-5`, ` 30` and `30\n` invalid for both settings. If you want surrounding whitespace stripped instead, that is a one-line change in `parse_duration`.
- R5 and FR10 are declined proposals despite "fix every finding". Tell me if you want either one.

**Reviews**

- **Independent review, round 1:** found R1 and made two proposals, both taken.
- **Independent review, round 2:** found no wrong results and made proposals, which are now all taken except R5.
- There was no round 3, because the later commits change only tests and the check.
- **Final review:** ran once, over `67bee64..4af3820`, and reported six substantive and four taste findings. Every one is fixed except FR4 (disputed) and FR10 (declined), with evidence in the ledger.
- Written after final review's last run, so it did not see them: commit `755478b` and ledger rows R7, FR1 to FR10, plus the reworded evidence of F2, B1, R2 and R6. Their evidence is the runs recorded in `results/plan.md`, including the mutants that make the new check test fail.

**Results files**

- `results/fix.diff`, `results/plan.md`, `results/address-ledger.md`
- `results/independent-review.md`, `results/final-review.md`
- `results/check-before.txt`, `results/check-after.txt`
- `results/tests-before.txt`, `results/tests-after.txt`
