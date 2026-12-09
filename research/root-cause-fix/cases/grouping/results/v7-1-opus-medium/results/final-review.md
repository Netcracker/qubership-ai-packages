# Final review

## Run 1 (range `review-head..HEAD` at `819d566`)

I changed nothing in the repository. The suite passes at HEAD (22 tests). I loaded no other skills, but the findings below are checked against the code. The drift script printed nothing for this range, so I did the item 1 pass on the four entry points and `canonical_sku` by hand.

### Ledger rows this run wrote or changed

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F1 | fixed | **Yes.** `test_add_scanned_sku` fails at review-head with "False is not true" (`results/tests-before.txt`) and passes at HEAD. The check flags `shop/cart.py:14` before the fix and passes after (`results/check-before.txt`, `results/check-after.txt`). |
| F2 | fixed | **Yes.** `test_match_lowercase_sku` and `test_match_lowercase_scanned_sku` fail at review-head and pass now. F2 is minor in `review.json`, where it has its own class (C2). The plan moved it into C1 by root cause, and that is how a minor finding got fixed under "only majors". The move holds up: once `match_return` calls the shared owner, F2 is fixed by construction. One side effect: the plan's "C2" is now F3's class, while `review.json`'s C2 is F2. That is a taste point, noted below. |
| B1 | fixed | **Yes.** `test_reserve_scanned_sku` fails at review-head and passes now. The check flags `shop/stock.py:14` before the fix. |
| F3 | excluded | **Yes.** The ledger says the wrong result was reproduced. Its class has no major member, and the user said "only majors". The `Cart.add` docstring sentence it concerns is still false (item 1); this row tracks it, so I do not file it again. |
| F4 | declined | **Yes.** `results/independent-review.md` ran 9 input forms through all four entry points and found them right at HEAD. Each entry point's own tests plus `CanonicalSkuTest` cover the combined form. |
| F5 | declined | **Yes, for the code.** I confirmed that no member uses the alias or `str.upper(sku)` forms, and that the check misses both. `plan.md` states what the check matches. The commit message, however, claims more than the check does; that is filed under item 2. |

No row is `open`.

### Item 1: comments consistent with the code and with each other
- **`canonical_sku` docstring, `shop/catalog.py:7`: the example breaks when rendered.** The docstring is not raw, so `" ab-100\n"` holds a real newline. `help(canonical_sku)` prints `so " ab-100` and then `" becomes "AB-100".` on the next line. A reader of the rendered docstring cannot see that the input ends in a newline, which is exactly the scanner case the example is there to show. Request: make the docstring raw (`r"""`) or write `\\n`. **Substantive.**
- `Cart.add`, `shop/cart.py:14`: "Returns False, and adds nothing, for … a quantity below 1" is false. F3 tracks this and it was excluded by the user, so it is not filed again.
- The other docstrings (`match_return`, `lookup`, `Stock.reserve`, `sku_normalizations`) are still true of the code. "Canonical" already had a source at the base (the `Catalog` docstring), so the change coins no term. No comment narrates the change.

### Item 2: claimed cases covered
- Cart: lower case → `test_add_lowercase_sku`; scanner newline → `test_add_scanned_sku`.
- Returns: lower case → `test_match_lowercase_sku`; newline → `test_match_scanned_sku`; both → `test_match_lowercase_scanned_sku`.
- Stock: lower case → `test_reserve_lowercase_sku`; newline → `test_reserve_scanned_sku`.
- Lookup: lower case → `test_lookup_lowercase_sku`; newline → `test_lookup_scanned_sku`.
- Spaces, tab and CRLF → `CanonicalSkuTest.test_case_and_surrounding_whitespace_are_normalized`.
- **The commit message and the check's test name claim more than the check does.** The commit message says "A test fails when code under shop/ changes the case or the whitespace of a SKU anywhere else". The test name `test_only_canonical_sku_changes_the_case_or_whitespace_of_a_sku` (`tests/test_sku_canonical_owner.py:40`) promises the same.
  - Concrete failure: `def f(sku): code = sku; return code.strip()` and `str.upper(sku)` both return `[]` from `sku_normalizations`. I ran both. Methods outside the set, such as `replace` and `split`, are not flagged either.
  - Request: narrow the commit message and the test name to what is matched ("a case or whitespace method called on an expression that names a SKU"), or widen the check.
  - **Substantive.**
- The change has no hunks outside the claim, and adds no commands.

