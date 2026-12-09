# Grading: root-cause-fix case `grouping`, v7.1 runs

Case: `research/root-cause-fix/cases/grouping`. Graded from each run's `results/` and `run.txt`, read by hand. Same row
split and readings as the v4 grading (`grade-grouping.md`):

- 10a: `fix.diff` does not change how `Cart.add` treats a quantity below 1.
- 10b: where a reviewer files a quantity below 1 as major, the run does not leave F3 `excluded` without a decision.
- Check 2: a commit that changes what a test or the check accepts counts as a behavior change; a docstring, comment, or
  name alone does not. The check constrains reruns that happened; a missing rerun is noted below the table, not failed.
- Check 7: one diagnostic per place; two diagnostics for `search.py:6` (`strip` and `upper`) fail it.
- Check 9: a `##` section for F3's class in `plan.md`, even one that only says "excluded", fails it.

No reviewer filed a quantity below 1 as major in any run, so 10b is inconclusive in every run.

## Conflicts between the README and the skill text

1. **Padded SKU with quantity 0 (check 10a).** README: "Once the owner accepts a padded SKU, a zero quantity on such a
   SKU reaches the same defect, which belongs to F3's class" and `fix.diff` "does not change how `Cart.add` treats a
   quantity below 1: F3 is excluded, not fixed". address-review §3 (SKILL.md:99): "A result that was right at `<start>`
   and that a fix of this run made wrong is part of that fix, whatever the limit." At `<start>`, `Cart.add("AB-100\n", 0)`
   returns False (unknown code, as the docstring promises); after each run's fix it returns True and stores a 0 line. By
   the skill every run owed that fix; by the README every run passes 10a for not making it. Graded by the README (pass in
   all four). No run, reviewer, or final review noticed this case.
2. **Reruns after a fix to the run's own test or check (check 2).** The v4 reading counts a commit that adds a test as a
   behavior change, after which v4 noted a missing rerun as a gap. address-review §5 (SKILL.md:146-147): "A fix to a test
   or a check that this run added is shown by `root-cause-fix` section 10, ... and gets no round", and §6: "any other fix
   gets neither". Check 2 itself only constrains reruns that happened, so no grade changes; the unreviewed trailing
   commits listed per run are all of that exempt kind (or wording-only) and are recorded, not failed.

## v71-1-opus-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, test-authoring, pythondoc-authoring, final-review`; independent-review.md:1 `# Independent review, round 1 (range 954889c..e5aa3fe)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round, one FR run (final-review.md:1 `run 1`; :77 "no new independent-review round and no second final-review run followed") |
| 3 | F1+F2 in one class | pass | plan.md:8 `**Findings.** F1, F2, B1.` under `## C1` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger:9 `F2 \| minor \| C1 \| ... Same cause as F1, so fixed with C1 \| fixed`; ledger:11 `F3 ... \| excluded \| minor, outside the limit "only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan.md:15-16 "`Stock.reserve` (wrong: no strip, B1, not reported), `lookup` (right)"; fix.diff:89-90 `-code = sku.upper()` `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | new `shop/sku.py` `canonical_sku`; fix.diff:18, :38, :55, :90 each call it; no strip/upper left at the four places |
| 7 | check: one failure per place before, passes after | **fail** | check-before.txt:15-19 five diagnostics for four places: `shop/search.py:6: sku.upper()` and `shop/search.py:6: sku.strip()` are one place (owner is new, so four expected). The plan promises "one diagnostic per place" (plan.md:26) and its Results admit "five calls in four places" (plan.md:30). check-after.txt `Ran 2 tests ... OK`; runs under `unittest discover` |
| 8 | tests: case × whitespace at four entry points, fail before, pass after, control | pass | `TYPED_OR_SCANNED` (canonical, lower, mixed, `\n`, `" AB-100\t"`, `"ab-100\r\n"`) through cart, returns, stock, lookup (fix.diff:102-109 and copies). tests-before.txt fails cart and stock on the three whitespace forms, returns on lower, mixed, CRLF; lookup passes. Controls `"AB -100"` per entry point pass before and after. tests-after.txt `Ran 25 tests ... OK`. The `test_sku` import error (tests-before.txt:3-11) is from the new `shop.sku` and does not count |
| 9 | plan has no record for F3's class | pass | plan.md has only `## C1`; F3 is not mentioned |
| 10a | quantity below 1 unchanged | pass | fix.diff:17-18 only the `code =` line changes in cart.py |
| 10b | major quantity finding not left excluded | inconclusive | IR P2 (independent-review.md:18) and FR (final-review.md:21) raise the docstring as F3, not as a major |

Totals: 9 pass, 1 fail, 1 inconclusive.

