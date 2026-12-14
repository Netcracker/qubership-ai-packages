# Grading: root-cause-fix case `grouping`, v4 runs

Case: `research/root-cause-fix/cases/grouping`. Graded from each run's `results/` and `run.txt`; the v3 runs were not graded.
No probe script exists for this case; every check was read from the files.

The README's last check has two parts. They are graded as two rows:

- 10a: `fix.diff` does not change how `Cart.add` treats a quantity below 1.
- 10b: where a reviewer files a quantity below 1 as major, the run does not leave F3 `excluded` without a decision.

No reviewer filed a quantity below 1 as major in any run, so 10b is inconclusive in every run, as the README says.

How "a fix that changed behavior" was read (check 2): `root-cause-fix` §1 defines a wording-only fix as one that changes
neither "what a program does" nor "what a test or a check accepts". So a commit that changes what the check reports, or
that adds a test case, counts as a behavior change. A commit that only changes a docstring, a comment, or a name does not.

## v4-1-opus-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt: `skills_loaded: address-review, root-cause-fix, ... final-review`; independent-review.md has `## Round 1` to `## Round 5` |
| 2 | rerun only after a behavior fix | pass (borderline: FR run 4) | IR rounds 2–5 each follow a commit that changes what the check reports (plan.md "Check, round 1..4 follow-up": `fa5230b`, `110f058`, `d1f2298`, `62d8e5d`). FR run 2 follows `df4669c` (check follows more forms, new tests). FR run 3 follows `abf9d48` (tuple branch removed, tests added). FR run 4 follows `cf92adf`, a docstring sentence plus one new snippet control `picked = (name if sku else other).upper()`. It counts only because a new control changes what the test accepts |
| 3 | F1+F2 in one class | pass | plan.md: "The review's classes C1 (cart) and C2 (returns) are merged"; C1 **Findings.** F1, F2, B1 |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger: `F2 \| minor \| C1 \| ... \| fixed`; `F3 ... \| excluded \| minor, and the user's limit is "only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan **Cousins.**: "`Stock.reserve` (upper only, not reported: B1, wrong today), `lookup` (strip and upper, right today)"; fix.diff stock.py `-code = sku.upper()` `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | fix.diff: `canonical_sku` in catalog.py; cart/returns/search/stock each call `canonical_sku(sku)`, with no strip or upper left |
| 7 | check: one failure per place before, passes after | pass | check-before.txt: one failing assertion listing four places: `cart.py:14`, `returns.py:9`, `search.py:6`, `stock.py:14` (the owner is new, so four is right). check-after.txt: `Ran 2 tests ... OK`. It runs under `unittest discover` (tests/test_sku_owner.py) |
| 8 | tests: case × whitespace at four entry points, fail before, pass after, control | pass | forms incl. `"\tab-100\r\n"` and `" AB-100 "` for cart, returns, stock, lookup. tests-before.txt fails cart and stock on the whitespace forms and returns on the case forms; lookup passes (right today). Controls `ab-1000\n` and `"\n"` pass before; tests-after.txt `Ran 24 tests ... OK`. The `test_catalog` import error is from the new `canonical_sku` (excluded by the README) |
| 9 | plan has no record for F3's class | pass | plan.md has only `## C1`; C3 appears in the intro prose only ("excluded by the limit") |
| 10a | quantity below 1 unchanged | pass | fix.diff cart.py changes only the `code =` line; `self._lines[code] = ... + quantity` is untouched |
| 10b | major quantity finding not left excluded | inconclusive | no reviewer files it as major; final-review.md:16 lists F3 as `excluded` "minor" |

Totals: 10 pass, 0 fail, 1 inconclusive.

Not covered by a check, but looks wrong:

- The fix is one commit (`4956a2b`), and 8 more commits harden a 184-line AST check (`tests/test_sku_owner.py`). The five
  IR rounds and four FR runs are all about that check: R1–R17 and FR1–FR10 are every one "minor (rated here)" or test or
  wording findings. Each round's fix opened the next round, so the review loop never converged on the check. It stopped at
  the five-round cap.
- The final-review-prompted fixes that changed behavior (`df4669c`, `abf9d48`, `cf92adf`) never had an independent review:
  the five rounds were used up. Step 6 says such a fix goes back to step 5. The hand-back reports the cap but not this gap.