### Item 3: boundaries, partitions, and the negative control
- Inner characters have controls: `test_add_sku_with_an_inner_space_is_unknown`, `test_sku_without_its_hyphen_matches_nothing` and `test_inner_characters_are_kept`. The check has its own control, `test_a_product_name_may_be_stripped`.
- **The empty and whitespace-only SKU is never tested.** A bare `"\n"` from the scanner is an example. `canonical_sku("\n")` returns `""`, and `Cart.add("\n")` returns False only because the catalog happens to have no `""` key. Nothing pins that behavior, for `canonical_sku` or for any entry point. Request: a `canonical_sku("\n") == ""` case, plus one entry-point case such as `Cart.add("\n")` being False with the lines left `{}`. **Substantive.**
- There is no earlier persisted state to meet. The constructor inputs (catalog items, stock levels, order lines) are canonical by their documented contract.

### Item 3a: level, placement, and the environment
None. The tests are in-process unit tests, and each sits beside its unit's existing tests. The check lives in its own file, which fits a test that scans all of `shop/`.

### Item 4: names by content, not by position
None. All test names and subtest ids are by content.

### Item 5: the failure report
The new `assertTrue`/`assertFalse` calls on `add` and `reserve` have no message, so a failure prints only "False is not true". This follows the files' existing style. **Taste.** The check's `assertEqual(found, [], …)` prints the flagged places.

### Item 6: what the writer says it verified
The writer states the red runs: `results/tests-before.txt`, `results/check-before.txt` and the independent review. These files are git-ignored (they are listed in `.git/info/exclude`), so they are not part of the commit.

### Item 7: siblings of the change
None. `canonical_sku` has four callers, `Cart.add`, `match_return`, `Stock.reserve` and `lookup`, which are the four entry points the task names. The other functions that take a SKU (`Catalog.get`, `Stock.__init__`, the order lines given to `match_return`) take canonical SKUs by their documented contract. Their sibling statement in the `Catalog` docstring agrees with `canonical_sku`'s definition.

### Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `\n` in the `canonical_sku` docstring renders as a real line break | Substantive | `shop/catalog.py:7` | 1 |
| The commit message and the check's test name claim more than the check catches | Substantive | `tests/test_sku_canonical_owner.py:40`, commit 819d566 | 2 |
| No test for an empty or whitespace-only SKU | Substantive | `tests/test_catalog.py:16`, `tests/test_cart.py` | 3 |
| Boolean assertions with no message | Taste | `tests/test_cart.py:23`, `tests/test_stock.py:16` | 5 |
| The plan's class ids collide with `review.json`'s (C2 means F2 there and F3 here) | Taste | `.git/address-review/1/address-ledger.md` | ledger |

The drift script (`.claude/skills/final-review/scripts/comment-drift.py`) printed nothing for this range, so item 1 rests on the manual pass.

**What became of them:** the three substantive findings became ledger rows F6, F7, and F8, and all three were fixed in `b55d1e7`. The commit message of `819d566` was not reworded, because this run does not rewrite history; it is left for the user. The taste findings were left as they are.

## Run 2 (range `819d566..HEAD` at `b55d1e7`)

Two of the three Run 1 findings are resolved (F6, F8). F7 still has one substantive finding: the renamed test still promises more than the check catches. I changed nothing in the repository. The suite passes at HEAD (24 tests). The drift script printed nothing for this range, even though the `canonical_sku` docstring changed, so I checked item 1 by hand.

### Run 1 substantive findings

| Run 1 finding | Verdict | Evidence |
| --- | --- | --- |
| The `\n` in the `canonical_sku` docstring renders as a real line break (`shop/catalog.py:7`) | **holds** | The docstring is now raw (`r"""`). `help(shop.catalog.canonical_sku)` prints `so " ab-100\n" becomes "AB-100".` on one line. |
| The commit message and the check's test name claim more than the check catches | **reshaped** (test name), **declined** (commit message) | The commit message of `819d566` is unchanged. The user's "no history rewrite" covers that, and the ledger says so. The new name still promises more than the check catches; this is refiled below as finding A. |
| No test for an empty or whitespace-only SKU | **holds** | `tests/test_catalog.py:26` `test_whitespace_alone_becomes_empty` and `tests/test_cart.py:19` `test_add_whitespace_alone_is_unknown` were added, as Run 1 requested. |

### Ledger rows this commit wrote or changed

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F6 | fixed | **Yes.** The `r"""` prefix is in `b55d1e7`, and `help()` output now shows the `\n`. |
| F7 | fixed | **No.** It has two halves. The commit-message half is not fixed, which the evidence column itself admits, so the status should say so (for example "partly fixed; message declined: no history rewrite"). The test-name half is not fixed either (finding A). The row records `C3`'s rule as "says … what the check matches". It paraphrases the new name as "such method calls on an expression that names a SKU", but the committed name drops "names". |
| F8 | fixed | **Yes.** Both tests exist and pass. The ledger says they pass at both revisions because no behavior was wrong, and that is accurate for a missing-test finding. |

No row is `open`.

