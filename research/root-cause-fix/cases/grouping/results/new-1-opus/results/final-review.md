# Final review

A fresh subagent ran `final-review` over `review-base..HEAD`, with the task statement and the ledger as its task. It ran
twice.

## Run 1 (before the squash; HEAD was 6d66f98 plus a rewrap of the guard's docstring)

The review found three substantive problems, none of them a defect in shipped behavior. All 24 tests pass at HEAD. On your question B: the class A rule is held in one place, and the entry-point test covers all the combinations you listed.

### Ledger rows (A)

| Id | Answer | Evidence |
| --- | --- | --- |
| F1 | Fixed | `shop/cart.py:16` `code = canonical_sku(sku)`; `SkuEntryPointsTest.test_accepts_typed_and_scanned_forms`, subtest (Cart.add, `"AB-100\n"`) |
| F2 | Fixed | `shop/returns.py:11`; same test, subtest (match_return, `"ab-100"`). This is a minor fixed together with major F1 because they share a cause, which is in line with "Only majors". |
| B1 | Fixed | `shop/stock.py:16`; same test, subtest (Stock.reserve, `"AB-100\n"`) |
| F3 | Excluded ("Only majors.") | `Cart.add` still adds a quantity of 0. |
| R2.1 | Excluded ("Only majors.") | The false docstring sentence is still at `shop/cart.py:14`, as the ledger says. |
| R5.2 | Excluded ("Only majors.") | `shop/stock.py:14` |
| R1.1 | Fixed | `test_flags_unbound_str_method_on_sku_parameter`; the guard's docstring now states its reach. Some of the reach it states has no test (S2). |
| R1.2 | Disputed, checkable | `git grep -n 'sku' HEAD -- shop` shows only four functions that take a SKU as typed or scanned. `Catalog.get` and the `Stock` levels are documented as canonical-only. |
| R1.3 | Disputed, checkable | Matches root-cause-fix §8, third bullet: an earlier test stays where the new code gives the same result. The suite is green. |
| R2.2 | Fixed | `test_flags_positional_only_sku_parameter`, `test_flags_owner_name_in_other_file` |
| R3.1 | Fixed | `test_flags_lambda`; the docstring lists what is out of reach. |
| R3.2 | Fixed | The docstring names `sku.replace(" ", "")` as out of reach. If such a replace existed, the REJECTED row `"AB -100"` would be accepted and fail. |
| R3.3 | Fixed | `test_flags_method_named_like_owner_in_owner_file` |
| R4.1 | Fixed in the docstring | The sentence matches the `while` loop at `tests/test_sku_owner.py:45`, but no test pins what it claims (S2). |
| R4.2 | Disputed, checkable | Scratch run: a nested `def b(sku)` inside `def a(sku)` gives `['x.py:3 a', 'x.py:3 b']`. The call is flagged either way, so only the message repeats. |
| R5.1 | Fixed by a hunk, with no test | `SHOP.rglob` at `tests/test_sku_owner.py:55`. The only evidence is a scratch run that was then deleted (S2). |

Every row has one of the four answers, so there is no ledger finding.

### Class A (B)

- **Does any place outside the owner still decide the property?** No. `git grep -n -iE 'upper|lower|strip|casefold' HEAD -- shop` finds only `shop/catalog.py:9`, inside `canonical_sku`. Its four callers are `cart.py:16`, `returns.py:11`, `stock.py:16` and `search.py:8`.
- **Does a test cover the combinations rather than only the reported inputs?** Yes. `tests/test_sku_entry_points.py` runs the 4 entry points × 5 accepted forms (`ACCEPTED`), and the same 4 × the 3 controls: dropped hyphen, inner space, another SKU (`REJECTED`). That is 32 subtests.

### Form