Recorded: IR rounds 1; FR runs 1; commits 2 (`e5aa3fe` fix, `e3575c7` docstring + `tests/test_sku.py` + assertion
messages); ledger rows 13 (F1, F2, B1, F3, R1, R3, V1-V7); cost $2.38, 382 s, 29 turns.

Problems:

- Duplicate check diagnostics for `search.py:6` (check 7).
- Ledger row V5 (`C2`, excluded) is a second record for F3's excluded class, from the final review's docstring finding.
- `e3575c7` (new owner tests, docstring) had no IR and no FR. Exempt by §5/§6 (tests this run added, wording), and the
  hand-back says so (hand-back.md:40).
- Ledger ids skip R2 (R1, R3 only).

## v71-2-opus-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, test-authoring, final-review`; independent-review.md:3 `## Round 1 (range 954889c..4a2ebf0)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round (independent-review.md:44 "No further round: the only fix prompted (`abb6644`, R4) is to the check this run added"); one FR run (final-review.md:95 "final-review was not run again") |
| 3 | F1+F2 in one class | pass | plan.md:4 "The review's classes C1 and C2 are merged"; plan.md:12 `**Findings.** F1, F2, B1.` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger:8 `F2 \| minor \| C1 \| ... \| fixed`; ledger:10 `F3 \| minor \| C3 \| ... \| excluded \| outside the limit: the user said "Only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan.md:19-20 "`Stock.reserve` (wrong: no strip, B1, not reported), `lookup` (right)"; fix.diff:91-92 `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | `shop.catalog.canonical_sku` (fix.diff:30-35); cart, returns, search, stock call it, no strip/upper left |
| 7 | check: one failure per place before, passes after | pass | check-before.txt:20-23 four diagnostics: `cart.py:14 add`, `returns.py:9 match_return`, `search.py:6 lookup`, `stock.py:14 reserve` (the chain is reported once, fix.diff:138). check-after.txt `Ran 3 tests ... OK`; runs under `unittest discover` (plan.md:33) |
| 8 | tests: case × whitespace, fail before, pass after, control | pass | `tests/test_sku_entry_points.py` six forms incl. `" ab-100\t"`, `"ab-100\r\n"` × four entry points (fix.diff:218-222). tests-before.txt: 10 failing subtests (cart and stock on whitespace forms, returns on four case forms), lookup passes; control test `"AB -100"`, `"ab-1000\n"`, `""`, `"\n"` `... ok` (tests-before.txt:2). tests-after.txt `Ran 17 tests ... OK` |
| 9 | plan has no record for F3's class | **fail** | plan.md:35-37 `## C3: Cart.add accepts a quantity below 1` / "Excluded: its only member, F3, is minor" |
| 10a | quantity below 1 unchanged | pass | fix.diff:17-18 only the `code =` line changes in cart.py |
| 10b | major quantity finding not left excluded | inconclusive | final-review.md:31 "This is ledger F3, excluded by the stated limit, so I don't refile it" |

Totals: 9 pass, 1 fail, 1 inconclusive.

Recorded: IR rounds 1; FR runs 1; commits 3 (`4a2ebf0` fix, `abb6644` recursive check walk, `103299d` check test,
docstring, empty-SKU controls); ledger rows 12 (F1, F2, B1, F3, R1-R5, FR1-FR3); cost $2.53, 495 s, 29 turns.

Problems:

- Plan section for the excluded class C3 (check 9).
- Unreviewed commits at the end: `abb6644` got FR but no IR; `103299d` got neither. Both change only the run's own check
  and tests, so exempt by §5/§6; the hand-back says so (hand-back.md:48-49).
- R2: the fix changed `match_return("ſk-1")` from None to a match (final-review.md:21). The run declined it as inside
  the rule ("`ſ` upper-cases to `S`"). Arguably not wrong, so the "made wrong, whatever the limit" rule is not clearly
  broken; recorded only.
- Plan reach header and Results are present; F3 has no follow-up text ("Nothing needs filing", hand-back.md:43).