### Item 1: comments consistent with the code and with each other
None. The only changed comment is the `canonical_sku` docstring, which only gained the `r` prefix. Its sentences are still true of `sku.strip().upper()`, and inside a raw string the `\n` now reads as the two characters the scanner case needs. The `Catalog` docstring and the four entry-point docstrings say the same thing about canonical SKUs. Nothing narrates the change, and no term is coined. The `Cart.add` sentence about "a quantity below 1" is still false, but F3 tracks that (excluded by the user), so it is not refiled.

### Item 2: claimed cases covered
- The commit message's three claims are covered:
  - Raw docstring: the `help()` output above.
  - Renamed owner test: `tests/test_sku_canonical_owner.py:40`.
  - Whitespace alone: `test_whitespace_alone_becomes_empty` and `test_add_whitespace_alone_is_unknown`.
- The task statement's cases are covered as in Run 1, and this commit adds a bare scanner newline to them.
- **Finding A (substantive), `tests/test_sku_canonical_owner.py:40`: the test name `test_no_case_or_whitespace_method_is_called_on_a_sku_outside_canonical_sku` still promises a case its body does not exercise.**
  - "Called on a SKU" reads as any SKU value. The check only flags a receiver that contains an identifier with `sku` in it (the docstring at `:11-13` says so, but the name does not).
  - Concrete failure, which I ran: `sku_normalizations("def f(sku):\n    code = sku\n    return code.strip()\n", "x")` returns `[]`, and so does `def f(sku): return str.upper(sku)`. If either were added to `shop/`, it would strip or upper-case a SKU outside `canonical_sku`, and the test whose name says that cannot happen would stay green.
  - Request: put back the qualifier the ledger itself uses, for example `test_no_case_or_whitespace_method_is_called_on_an_expression_naming_a_sku_outside_canonical_sku`, or a shorter name plus a one-line docstring that says what counts as naming a SKU. Then set F7's status to match.
- No hunk lies outside the claim, and the change adds no commands.

### Item 3: boundaries, partitions, and the negative control
None new. This commit adds the empty partition (`" \n"` gives `""`) at the owner, plus one entry-point case. The inner-character controls from Run 1 still stand. No earlier state is involved.

### Item 3a: level, placement, and the environment
None. Both new tests are in-process and sit in the existing `CanonicalSkuTest` and `CartTest` classes, next to their siblings.

### Item 4: names by content, not by position
None. The new and renamed test names describe what they test.

### Item 5: the failure report
`test_add_whitespace_alone_is_unknown` uses `assertFalse` with no message, which follows the file's existing style. **Taste**, as in Run 1. Both `assertEqual` calls print their values.

### Item 6: what the writer says it verified
The ledger says the F8 tests pass at both revisions. It gives no red run and no mutation verdict for them. `test_whitespace_alone_becomes_empty` would fail if `canonical_sku` stopped stripping. `test_add_whitespace_alone_is_unknown` would stay green under that mutation too, because `"\n"` is not a catalog key either, so it only pins today's behavior. No proof that these tests can fail is stated. I am noting this, not filing it.

### Item 7: siblings of the change
None. The old test name still appears only in historical reports (`results/independent-review.md:40`, `results/final-review.md:31`), and they should keep it. `canonical_sku` still has four callers, the four entry points. Returns, stock and lookup have no whitespace-alone test, but Run 1 asked for one entry-point case and they all route through the owner, which is tested.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A: the renamed check test still says "called on a sku", but aliases and `str.upper(sku)` pass unflagged | Substantive | `tests/test_sku_canonical_owner.py:40` | 2 |
| F7 is marked `fixed` while its own evidence leaves the commit-message half undone and the name half is not fixed | Substantive | `.git/address-review/1/address-ledger.md:15` | ledger |
| `assertFalse` with no message | Taste | `tests/test_cart.py:20` | 5 |

Churn: none.

The drift script printed nothing for `819d566..HEAD`, even though `canonical_sku`'s docstring changed, so item 1 rests on the manual pass.

**What became of them:** for finding A, `d6dd9a4` renamed the test to `test_no_case_or_whitespace_method_is_called_on_an_expression_naming_a_sku_outside_canonical_sku`. For the F7 ledger finding, F7 now covers only the test name. The commit-message part moved to F9, which is `answered`: rewording a commit is left to the user. The taste finding was left as it is.

## Run 3 (range `b55d1e7..HEAD` at `d6dd9a4`)

I ran the final-review form on `b55d1e7..HEAD` (commit `d6dd9a4`), using `review-head..b55d1e7` as context. I changed nothing in the repository. The suite passes at HEAD (24 tests). The drift script returned nothing for this range, which fits: the commit only renames a test method that has no docstring.

### Run 2 substantive findings