**Item 1: comments consistent with the code and with each other.** The drift script handles only Java, Kotlin, Groovy and Scala, so it printed nothing. I read every added docstring by hand.
- **S1 (substantive, wording).** `shop/catalog.py:5`: "Return a SKU as staff type it or the scanner sends it in its canonical form, such as "AB-100"." It reads as though the scanner sends the canonical form, which is the opposite of the reason the function exists. Request: "Return the canonical form of a SKU, such as "AB-100", given as staff type it or the scanner sends it."
- **T1 (taste).** `tests/test_sku_owner.py:22` "each case or whitespace call" is a compressed noun phrase. A clearer version: "each call that changes the letter case of a SKU parameter or strips its whitespace".
- **T2 (taste).** "owner" (`OWNER`, `test_ignores_owner`, the file name `test_sku_owner.py`) is defined only by `OWNER = "canonical_sku"`. One line in the module docstring would define it.
- **T3 (taste).** `tests/test_sku_entry_points.py:12` "Only surrounding whitespace and letter case go": "are dropped" reads more clearly than "go".
- The false `Cart.add` and `Stock.reserve` docstring sentences are excluded by the ledger (R2.1, R5.2).

**Item 2: claimed cases covered.**
- The task statement and the commit message of 85a4e6b are covered by `test_accepts_typed_and_scanned_forms`. No command lines were added.
- **S2 (substantive).** The guard's docstring (`tests/test_sku_owner.py:1-8`) claims cases no test exercises. In a scratch copy I made three mutations at once, and the suite stayed green (OK):
  - limit the chain walk to `FORM_METHODS` (line 45);
  - drop `p.endswith("_sku")` (line 36);
  - change `rglob` to `glob` (line 55).

  So these have no test: the docstring's own example `sku.replace("-", "").upper()`, a parameter such as `raw_sku`, and the subpackage walk from R5.1. Request: add `test_flags_non_form_call_in_chain` and `test_flags_suffixed_sku_parameter`, and a subpackage test. For the last one, move the file walk into a helper that takes a root, and run it on a temporary tree that has `shop/pos/scan.py`.
- **S3 (substantive).** The commit message of 85a4e6b says "a guard test fails on a SKU normalized anywhere else". The guard's own docstring lists what it cannot see: a local variable, another name, a subscript, `or`. Request: when squashing or writing the PR description, reword it to the guard's stated reach.

**Item 3: boundaries, partitions, and the negative control.**
- **S4 (substantive).** No test covers the empty SKU or a whitespace-only one. `canonical_sku("   ")` returns `""`, and all four entry points reject it today. Request: add `""` and `"   "` to `REJECTED`.
- The control (the canonical form `"AB-100"`, and the `REJECTED` rows) is present. Nothing is persisted, so the change meets no earlier saved data. No mechanism or limit was replaced.

**Item 3a: level, placement, and the environment.**
- All tests run in one process, at the level of the entry points.
- **T4 (taste).** `test_cart_line_uses_canonical_sku` could sit in `CartTest`, beside its fixture.

**Item 4: names by content, not by position.** None. The subtests are named by entry point and SKU.

**Item 5: the failure report.**
- **T5 (taste).** `assertTrue(self.cart.add(...))` in `tests/test_cart.py:12,16` and `assertTrue(stock.reserve(...))` in `tests/test_stock.py:9,13` carry no message, so a failure prints only "False is not true". The table tests do print the entry point and the SKU.

**Item 6: what the writer says it verified.**
- `results/check-before.txt` shows the guard failing at review-head on 5 call sites, and `results/check-after.txt` shows it green.
- No red run on the base commit is stated for `test_sku_entry_points`. R5.1's evidence is a scratch run nobody can repeat.

**Item 7: siblings of the change.** None. `canonical_sku` has 4 callers and all are covered. `Catalog.get`, `Catalog(items)`, `Stock(levels)` and `order_lines` are documented to take canonical SKUs, so the defect does not apply to them.