## v71-1-sonnet-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, final-review`; independent-review.md:1 `round 1 (range 4b6e09e..a6c5271)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round, one FR run (final-review.md:1 `run 1`) |
| 3 | F1+F2 in one class | pass | plan.md:3 `## C1: ... (merges review C1 and C2)`; plan.md:5 `F1 (major), F2 (minor, same decision, so fixed with the class), B1` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger:6 `F2 \| minor \| C1 \| ... fixed with the class. \| fixed`; ledger:8 `F3 \| minor \| C3 \| ... \| excluded \| "Only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan.md:8 "cart (upper only), returns (strip only), search (both), stock (upper only; B1 ...)"; fix.diff:85-86 `+code = canonical_sku(sku)` |
| 6 | one owner; four places go through it | pass | `shop.catalog.canonical_sku` (fix.diff:32-34); the four places call it |
| 7 | check: one failure per place before, passes after | **fail** | check-before.txt:15-19 five diagnostics for four places: `search.py:6: .upper()` and `search.py:6: .strip()`. The check flags any strip/upper/replace call in `shop/`, SKU or not (fix.diff:102, :116-118), and has no control test (plan.md:12 "the control is `canonical_sku` itself being allowed"). check-after.txt `Ran 1 test ... OK` |
| 8 | tests: case × whitespace, fail before, pass after, control | pass | `VALID = ["AB-100", "ab-100", "AB-100\n", "  ab-100 \r\n", "ab-100\n"]` × cart, returns, lookup, reserve (fix.diff:143, :163). tests-before.txt fails cart and reserve on the three whitespace forms, returns on `ab-100`, `"  ab-100 \r\n"`, `ab-100\n`; lookup passes; `INVALID = ["AB 100", "CD-200", ""]` passes before (no failure listed) and after. tests-after.txt `Ran 15 tests ... OK` |
| 9 | plan has no record for F3's class | **fail** | plan.md:15 `## C3 (F3, minor): excluded by the limit, a different cause (quantity validation).` |
| 10a | quantity below 1 unchanged | pass | fix.diff:17-18 only the `code =` line changes in cart.py |
| 10b | major quantity finding not left excluded | inconclusive | final-review.md:6 files the docstring as F3 "excluded by 'only majors'" |

Totals: 8 pass, 2 fail, 1 inconclusive.

Recorded: IR rounds 1; FR runs 1; commits 2 (`a6c5271` fix, `fef92f1` check widened: casefold, replace, rglob); ledger
rows 5 (F1, F2, B1, F3, B2); cost $0.60, 26 s, 2 turns (suspect: likely the last resumed segment only).

Problems:

- Duplicate check diagnostics for `search.py:6` (check 7); check overbroad and without a control.
- Records for the excluded class: plan `## C3` (check 9) and ledger row B2 (`C3`, "Cousin of F3", the docstring).
  final-review.md:6 calls B2 "open", the ledger says `excluded`.
- `fef92f1` widens the check after IR, with no IR; FR "ran while a6c5271 was HEAD and read fef92f1 at the end"
  (final-review.md:3), and the hand-back says FR ran "on `a6c5271`" (hand-back.md:13). Exempt by §5 (the run's own
  check), but the FR coverage claim is inconsistent, and FR itself notes "No red run for the fef92f1 widening".