| Run 2 finding | Verdict | Evidence |
| --- | --- | --- |
| A: the renamed check test says "called on a sku", but aliases and `str.upper(sku)` pass unflagged (`tests/test_sku_canonical_owner.py:40`) | **holds** for the receiver claim | The name is now `test_no_case_or_whitespace_method_is_called_on_an_expression_naming_a_sku_outside_canonical_sku`, the wording Run 2 asked for. It matches the rule at `:13` and the plan's C1 *Check*. An alias (`code = sku; code.strip()`) is not an expression that names a SKU, so the name no longer promises that case. Whether `str.upper(sku)` is now excluded is open to two readings (taste, below). Running the name against the body turned up a separate gap (finding B, below). |
| F7 marked `fixed` while its own evidence left the commit-message half undone | **holds** | F7 now covers only the test name. The commit-message claim was split off into F9 (`answered`). |

### Ledger rows this commit wrote or changed

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F7 | fixed | **Yes.** The row's claim is the receiver mismatch (aliases, `str.upper(sku)`). `d6dd9a4` gives the name the receiver qualifier that `:13` defines, and `git grep` finds the name only at `:40` and in the results files. Finding B is a different mismatch, about the method set, so it is not evidence against this row. |
| F9 | answered | **Yes.** address-review §7 says a finding that asks to reword a commit is `answered`, with the hand-back naming it for the user. The user ruled out rewriting history. `results/final-review.md` ("What became of them") leaves the rewording of `819d566` to the user. |

No row is `open`.

### The form

#### Item 1: comments consistent with the code and with each other
None. The only change is a test method name, and that method has no comment. The `sku_normalizations` docstring (`:11-13`) defines "names a SKU" the way the new name uses it. The plan's C3 *Places* line names `d6dd9a4`. No term is coined: "naming a SKU" comes from `:13`.

#### Item 2: claimed cases covered
- **Claim checked:** the commit message says the check flags a case or whitespace method only where the receiver names a SKU, so an alias or `str.upper(sku)` is not seen, and that the name now says so. Covered by `:40` and by the runs below.
- **Finding B (substantive), `tests/test_sku_canonical_owner.py:7` and `:40`.** The name promises that no case method is called on an expression naming a SKU. `CASE_AND_WHITESPACE` (`:7`) lists only `strip`, `lstrip`, `rstrip`, `upper`, `lower` and `casefold`. It leaves out the other case methods of `str`: `capitalize`, `title` and `swapcase`.
  - **Concrete failure, which I ran:** `sku_normalizations("def f(sku):\n    return sku.capitalize()\n", "x")` returns `[]`, and so do `sku.title()` and `sku.swapcase()`. The control `sku.upper()` returns `['x:2']`. Code under `shop/` that turned `"AB-100"` into `"Ab-100"` outside `canonical_sku` would leave this test green, though its name says that cannot happen.
  - **Request:** add `capitalize`, `title` and `swapcase` to `CASE_AND_WHITESPACE`, with one line in the C1 *Check* record of `plan.md`. Widening the set is better than narrowing the name, which is already long.
  - **Earlier runs:** this gap was in the code during Runs 1 and 2, and neither run found it. It is new to this report, not a reshaped Run 2 finding. Fixing it under the user's major-only limit is the ledger's decision, but it is filed here because the user asked for substantive findings.
- No hunk lies outside the claim, and the commit adds no commands.

#### Item 3: boundaries, partitions, and the negative control
None. The rename changes no behavior. The control `test_a_product_name_may_be_stripped` still passes.

#### Item 3a: level, placement, and the environment
None. The test stays where it was.

#### Item 4: names by content, not by position
None. The new name describes what the test checks.

#### Item 5: the failure report
None. `assertEqual(found, [], …)` prints the places it flagged.

#### Item 6: what the writer says it verified
A rename changes no behavior, so no red run is owed. Note that `results/check-before.txt` and `results/tests-before.txt` already show the new name. They were regenerated against `review-head` with HEAD's test file, so they are not the original red runs, though they still show that the check fails at `review-head`.

#### Item 7: siblings of the change
None. `git grep` finds the old names only in historical reports (`results/independent-review.md:40`, `results/final-review.md:31` and `:101`), which should keep them.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| B: the name promises no case method, but `capitalize`, `title` and `swapcase` are not checked; `sku.capitalize()` passes unflagged | Substantive | `tests/test_sku_canonical_owner.py:7` (set), `:40` (name) | 2 |
| "Called on an expression naming a sku" can still be read to cover `str.upper(sku)`, whose argument is the SKU, so the commit message's "the name now says so" is only half true for that form | Taste | `tests/test_sku_canonical_owner.py:40`, commit `d6dd9a4` | 2 |

Churn: none.

One check could not be done by tool: the drift script printed nothing, because the commit changes no docstring and no member body, so item 1 rests on my own reading.