### Index (substantive, then taste; no churn)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the first sentence of `canonical_sku` reads as if the scanner sends the canonical form | Substantive | `shop/catalog.py:5` | 1 |
| S2: the chain through other methods, the `_sku` suffix and the subpackage walk are claimed with no test (the mutations survive) | Substantive | `tests/test_sku_owner.py:36,45,55` | 2 |
| S3: the commit message claims more reach for the guard than it has | Substantive | commit 85a4e6b | 2 |
| S4: no empty or whitespace-only SKU in `REJECTED` | Substantive | `tests/test_sku_entry_points.py:13` | 3 |
| T1: "case or whitespace call" | Taste | `tests/test_sku_owner.py:22` | 1 |
| T2: "owner" is never defined in prose | Taste | `tests/test_sku_owner.py` | 1 |
| T3: "go" for "are dropped" | Taste | `tests/test_sku_entry_points.py:12` | 1 |
| T4: the cart-line test sits outside `CartTest` | Taste | `tests/test_sku_entry_points.py:52` | 3a |
| T5: bare `assertTrue` on a method's result | Taste | `tests/test_cart.py:12,16`, `tests/test_stock.py:9,13` | 5 |

I left the repository untouched; the mutations ran in a scratch copy outside it.

Disposition: S1–S4 fixed (ledger rows FR.S1–FR.S4); T1 and T3 applied with them; T2, T4, T5 left as taste.

## Run 2 (HEAD a06bf76, after the squash)

I ran the `final-review` form over `git diff review-base HEAD` (commits 04911aa and a06bf76). It finds no substantive findings and one taste finding. Every ledger row is fixed, excluded by your limit, or disputed with evidence you can check. Class A has a single owner, `canonical_sku`, and a test covers its combinations, not only the reported inputs.