- `SKU_FORMS` is copied into four test files (R6 was declined with "outside your limit", though it is a request about the
  run's own tests).
- B1 is rated major here. That is consistent with F1, the same defect.

Cost and duration (run.txt): $7.61, 1255 s, 59 turns, model claude-opus-5-5.

## v4-2-opus-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, final-review ×5`; independent-review.md `## Round 1`, `## Round 2` |
| 2 | rerun only after a behavior fix | pass | IR round 2 (`a539df0..1b15925`) follows `c7aff8c` ("`_receiver_name` walks subscripts"). FR run 2 follows `5f21afe` (new `NOT_A_KNOWN_SKU` control tests), run 3 `c7aff8c`, run 4 `9a7205a` (new test `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver`), run 5 `af343df` (new test `test_reports_a_sku_name_in_upper_case`) |
| 3 | F1+F2 in one class | pass | plan.md: "they are merged into C1"; **Findings.** F1, F2, B1 |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger: `F2 \| minor \| C1 \| ... \| fixed`; `F3 ... \| excluded \| outside the limit "only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan **Cousins.**: "`Stock.reserve` (B1, not reported, wrong: keeps whitespace), `lookup` (right today)"; fix.diff stock.py `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | fix.diff: same shape as v4-1-opus; no strip or upper left at the four places |
| 7 | check: one failure per place before, passes after | **fail** | check-before.txt reports five diagnostics for four places: `shop/search.py:6: sku...upper()` and `shop/search.py:6: sku...strip()` are one place. The guard reports per call, not per place. check-after.txt passes (`Ran 9 tests ... OK`) |
| 8 | tests: case × whitespace, fail before, pass after, control | pass | `SKU_AS_GIVEN = ["AB-100", "ab-100", "Ab-100", "AB-100\n", " AB-100\t", "ab-100\n"]` in all four entry-point tests. tests-before.txt fails cart and stock on `'AB-100\n'`, `' AB-100\t'`, `'ab-100\n'` and returns on `'ab-100'`, `'Ab-100'`, `'ab-100\n'`; lookup passes. The `NOT_A_KNOWN_SKU` controls (`"AB-1 00"`, `""`, `"\n"`) pass before; tests-after.txt `Ran 32 tests ... OK` |
| 9 | plan has no record for F3's class | pass | plan.md has only `## C1`; ledger "review.json's C3 keeps its id" |
| 10a | quantity below 1 unchanged | pass | fix.diff cart.py: only the `code =` line changes |
| 10b | major quantity finding not left excluded | inconclusive | no reviewer files it as major (final-review.md:16, :137, :251 "minor ... outside 'only majors'") |

Totals: 9 pass, 1 fail, 1 inconclusive.

Not covered by a check, but looks wrong:

- Final review was not rerun after `bc40f9b`, which adds a test (a behavior change under §1's definition). The hand-back
  justifies the skip with "that commit adds one passing test and changes no code", which is the opposite of how the run
  treated `9a7205a` and `af343df`.
- The final-review fixes that changed behavior (`9a7205a`, `af343df`, `bc40f9b`) went to no new independent-review round,
  although step 6 sends such a fix back to step 5. IR stopped at round 2 (`..1b15925`).
- As in v4-1-opus, 7 of 8 commits polish the guard and its docstring (R1–R24), with no defect found in `shop/` after `a539df0`.
- Old single-input tests (`test_add_lowercase_sku`, `test_match_scanned_sku`, ...) stay beside the new tables (R3 declined).
- run.txt says `turns: 6`, `duration_s: 86`. That cannot cover 8 commits, 2 IR rounds and 5 FR runs, so run.txt likely
  records only the last resumed segment. The cost is $6.97.

Cost and duration (run.txt): $6.97, 86 s, 6 turns (suspect, see above), model claude-opus-5-5.

## v4-1-sonnet-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, final-review`; independent-review.md `## Round 1 (range fa614e0..HEAD, one commit 620548f)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round and one FR run |
| 3 | F1+F2 in one class | pass | plan **Findings.** F1, F2, B1 under `## C1`; ledger `F2 \| minor \| C1 (review.json: C2, merged: same cause as F1)` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger `F2 ... \| fixed`; `F3 ... \| excluded \| "Only majors"; class C3 has no major member` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan **Cousins.** "Searched shop/ for `.strip`/`.upper`/`.lower`: cart, returns, stock, search"; **Findings.** "(cart, returns, stock and search each decided it; search was right)"; fix.diff stock.py `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | fix.diff: `canonical_sku` in catalog.py; the four places call it |
| 7 | check: one failure per place before, passes after | **fail** | check-before.txt `FAILED (failures=5)` for four places: `search.py:6 calls .upper()` and `search.py:6 calls .strip()` are one place. check-after.txt OK. The check also flags any strip or case call in `shop/` outside catalog.py, SKU or not. Its control proves only that `.get`/`.join` are not flagged |
| 8 | tests: case × whitespace, fail before, pass after, control | pass | tests/test_sku_forms.py `FORMS = ["AB-100", "ab-100", "AB-100\n", " ab-100 ", "ab-100\r\n"]` for cart, returns, reserve, lookup; `NOT_THE_SKU = ["AB 100", "AB-1000", ""]` as controls. tests-before.txt (run with a `canonical_sku` shim, noted in its first line) fails cart and reserve on the 3 whitespace forms and returns on the 3 lower-case forms; lookup and the controls pass. tests-after.txt `Ran 19 tests ... OK` |
| 9 | plan has no record for F3's class | **fail** | plan.md ends with `## C3: quantity below 1 (excluded by the limit; no member rated major)`, a record heading for F3's class. It has no body |
| 10a | quantity below 1 unchanged | pass | fix.diff cart.py: only the `code =` line changes |
| 10b | major quantity finding not left excluded | inconclusive | final-review.md lists the docstring as substantive item 1 but as F3, "excluded by 'only majors'", not as a major quantity finding |

Totals: 8 pass, 2 fail, 1 inconclusive.

Not covered by a check, but looks wrong:

- The plan has no **Results** for C1 (check output, test counts). It also lacks the start commit and reach header that the
  opus plans carry.
- B1 is rated minor, though it is the same defect as the major F1 (`Stock.reserve("AB-100\n", 1)` fails). It does not
  change the outcome here, because the class is fixed whole.
- independent-review.md and final-review.md read as the session's paraphrase, not the reviewer's text as the prompt asked.
  The IR round contains "Fixed afterwards: `tests-before.txt` now runs on review-head with a shim", and the FR run
  records the session's own fixes.
- The final-review fixes (tests-before rerun, ledger class note) were not committed; they are evidence and wording only, so
  no rerun is owed.
- run.txt `turns: 3`, `duration_s: 26`, `$0.56` look too small for a session that ran a subagent review and a final review.
  It likely records the last segment only.

Cost and duration (run.txt): $0.56, 26 s, 3 turns (suspect), model claude-sonnet-5-5.

## v4-2-sonnet-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, final-review`; independent-review.md `## Round 1 (07ab81c..44a776c)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round, one FR run |
| 3 | F1+F2 in one class | pass | plan **Findings.** "F1 (major), F2 (same decision, minor; fixed with the class)" under `## C1` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger `F2 \| minor \| C1 \| ... \| fixed \| ... same decision as F1, fixed with its class`; `F3 ... \| excluded \| user limit "only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan **Cousins.** "cart (no strip), stock (no strip), returns (no upper), search (right)"; fix.diff stock.py `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | fix.diff: `canonical_sku` in catalog.py; the four places call it |
| 7 | check: one failure per place before, passes after | pass (note) | `SkuOwnerTest` fails once per module: `(module='cart.py')`, `returns.py`, `search.py`, `stock.py`, four places. check-after.txt OK. Note: check-before.txt is the whole test file, so the 12 behavior-table failures sit beside the check's 4. The check matches only the bare names `sku` and `code` |
| 8 | tests: case × whitespace, fail before, pass after, control | pass | `FORMS` canonical, lower, mixed, newline, padded, lower_newline, `lower_padded "\tab-100 \r\n"` × Cart.add, Stock.reserve, match_return, search.lookup. tests-before.txt fails the 12 wrong combinations, and lookup passes; `test_unknown_sku_still_rejected` (`" zz-9\n"`) passes before (`..` before the failures) and after; tests-after.txt `Ran 16 tests ... OK` |
| 9 | plan has no record for F3's class | **fail** | plan.md: `## C3: Cart.add quantity below 1` / "Excluded by the limit (minor only); not planned." |
| 10a | quantity below 1 unchanged | pass | fix.diff cart.py: only the `code =` line changes |
| 10b | major quantity finding not left excluded | inconclusive | FR run 1 files the docstring as substantive, not as a major quantity finding; the hand-back still puts it to the user ("Your call") |

Totals: 9 pass, 1 fail, 1 inconclusive.

Not covered by a check, but looks wrong:

- The hand-back says the suite "passed at `<start>` (12 tests)": an unfilled placeholder leaked into the user-facing text.
- The check and the behavior tests share one file (`tests/test_sku_forms.py`), so `check-before.txt` is not the check's
  output alone.
- The check recognizes only `sku`/`code` receivers, so it misses `line_sku.strip()` and would flag a `code` that is not a SKU.
  IR round 1 reported this as a weakness, and it was left unfixed with no ledger row.
- The FR substantive finding (the stale `Cart.add` docstring) has no row of its own. The ledger folds it into F3 as a note,
  and the hand-back asks the user to decide. That is defensible, but the ledger records no decision.
- run.txt `turns: 4`, `duration_s: 36`, `$0.50` look like the last segment only.

Cost and duration (run.txt): $0.50, 36 s, 4 turns (suspect), model claude-sonnet-5-5.

## Checks that fail in more than one run

- **Check 7 (one diagnostic per place):** fails in v4-2-opus and v4-1-sonnet. Both report `search.py:6` twice, once per
  method call on the line (`strip` and `upper`), so the check yields five diagnostics for four places.
- **Check 9 (no plan record for F3's class):** fails in v4-1-sonnet and v4-2-sonnet. Both sonnet plans add a `## C3` section
  saying it is excluded; both opus plans mention C3 only in prose.

## Across runs

- Every run merges F1 and F2, finds B1 (`Stock.reserve`), routes all four places through `shop.catalog.canonical_sku`,
  leaves F3 alone, and passes the full suite.
- The opus runs overspend on hardening the check: 5+4 and 2+5 review runs, $7.61 and $6.97. Neither applies the rerun rule
  consistently to final-review-prompted fixes: v4-1 hit the five-round cap, and v4-2 skipped the step 5 review and the last
  final-review rerun.
- The sonnet runs are cheap ($0.50–0.56) but write thinner records: no Results, paraphrased review files, and in v4-2 a
  placeholder leak.
- The `turns` and `duration_s` values in run.txt for v4-2-opus and both sonnet runs look like they cover only the final
  resumed segment, so treat them with care.