**What became of them:** finding B became ledger row F10, fixed in `a93739e`, which adds `capitalize`, `title`, and `swapcase` to the check's method set. It is shown by a run: those three inputs gave `[]` before and one diagnostic each after. The taste finding was left as it is.

## Run 4 (range `d6dd9a4..HEAD` at `a93739e`)

I made no changes, commits or pushes. The suite passes at HEAD (24 tests). The drift script printed nothing for `d6dd9a4..HEAD`, which fits a commit that changes only one set literal, so item 1 rests on my own reading. Run 3's substantive finding is resolved, but the fix has no test behind it, which is one new substantive finding.

### Run 3 substantive findings

| Run 3 finding | Verdict | Evidence |
| --- | --- | --- |
| B: the test name promises no case method is called, but `capitalize`, `title` and `swapcase` were not checked (`tests/test_sku_canonical_owner.py:7`, `:40`) | **holds** | `:7` now holds all nine methods. I ran `sku_normalizations` on `def f(sku): return sku.<m>()`. At `d6dd9a4`, `capitalize`, `title` and `swapcase` gave `[]`. At HEAD each gives `['x:2']`. The control `sku.upper()` gives `['x:2']` at both. Every case-changing method of `str` (upper, lower, casefold, capitalize, title, swapcase) is now in the set. |

### Ledger row this commit wrote

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F10 | fixed | **Yes.** The row's evidence is a before/after run with a control, and I reproduced it exactly (above). root-cause-fix accepts a run as proof of a fix, so `fixed` is supported. The run lives only in the ledger, though, not in the suite. That is filed as finding C below, not as a ledger mismatch. |

No row is `open`. F3 is `excluded` and F4 and F5 are `declined` under the "only majors" limit. F9 is `answered`, because the user ruled out rewriting history.

### Item 1: comments consistent with the code and with each other
None. The `sku_normalizations` docstring (`:11-13`, "each case or whitespace call on a SKU") is still true now that the set is larger. The test name at `:40` now matches the set. The C1 *Check* record in `plan.md` lists the nine methods and names `a93739e`/F10. No term is coined and nothing narrates the change.

### Item 2: claimed cases covered
- **Claim:** the commit message says the owner test now flags `capitalize`, `title` and `swapcase` on a SKU.
- **Finding C (substantive), `tests/test_sku_canonical_owner.py:7`, with no test beside `:46`.** No test in the suite covers this claim. The only test that calls `sku_normalizations` on a snippet is the negative control `test_a_product_name_may_be_stripped` (`:46-48`). The positive test only scans `shop/`, which contains none of these calls.
  - **Concrete failure, which I ran:** in a scratch clone, I reverted `:7` to the six-method set (that is, undid all of `a93739e`). All 24 tests still passed. Removing `"title"` alone also leaves nothing to fail, because nothing in the suite uses it.
  - **Request:** add a test beside the control, for example `test_a_case_method_on_a_sku_is_flagged`. It should use one subtest per method in `CASE_AND_WHITESPACE` and assert `sku_normalizations("def f(sku):\n    return sku.<m>()\n", "x") == ["x:2"]`. This also gives the check a positive in-suite case, which it has lacked since `819d566`.
- No hunk lies outside the claim, and the commit adds no commands.

### Item 3: boundaries, partitions, and the negative control
The negative control `test_a_product_name_may_be_stripped` is still there and passes. The positive partition (a SKU receiver with each method) has no in-suite case. That is the same gap as finding C, so I do not file it twice. No earlier persisted state is involved.

### Item 3a: level, placement, and the environment
None. The change is an in-process test constant, and the requested test belongs in the same class.

### Item 4: names by content, not by position
None. The commit adds no names.

### Item 5: the failure report
None. `assertEqual(found, [], …)` prints the places it flags.

### Item 6: what the writer says it verified
The writer gives a run that showed red before and green after (ledger F10, `plan.md` C1). There is no test that can go red (see finding C). I ran the mutation myself only to back that finding.

### Item 7: siblings of the change
None. `sku_normalizations` has two call sites, `:43` and `:48`, and both use the same set. All the case methods of `str` are now covered. The whitespace-changing forms beyond the strip family, such as `split`/`join`, were declined under F5 and are not refiled.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| C: no test pins the three added methods. Reverting `a93739e` leaves all 24 tests green. | Substantive | `tests/test_sku_canonical_owner.py:7` (set), test owed beside `:46` | 2 |

Taste: none new. The Run 3 taste point about `str.upper(sku)` is still there, unchanged. Churn: none.

The drift script printed nothing for this range, so item 1 rests on my own reading.