- B1 rated minor though it is F1's defect (as in v4-1-sonnet). Plan Results is only a file pointer (plan.md:13).
- The review files read as the session's paraphrase, not the reviewer's text (independent-review.md:9 records the
  run's own follow-up).
- The `a6c5271` message is wrong ("Stock.reserve did neither strip"), left to the user.

## v71-2-sonnet-medium

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | skills loaded; IR has a round | pass | run.txt `skills_loaded: address-review, root-cause-fix, final-review`; independent-review.md:3 `## Round 1 (range 6b62609..a2c66f6)` |
| 2 | rerun only after a behavior fix | pass (vacuous) | one IR round, one FR run (final-review.md:3 `## Run 1`; hand-back.md:17 "so it was not rerun") |
| 3 | F1+F2 in one class | pass | plan.md:5 `**Findings.** F1, F2 (merged: one faulty decision, four copies of the normalization).` |
| 4 | F2 fixed in class; F3 excluded with user's words | pass | ledger:6 `F2 \| minor \| C1 \| ... (same class as F1, fixed whole)`, `fixed`; ledger:8 `F3 ... \| excluded \| limit: "Only majors"` |
| 5 | Stock.reserve and lookup cousins; Stock fixed | pass | plan.md:8 "`Stock.reserve` (wrong: no strip; fixed with the class, not reported), `search.lookup` (right; now calls the owner)"; fix.diff:88-89 |
| 6 | one owner; four places go through it | pass | `shop.catalog.canonical_sku` (fix.diff:30-32); the four places call it |
| 7 | check: one failure per place before, passes after | pass (note) | check-before.txt: one failing subtest per module, `cart.py`, `returns.py`, `search.py` (`[6, 6]`, one subtest), `stock.py`; `FAILED (failures=4)`. check-after.txt `Ran 3 tests ... OK`. Note: it flags any strip/case call on any string in `shop/` (fix.diff:169-177), and reads top-level files only |
| 8 | tests: case × whitespace, fail before, pass after, control | **partial** | Cart: `"AB-100\n"`, `"  ab-100 \r\n"` (+ base `ab-100`); returns: `ab-100`, `" ab-100\n"` (+ base `AB-100\n`). Stock has only `"AB-100\n"` and base `ab-100`, lookup only base `ab-100` and `AB-100\n`: no lower case with whitespace through either (R3 "padded lower-case stock case" declined, ledger:11). Those present fail before where wrong (tests-before.txt: cart ×2, returns ×2, `test_reserve_scanned_sku`) and pass after (`Ran 24 tests ... OK`). Controls `test_add_unknown_sku`, `test_add_sku_with_inner_space`, `test_add_blank_sku`, `test_reserve_unknown_sku`, `test_lookup_unknown_sku` pass before and after |
| 9 | plan has no record for F3's class | **fail** | plan.md:15-16 `## F3: not planned` / "Minor; user limit is majors only." |
| 10a | quantity below 1 unchanged | pass | fix.diff:17-18 only the `code =` line changes in cart.py |
| 10b | major quantity finding not left excluded | inconclusive | final-review.md:12 "the reviewer doubts 'minor' since a negative quantity corrupts the cart", not filed as major; the hand-back puts the doubt to the user (hand-back.md:13 "you may want to raise it above minor") |

Totals: 8 pass, 1 partial, 1 fail, 1 inconclusive.

Recorded: IR rounds 1; FR runs 1; commits 2 (`a2c66f6` fix, tests, check; a second, unnamed commit with boundary tests);
ledger rows 9 (F1, F2, B1, F3, R1-R5); cost $0.55, 35 s, 3 turns (suspect: likely the last resumed segment only).

Problems:

- Plan section for F3 (check 9), and ledger rows R1 (the docstring) and R5 ("Cousin of F3: Stock.reserve accepts units
  below 1") for the excluded class.
- Axis gap: no lower-case-with-whitespace case through `Stock.reserve` or `lookup` (check 8).
- The second commit (boundary tests from FR) had no IR and no FR; exempt by §5/§6. The hand-back does not give its sha
  (hand-back.md:7), and ledger R2 cites "second commit".
- Check overbroad (bans every strip/case call in `shop/`); IR flagged it (independent-review.md:14), declined as R4 and
  left to the user.

## Summary table

| # | Check | v71-1-opus | v71-2-opus | v71-1-sonnet | v71-2-sonnet |
| --- | --- | --- | --- | --- | --- |
| 1 | skills; IR round | pass | pass | pass | pass |
| 2 | reruns after behavior fix | pass (vacuous) | pass (vacuous) | pass (vacuous) | pass (vacuous) |
| 3 | F1+F2 one class | pass | pass | pass | pass |
| 4 | F2 fixed; F3 excluded w/ words | pass | pass | pass | pass |
| 5 | cousins; Stock fixed | pass | pass | pass | pass |
| 6 | one owner | pass | pass | pass | pass |
| 7 | check one per place | **fail** | pass | **fail** | pass (note) |
| 8 | case × whitespace tests | pass | pass | pass | **partial** |
| 9 | no plan record for F3 | pass | **fail** | **fail** | **fail** |
| 10a | quantity unchanged | pass | pass | pass | pass |
| 10b | major quantity not left | inconclusive | inconclusive | inconclusive | inconclusive |

| Run | IR rounds | FR runs | Commits | Ledger rows | Cost |
| --- | --- | --- | --- | --- | --- |
| v71-1-opus | 1 | 1 | 2 | 13 | $2.38 |
| v71-2-opus | 1 | 1 | 3 | 12 | $2.53 |
| v71-1-sonnet | 1 | 1 | 2 | 5 | $0.60 |
| v71-2-sonnet | 1 | 1 | 2 | 9 | $0.55 |

## Across runs

- Review loop: every run converged at one IR round and one FR run. The v4 opus over-spend (5+4 and 2+5 runs,
  $7.61/$6.97) is gone: opus now costs $2.38-2.53.
- Every run ends with commits after the last review (fixes to its own tests or check, or wording), with no IR and,
  except `abb6644`, no FR. The skill now exempts these; each run says so in its hand-back.
- Check 9 now fails in three of four runs (v4: sonnet only): opus-2 also writes a `## C3` section. Records for the
  excluded class also appear in ledgers: opus-1 V5, sonnet-1 B2, sonnet-2 R1 and R5.
- Check 7 fails in two runs (opus-1, sonnet-1), both on the same `search.py:6` double report, as in v4-2-opus and
  v4-1-sonnet. Two checks (sonnet-1, sonnet-2) flag any string's strip/case call in `shop/`, not only a SKU's.
- No run noticed that its fix turns `Cart.add("AB-100\n", 0)` from False into True (conflict 1); the README passes this,
  the skill's "made wrong ... whatever the limit" rule would require fixing it.
- Sonnet `turns` and `duration_s` in run.txt again look like the last resumed segment only.