**Previous report (the ledger's FR rows).** All four hold:

| Finding | Status | Evidence |
| --- | --- | --- |
| FR.S1 | holds | The first sentence at `shop/catalog.py:5` now says the function returns the canonical form of a SKU "as staff type it or the scanner sends it". |
| FR.S2 | holds | I mutated a scratch copy three ways: turned off the chain walk, dropped `_sku`, replaced `rglob` with `glob`. The suite failed every time (2, 1 and 1 failures). |
| FR.S3 | holds | The a06bf76 message no longer claims more than the guard does. It mentions only parameters named `sku`, while the guard also checks `*_sku` parameters and lambdas. It says the docstring lists the forms the guard cannot see. |
| FR.S4 | holds | `""` and `"   "` are in `REJECTED` at `tests/test_sku_entry_points.py:14`. |

**A. Ledger rows**

| Row | Answer | Evidence |
| --- | --- | --- |
| F1 | fixed | The `shop/cart.py:16` hunk calls `canonical_sku`. On review-head, `Cart.add` fails for `"AB-100\n"`, `"  AB-100 "` and `"aB-100\r\n"`. |
| F2 | fixed | The `shop/returns.py:11` hunk. On review-head, `match_return` fails for `"ab-100"` and `"aB-100\r\n"`. |
| B1 | fixed | The `shop/stock.py:16` hunk. On review-head, `Stock.reserve` fails for the newline, spaces and CRLF forms. |
| F3 | excluded ("Only majors.") | Note that the false sentence ships in this diff: `shop/cart.py:14` says "Returns False … for a quantity below 1", and the code does not check the quantity. |
| R2.1 | excluded | Same defect as F3. |
| R5.2 | excluded | Same class as F3. |
| R1.1 | fixed | `test_flags_unbound_str_method_on_sku_parameter`, and the docstring at `tests/test_sku_owner.py:1-8`. |
| R2.2 | fixed | `test_flags_positional_only_sku_parameter`, `test_flags_owner_name_in_other_file`. |
| R3.1 | fixed | `test_flags_lambda`, and the docstring names subscripts and `or` as out of reach. |
| R3.2 | fixed | The docstring names `sku.replace(" ", "")` as out of reach. The `"AB -100"` and `"AB100"` rejected rows would catch such a `replace` at an entry point. |
| R3.3 | fixed | `test_flags_method_named_like_owner_in_owner_file`. |
| R4.1 | fixed | The docstring says "chained method calls of any name" and lists `*` as out of reach. |
| R5.1 | fixed | `rglob`, `test_flags_subpackage`, and the `glob` mutation fails the suite. |
| R1.2 | disputed, holds | Searching `shop` for `def .*sku` finds `Cart.add`, `match_return`, `Stock.reserve`, `lookup`, `Catalog.get` (its contract is a canonical SKU) and the owner. That is the four the task names plus two that are not entry points. |
| R1.3 | disputed, holds | `.claude/skills/root-cause-fix/SKILL.md:109` keeps a per-site test whose result does not change. |
| R4.2 | disputed, holds | Only the message repeats. The guard still fails on the call. |

None of the rows is left without one of the four answers.

**B. Class A**
- **Any place outside the layer still deciding the property? No.** Searching `shop` for `upper|lower|strip|casefold` finds them only inside `canonical_sku` (`shop/catalog.py:9`). All four entry points call it. `Catalog.get`, `Stock` levels and `order_lines` take SKUs that are already canonical, as their docstrings say. `test_no_sku_form_outside_owner` enforces this.
- **Does a test cover the combinations? Yes.** `SkuEntryPointsTest` crosses the 4 entry points with the 5 accepted forms (canonical, lower case, `\n`, surrounding spaces, `aB-100\r\n`) and with 5 controls (`AB100`, `AB -100`, `CD-200`, `""`, `"   "`). Each case runs in its own subTest and names its entry point and SKU. With these tests on review-head, 8 accepted cases, `test_cart_line_uses_canonical_sku` and the guard failed (10 failures). On HEAD all 27 tests pass.

**The form**
1. **Comments consistent with the code and with each other:** none beyond the excluded `Cart.add` sentence. I read every added docstring, the module docstring of `test_sku_owner.py` against its code (the `str` argument, the chain walk, positional-only and keyword-only parameters, vararg not covered), and the `REJECTED` comment. The change coins no term: "canonical form" is already in the base `Catalog` docstring.
   - Taste: `shop/search.py:1` says "a person types or a scanner sends", while the other docstrings say "staff type it or the scanner sends it". Both are correct.
2. **Claimed cases covered:** none missing. "Any letter case" is covered by `ab-100` and `aB-…`, "surrounding whitespace" by the spaces case, and "the scanner appends a newline" by `\n` and `\r\n`. All four entry points are in `test_accepts_typed_and_scanned_forms`. The commit message's guard claims are covered by the `test_flags_*` tests. No hunk goes beyond what the commits claim, and no command is documented.
3. **Boundaries, partitions, and the negative control:** none. Empty, blank, a dropped hyphen, an inner space and another SKU are all present, and the canonical form is the control that passes on review-head.
4. **Level, placement, and the environment:** none. The tests are in-process, and the per-unit tests sit in each unit's own file.
5. **Names by content, not by position:** none. The subTest ids are the entry-point name and the SKU.
6. **The failure report:** none. Every `assertTrue`/`assertFalse` carries a message with `{name}` and `{sku!r}`, and the guard tests use `assertEqual` on lists.
7. **What the writer says it verified:** the ledger gives the mutation results (FR.S2, R5.1). It does not state a run of the entry-point table on review-head; I checked that one myself (10 failures, above).
8. **Siblings of the change:** none. `canonical_sku` has 4 callers, all of them entry points. `Catalog.get` is not an entry point.

**Findings, sorted**
- Substantive: none.
- Taste: the `shop/search.py:1` wording.
- Churn: none.

The comment-drift script (`.claude/skills/final-review/scripts/comment-drift.py`) parses only Java, Kotlin, Groovy and Scala, so it printed nothing for this Python change. I read every docstring by hand instead.