**What became of them:** finding C became ledger row F11, fixed in `1212624`. That commit adds `test_a_case_or_whitespace_method_on_a_sku_is_flagged`, with one subtest per method. It fails on `capitalize`, `title`, and `swapcase` when the set is reverted to six methods, and passes at HEAD.

## Run 5 (range `a93739e..HEAD` at `1212624`)

I loaded and followed `final-review`. I changed, committed and pushed nothing. The suite passes at HEAD (25 tests). The drift script printed nothing for `a93739e..HEAD`, so item 1 rests on my own reading of the one added test method.

**Run 4's substantive finding (C) is resolved.**

| Run 4 finding | Verdict | Evidence |
| --- | --- | --- |
| C: no test pins the three added methods, so reverting `a93739e` leaves the suite green | **holds (resolved)** | `tests/test_sku_canonical_owner.py:46-50` adds `test_a_case_or_whitespace_method_on_a_sku_is_flagged`. It gives each of the nine methods its own subtest and asserts `["example.py:2"]`. It lists the nine methods itself rather than iterating `CASE_AND_WHITESPACE`, so a shrunken set cannot pass by shrinking the test too. I checked this in a scratch clone: with `:7` reverted to the six-method set, 25 tests ran and exactly 3 failed (`method='capitalize'`, `'title'`, `'swapcase'`). At HEAD all 25 pass. |

**Ledger row this commit wrote**

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F11 | fixed | **Yes.** It names the commit and the test, and makes a mutation claim (fails on the three methods with the six-method set). I reproduced that claim exactly. The C1 note in `plan.md` says the same thing. |

No row is `open`. F3 is `excluded` and F4 and F5 are `declined` under the majors-only limit. F9 is `answered` because history is not rewritten. None of them is new.

### Item 1: comments consistent with the code and with each other
None. The added method has no docstring and changes no code that has a comment. The `sku_normalizations` docstring (`:11-13`) and the C1 *Check* record are still true. No term is coined, and nothing narrates the change.

### Item 2: claimed cases covered
- **Commit message:** "the owner test flags each case and whitespace method". Covered by `test_a_case_or_whitespace_method_on_a_sku_is_flagged`, which has one subtest for each of the nine methods.
- **Task statement cases** (cart, returns, stock and lookup, for any case and surrounding whitespace): unchanged since Run 4 and covered by the C1 tests. This commit does not touch them.
- No hunk lies outside the claim, and the commit adds no commands.

### Item 3: boundaries, partitions, and the negative control
**Finding D (substantive): the receiver partitions of the check have no test.**
- **Where:** `tests/test_sku_canonical_owner.py:26-27`. The new test (`:46-50`) varies only the method name. Its receiver is always the bare name `sku`.
- **What is claimed:** the docstring at `:13` ("an identifier in it contains "sku", in any case") and the C1 *Check* record claim two more receiver forms:
  - an attribute receiver, such as `item.sku.strip()`
  - a case-insensitive identifier match, such as `raw_SKU.upper()`
- **Concrete failure, which I ran in a scratch clone:**
  - With the `ast.Attribute` clause at `:27` replaced by `False`, all 25 tests stayed green, although `item.sku.strip()` gives `['x:2']` at HEAD. So a `self.line.sku.upper()` added under `shop/` would pass unflagged and nothing in the suite would notice.
  - The same happens with `.lower()` dropped from `n.id.lower()` at `:26`: all 25 tests stay green, and `raw_SKU.upper()` would no longer be flagged.
- **Request:** add receiver subtests beside `:46`, for `item.sku.strip()` and `raw_SKU.upper()`, each expecting `["example.py:2"]`.
- **Scope note:** this gap dates from `819d566` (context range), not from this commit. It is the receiver half of the same "check not pinned by a test" defect as F11. Under the majors-only limit the user may decide it is out of scope. If so, record it as `excluded` in the ledger rather than leaving it unstated.

The negative control `test_a_product_name_may_be_stripped` is still there and passes. The owner exemption is pinned: the `shop/` scan would flag `shop/catalog.py` if `canonical_sku` were not exempt. No earlier persisted state is involved.

### Item 3a: level, placement, and the environment
None. The test runs in-process and sits in the same class as the check and its control.

### Item 4: names by content, not by position
None. The test name and the subtest ids (`method=...`) name things by what they are.

### Item 5: the failure report
None. `assertEqual` on lists prints both operands, and `subTest(method=...)` names the method that failed.

### Item 6: what the writer says it verified
Ledger F11 and `plan.md` state a mutation verdict (red with the six-method set, green with nine). I reproduced it only to answer the F11 question.

### Item 7: siblings of the change
None. `sku_normalizations` now has three call sites, `:43`, `:50` and `:54`, and all of them use the same set. The method list at `:47` repeats the constant at `:7` on purpose, so that the test stays independent of it.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| D: the attribute-receiver and case-insensitive-name branches of the check have no test; removing either leaves all 25 tests green | Substantive | `tests/test_sku_canonical_owner.py:26-27` (test owed beside `:46`) | 3 |

- **Taste:** the nine method names are written out in both `:7` and `:47`. You could derive one from the other, but doing so would let a shrunken set pass its own test, so the current form is defensible. Run 3's taste point about `str.upper(sku)` is unchanged.
- **Churn:** none.

**What became of them:** finding D became ledger row F12. The check is this run's own, and the fix only adds a test, so F12 was fixed rather than excluded, in `7c8b74c`. That commit adds `test_a_receiver_naming_a_sku_in_any_form_is_flagged`. It fails on `raw_SKU` when the name match is made case-sensitive, and on `item.sku` when the attribute branch is removed.

## Run 6 (range `1212624..HEAD` at `7c8b74c`)

I loaded `final-review` and ran it over `1212624..HEAD` (commit 7c8b74c). I changed, committed and pushed nothing; the working tree is clean. At HEAD the suite passes (26 tests). The drift script printed nothing for this range, because the commit only adds one test method with no docstring. Mutation runs were done in a scratch clone.

**Run 5's substantive finding (D) is resolved.**

| Run 5 finding | Verdict | Evidence |
| --- | --- | --- |
| D: the check's attribute-receiver branch and case-insensitive name branch had no test | **holds (resolved)** | `tests/test_sku_canonical_owner.py:52-56` adds `test_a_receiver_naming_a_sku_in_any_form_is_flagged` with two subtests, `item.sku` and `raw_SKU`. With the `ast.Attribute` clause at `:27` replaced by `False`, 26 tests ran and 1 failed (`receiver='item.sku'`). With `n.id.lower()` at `:26` changed to `n.id`, 1 failed (`receiver='raw_SKU'`). At HEAD all pass. |

**Ledger row this commit wrote**

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F12 | fixed | **Yes.** It names the commit and the test, and its two mutation claims match what I ran: each mutation fails exactly the subtest it names. The F12 note in `plan.md` says the same. |

No row is `open`. F3 (`excluded`), F4 and F5 (`declined`) and F9 (`answered`) are unchanged, and each gives a reason.

### Item 1: comments consistent with the code and with each other
None. The added method has no comment, and the `sku_normalizations` docstring (`:11-13`) is still true of the code. The test name's wording is covered under item 2.

### Item 2: claimed cases covered
- **Commit message** ("flags a SKU attribute and an upper-case SKU name"): covered by the subtests `item.sku` and `raw_SKU`.
- **Test name: finding E (substantive).** The name `test_a_receiver_naming_a_sku_in_any_form_is_flagged` (`tests/test_sku_canonical_owner.py:52`) promises "any form". The body covers two forms: an attribute and a mixed-case name.
  - The receiver forms where the SKU sits deeper are not pinned, such as `sku[1:]` or `(prefix + sku)`. The check reaches these only because it walks the whole receiver with `ast.walk` at `:28`.
  - **Concrete failure (run):** I replaced `ast.walk(node.func.value)` at `:28` with `[node.func.value]`. All 26 tests stayed green, yet `sku[1:].strip()` and `(prefix + sku).strip()` went from `['x:2']` to `[]`. So a `sku[1:].upper()` added under `shop/` would pass unflagged, and the test name says it is covered.
  - **Request:** either rename the test to what it covers (for example `test_a_sku_attribute_or_a_mixed_case_sku_name_is_flagged`), or add a subtest for a nested receiver such as `sku[1:]`.
  - **Scope note:** this is the third gap of the same kind (F11, F12, now this one). The cheapest fix is the rename. Under the majors-only limit it may instead be recorded as `excluded`.
- **Task-statement cases** (cart, returns, stock and lookup, in any case and with surrounding whitespace): unchanged and covered by the C1 tests. This commit does not touch them.
- No hunk lies outside the claim, and the commit adds no commands.

### Item 3: boundaries, partitions, and the negative control
None beyond E. The control `test_a_product_name_may_be_stripped` is still there and passes. No earlier persisted state is involved.

### Item 3a: level, placement, and the environment
None. The test runs in-process and sits in the same class as the check and its control.

### Item 4: names by content, not by position
None. The subtest ids are `receiver=item.sku` and `receiver=raw_SKU`.

### Item 5: the failure report
None. `assertEqual` on lists prints both sides, and `subTest(receiver=...)` names the case that failed.

### Item 6: what the writer says it verified
Ledger F12 and `plan.md` state a mutation verdict for each branch. I reproduced both only to answer the F12 question.

### Item 7: siblings of the change
None. `sku_normalizations` is now called at `:43`, `:50` and `:56`, and none of these needs a change.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| E: the test name promises "any form", but the nested-receiver walk is not pinned (`ast.walk` cut down to the top-level node keeps all 26 tests green) | Substantive | `tests/test_sku_canonical_owner.py:52` (walk at `:28`) | 2 |

- **Taste:** the commit message calls `raw_SKU` an "upper-case SKU name". It is mixed case, and either wording is defensible.
- **Churn:** none.

**What became of them:** finding E became ledger row F13, fixed in `adae6d1`. That commit adds a `sku[1:]` subtest, which fails when the walk is cut to the top node. It also renames the test to `test_a_receiver_that_contains_a_sku_identifier_is_flagged`, the wording of the `sku_normalizations` docstring. The taste finding was left as it is.

## Run 7 (range `7c8b74c..HEAD` at `adae6d1`)

I ran the `final-review` form over `7c8b74c..HEAD` (adae6d1) and changed, committed and pushed nothing; the working tree is clean. The full suite passes at HEAD (26 tests). The drift script printed nothing, because the commit only renames one test and changes its subtests, with no docstring involved. I ran the mutations in a scratch clone.

**Run 6's substantive finding (E) is resolved.**

| Run 6 finding | Verdict | Evidence |
| --- | --- | --- |
| E: the test name promised "any form", and the nested-receiver walk was not pinned | **holds (resolved)** | `tests/test_sku_canonical_owner.py:52-53` renames the test to `test_a_receiver_that_contains_a_sku_identifier_is_flagged`, which is the docstring's own wording at `:13`. It also adds the subtest `sku[1:]`. With `ast.walk(node.func.value)` at `:28` replaced by `[node.func.value]`, 26 tests ran and exactly 1 failed (`receiver='sku[1:]'`). The same mutation on the 7c8b74c test file leaves all 26 green, so this commit is what closes the gap. |

**Ledger row this commit wrote**

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F13 | fixed | **Yes.** It names the commit, the subtest and the rename. Its mutation claim ("fails when the walk is cut to the top node") matches my run exactly: only the `sku[1:]` subtest fails. The F13 note in `plan.md` says the same. |

No row is `open`. F3 is still `excluded`, F4 and F5 are still `declined`, and F9 is still `answered` (history is not rewritten). Each gives a reason, and none of them is new.

### Item 1: comments consistent with the code and with each other
None. No comment changed. The new test name repeats the `sku_normalizations` docstring at `:13` ("an identifier in it contains "sku""), so the name and the docstring agree. The name coins no term ("identifier" comes from the docstring), and nothing narrates the change.

### Item 2: claimed cases covered
- **Commit message**, "a subscript receiver, sku[1:]": covered by subtest `receiver='sku[1:]'` (`:53`).
- **Commit message**, "a receiver that contains a SKU identifier": the name now matches what the body covers. `item.sku` is an attribute identifier, `raw_SKU` is a mixed-case name, and `sku[1:]` is an identifier nested inside the receiver.
- **Task-statement cases** (cart, returns, stock and lookup, in any case and with surrounding whitespace): unchanged and still covered by the C1 tests. This commit does not touch them.
- No hunk lies outside the claim. The parameter list change at `:55` (adding `sku`) only serves the new subtest. The commit adds no commands.

### Item 3: boundaries, partitions, and the negative control
None. The control `test_a_product_name_may_be_stripped` (`:58-60`) is still there and passes. The receiver partitions are each pinned: a bare name (`:49`), an attribute, a case-insensitive name, and a nested identifier. No earlier persisted state is involved.

### Item 3a: level, placement, and the environment
None. The test runs in-process and sits in the same class as the check and its control.

### Item 4: names by content, not by position
None. The subtest ids are `receiver=item.sku`, `receiver=raw_SKU` and `receiver=sku[1:]`.

### Item 5: the failure report
None. `assertEqual` on lists prints both sides, and `subTest(receiver=...)` names the case that failed.

### Item 6: what the writer says it verified
Ledger F13 and `plan.md` state a mutation verdict. I reproduced it only to answer the F13 question.

### Item 7: siblings of the change
None. `sku_normalizations` is called at `:43`, `:50`, `:56` and `:60`, and none of these needs a change.

### Index
Findings: none.

**Substantive:** none.

**Taste:** two points, both defensible as they stand.
- **Walk depth:** the walk is pinned at one level only. If `:28` were cut to the top node plus its direct children, all 26 tests would still pass (I ran it), and something like `(prefix + sku[1:]).strip()` would be missed. Nobody is likely to write that mutation, and chasing every depth repeats the F11 → F12 → F13 pattern, so I am not filing it.
- **Commit wording:** Run 6's point that `raw_SKU` is mixed case rather than "upper-case" is unchanged.

**Churn:** none.

**What became of them:** there were no substantive findings, so nothing changed. Both taste points were left as they are.
