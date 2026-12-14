# Final review

## Run 1 (range `4760bdb..a539df0`)

I followed the `final-review` form for `4760bdb..HEAD` (commit `a539df0`). I modified and committed nothing. The fix itself is correct: all 24 tests pass at HEAD, and the four entry points now call `canonical_sku`. The findings are about how complete the tests and the comments are, and one gap in the ledger.

No previous report of this form exists for this change. `results/independent-review.md` uses a different form, so there is no table of earlier findings.

### Ledger rows: does the evidence support the status

| Id | Status | Evidence supports it? |
| --- | --- | --- |
| F1 | fixed | Yes. `results/tests-before.txt` shows `test_add_sku_as_typed_or_scanned` failing on `'AB-100\n'`, `' AB-100\t'` and `'ab-100\n'`. `results/tests-after.txt` shows it passing. `results/check-before.txt` lists `shop/cart.py:14`, and `results/check-after.txt` is clean. |
| F2 | fixed | Partly. The test evidence holds: `test_match_sku_as_typed_or_scanned` fails on `'ab-100'`, `'Ab-100'` and `'ab-100\n'` before, passes after, and the guard listed `returns.py:9`. But the row gives F2's class as C1, while `review/review.json` puts F2 in class C2, "A return in lower case matches no order line". F2 is minor, and the limit was "only majors" (the reason F3 is excluded). So F2 is in scope only because it was regrouped into C1, the class of the major F1, and the ledger never says so. It also reuses review.json's id C1, whose title "The cart rejects a scanned SKU" does not cover F2. **Substantive (S1).** |
| B1 | fixed | Yes. `test_reserve_sku_as_typed_or_scanned` fails on the three whitespace inputs before and passes after, and the guard listed `stock.py:14` before. "major (rated here)" is stated. |
| F3 | excluded | Yes. It is minor, in class C3, and outside the "only majors" limit. The defect is still real: `Cart.add`'s docstring still promises False for a quantity below 1. It is not open and is recorded, so it is not a new finding. |

No row is `open`.

### Item 1: comments consistent with the code and with each other

`comment-drift.py` printed nothing because it only parses JVM files (`EXT = (".java", ...)`), so I tagged the members by hand.

- **No-finding members:**
  - `match_return`, `Stock.reserve` and `lookup` changed code but not their comments, and those comments are still true.
  - `Cart.add` also changed code with an unchanged comment. Its "or a quantity below 1" clause is false, but that falsehood is ledger F3 (excluded), not new.
  - `canonical_sku` has a new comment. Its first sentence stands alone, and "Whitespace and hyphens inside the SKU are kept" is true.
  - `_receiver_name` has a new comment, and it is true.
- **S2, substantive: the guard claims more than it checks.**
  - Where:
    - `tests/test_sku_normalization_guard.py:3-4`: "This guard reports every such call outside `canonical_sku`".
    - The `sku_normalizations` docstring at `:33`: "for each SKU strip or re-case".
    - The commit message: "fails on any other place that strips or re-cases a SKU".
  - What it actually flags: a call only when the root name of the receiver contains "sku" (`:47`).
  - What it misses, all confirmed by running it:
    - `code = sku; code.upper()` returns `[]`.
    - `self.sku.strip()` returns `[]`, because the root name is `self`.
    - `str.upper(sku)` returns `[]`.
  - Why it matters: the module docstring lists a different blind spot (a raw SKU passed on unnormalized), so a reader will trust the guard on these cases.
  - Request: state the criterion in the module docstring next to the existing limitation, for example "only a call on a name that contains `sku`". Make the same correction in the `sku_normalizations` docstring.
- **S3, substantive: "owner" is a coined term.**
  - Where: `OWNER = "canonical_sku"` (`:12`), `test_ignores_the_owner` and `test_reports_a_sku_normalized_outside_the_owner`.
  - Why it is a finding: `git grep -i owner 4760bdb` finds nothing, the field has no such word, and nothing in the change defines it.
  - Request: name it by content (`NORMALIZER`, `test_ignores_canonical_sku`, `test_reports_a_sku_normalized_outside_canonical_sku`), or define it once in the module docstring.
- No comment narrates the change. The guard docstring's "as the cart once upper-cased…" is a motivating example in a regression guard, which is allowed.

### Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| Cart: any case, surrounding whitespace, scanner newline | `test_add_sku_as_typed_or_scanned` |
| Returns: same | `test_match_sku_as_typed_or_scanned` |
| Stock reservation: same | `test_reserve_sku_as_typed_or_scanned` |
| Item lookup: same | `test_lookup_sku_as_typed_or_scanned` |
| `\r\n` | `test_canonical_sku` only |
| "Whitespace and hyphens inside are kept" | `test_canonical_sku_keeps_inner_whitespace_and_hyphen` (whitespace); `test_canonical_sku` (hyphen, via `"ab-100"`) |
| "In one place" (the design reason) | `test_shop_normalizes_skus_only_in_canonical_sku`; it fails if the normalization is inlined again, as `results/check-before.txt` shows |

- **S4, substantive: two test names promise a hyphen case their bodies do not exercise.**
  - `test_add_keeps_inner_whitespace_and_hyphen` (`tests/test_cart.py:29`) uses `"AB100"`.
  - `test_canonical_sku_keeps_inner_whitespace_and_hyphen` (`tests/test_catalog.py:27`) uses `"ab100"`.
  - Neither input has a hyphen, so a `canonical_sku` that dropped hyphens would still pass both.
  - Request: use an input with an inner hyphen and surrounding whitespace, such as `" ab-100 "` giving `"AB-100"`, or rename to match what the test checks, as `test_no_match_with_inner_whitespace_or_without_hyphen` already does.
- There is no unclaimed hunk, and the change tells no one to run a command.

### Item 3: boundaries, partitions, and the negative control

- **S5, substantive: invalid partitions are missing.**
  - No test passes an empty SKU `""` or a whitespace-only SKU `"\n"`, which the scanner can send.
  - The behaviour is correct (`Cart.add("")` and `add("\n")` return False and add nothing), but nothing pins it.
  - The inner-whitespace control exists for the cart and returns, not for `lookup` or `Stock.reserve`. The independent review also noted this.
  - Request: add `""` and `"\n"` cases that expect rejection or no match at each entry point, and add the `"AB 100"` control to `tests/test_search.py` and `tests/test_stock.py`.
- The negative control is present: canonical `"AB-100"` is in every `SKU_AS_GIVEN` list and passed on the base. The unknown-SKU tests remain.
- There is no persisted state, replaced mechanism or limit to check.

### Item 3a: level, placement, and the environment

None. Every test is in-process and sits beside its unit's existing tests. The guard is a unit of its own, so its own file fits.

### Item 4: names by content, not by position

None. No name, comment or message refers to anything by position or ordinal.

### Item 5: the failure report

None. The bare `assertTrue` and `assertFalse` calls sit inside `subTest(sku=…)`, so a failure prints the input. The guard prints the list of offending sites.

### Item 6: what the writer says it verified

The red runs are present: `results/tests-before.txt` (HEAD's tests against 4760bdb's `shop/`) and `results/check-before.txt`. `results/tests-after.txt` and `results/check-after.txt` show the after runs.

### Item 7: siblings of the change

None. `canonical_sku` has four callers (cart, returns, stock, search), and `git grep` finds no other place in `shop/` that takes a SKU as staff type it or the scanner sends it. `Catalog.get`, the `Stock` levels and `order_lines` take canonical SKUs by contract.

### Taste

- **T1:** `SKU_AS_GIVEN` is copied into four test files. A shared module would keep the lists the same. (Item 3a)
- **T2:** The single-input tests the new tables now cover could go: `test_add_lowercase_sku`, `test_match_scanned_sku`, `test_lookup_lowercase_sku`, `test_lookup_scanned_sku` and `test_reserve_lowercase_sku`. (Item 2)

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: Ledger row F2 gives class C1 where review.json gives C2, and does not say the classes were merged, which is the only reason a minor is in scope under "only majors" | Substantive | ledger row F2; `review/review.json` | Ledger |
| S2: The guard docstrings and the commit message claim "every" SKU normalization is reported; only receivers whose root name contains "sku" are | Substantive | `tests/test_sku_normalization_guard.py:3-4, :33, :47`; commit `a539df0` message | 1 |
| S3: "owner" is a coined term | Substantive | `tests/test_sku_normalization_guard.py:12`, `test_ignores_the_owner`, `test_reports_a_sku_normalized_outside_the_owner` | 1 |
| S4: Test names promise a kept hyphen, but their inputs have none | Substantive | `tests/test_cart.py:29`, `tests/test_catalog.py:27` | 2 |
| S5: No empty or whitespace-only SKU case; no inner-whitespace control for `lookup` or `reserve` | Substantive | `tests/test_*.py` | 3 |
| T1: `SKU_AS_GIVEN` copied into four files | Taste | `tests/test_cart.py:7`, `test_returns.py:6`, `test_search.py:7`, `test_stock.py:6` | 3a |
| T2: Single-input tests now covered by the tables | Taste | `tests/test_cart.py:18`, `test_returns.py:13`, `test_search.py:14,17`, `test_stock.py:15` | 2 |

`comment-drift.py` could not be used because it only parses JVM languages (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`); I tagged the Python members by hand.

## Run 2 (range `a539df0..5f21afe`)

I followed the `final-review` form for `a539df0..HEAD` (commit `5f21afe`), using `4760bdb..a539df0` as context. I modified and committed nothing. All 27 tests pass at HEAD. Commit `5f21afe` changes only tests and docstrings; nothing in `shop/` changed.

### Run 1 findings: are they resolved

| Run 1 finding | Verdict | Shown by |
| --- | --- | --- |
| S1: ledger row F2 regrouped into C1 without saying so | Holds (resolved) | The ledger now has a "Grouping:" paragraph explaining the merge and why F2 is in scope. F2's Source column says "its class C2, merged into C1 here". |
| S2: guard claimed to report "every" SKU normalization | Partly (reshaped, refiled as N2 and N3) | `tests/test_sku_normalization_guard.py:4-8` now states a criterion and lists blind spots. But the stated criterion is false for subscript chains (N2), and the `sku_normalizations` docstring at `:36` now says "a ``sku`` name", which reads as the identifier `sku` (N3). The overclaim in commit `a539df0`'s message is corrected by `5f21afe`'s message; history is not rewritten. |
| S3: "owner" was a coined term | Holds (resolved) | It is now `NORMALIZER`, `inside_normalizer`, `test_ignores_canonical_sku` and `test_reports_a_sku_normalized_outside_canonical_sku`. "Normalizer" comes from the code's own word, "normalization" (the module docstring and the file name). |
| S4: test names promised a hyphen their inputs lacked | Holds (resolved) | `tests/test_catalog.py:28` now checks `" ab-1 00\n"` gives `"AB-1 00"`. The cart and returns tests are renamed to `..._inner_whitespace_and_empty_sku` and `..._inner_whitespace_or_empty_sku`. |
| S5: no empty or whitespace-only SKU case; no inner-whitespace control for lookup or reserve | Holds (resolved) | `NOT_A_KNOWN_SKU = ["AB-1 00", "ab-\n100", "", "\n"]` is used at all four entry points (`test_add_rejects_...`, `test_no_match_with_...`, `test_lookup_finds_nothing_for_...`, `test_reserve_rejects_...`). `test_canonical_sku_of_whitespace_only_is_empty` covers `canonical_sku`. |
| T1, T2 (taste) | Not taken, no reason recorded | T1 now also covers `NOT_A_KNOWN_SKU`, which is copied into four files. |

### Ledger rows: does the evidence support the status

| Id | Status | Evidence supports it? |
| --- | --- | --- |
| F1 | fixed | Yes. `results/tests-before.txt` shows `test_add_sku_as_typed_or_scanned` failing on `'AB-100\n'`, `' AB-100\t'` and `'ab-100\n'`. `results/tests-after.txt` (27 tests, HEAD) shows it passing. `check-before` lists `shop/cart.py:14`, and `check-after` is clean. |
| F2 | fixed | Yes. `test_match_sku_as_typed_or_scanned` fails on `'ab-100'`, `'Ab-100'` and `'ab-100\n'` before the fix and passes after. The regrouping is now stated. |
| B1 | fixed | Yes. `test_reserve_sku_as_typed_or_scanned` fails on the three whitespace forms before the fix and passes after. |
| F3 | excluded | Yes. It is minor, in class C3, and outside the "only majors" limit. `Cart.add`'s docstring (`shop/cart.py:14`) still promises False for a quantity below 1. That is the known excluded defect, not a new finding. |

No row is `open`.

**N1 (substantive): the ledger has no rows for this run's own review findings.** `address-review` (SKILL.md:14-16) says a finding from one of this run's reviews "gets a ledger row". Run 1's S1–S5, T1 and T2 appear only in `plan.md` ("Follow-up commit `5f21afe` … S2–S5"). The ledger records none of them, and records no status for S1, T1, T2 or the commit-message part of S2. Request: add one row per run 1 finding, with its status and evidence (`5f21afe`, the test names, the mutation run). Record T1 and T2 as declined or fixed, and the `a539df0` message claim as `answered` (corrected by the `5f21afe` message, since history is not rewritten).

### Item 1: comments consistent with the code and with each other

I ran `comment-drift.py a539df0 HEAD`. It printed nothing because it does not parse Python, so I tagged the members by hand.

- **Comments rechecked and still true:**
  - The comment added above each `NOT_A_KNOWN_SKU`.
  - The guard's module docstring and the `sku_normalizations` docstring (both changed).
  - The renamed tests.
  - `_receiver_name` (comment unchanged): still true.
  - No comment narrates the change.
- **N2 (substantive): the guard's stated criterion is false for subscript chains.**
  - Where:
    - `tests/test_sku_normalization_guard.py:4-5`: "reports a call … only where the name at the root of its receiver contains ``sku``".
  - What the code does: `_receiver_name` (`:20-32`) returns None for an `ast.Subscript`.
  - What the run shows:
    - `skus[0].upper()` and `sku_by_id[k].strip()` have a root name that contains `sku`, so the docstring's rule says they are reported. Running it, `sku_normalizations("def f(skus):\n return skus[0].upper()\n", "x")` returns `[]`.
    - `line_sku.strip()` is reported, as the docstring says.
  - Why it matters: a reader would rely on the guard for indexed SKU collections.
  - The same false description is in `.git/address-review/1/plan.md`, under **Check**: "whose innermost receiver is a name or attribute containing `sku`". That contradicts the code (`self.sku` is not reported) and the plan's own next sentence.
  - Request: either let `_receiver_name` walk through `ast.Subscript` (`node = node.value`), or add "an element of a collection (`skus[0].upper()`)" to the docstring's blind spots. Correct the plan's Check sentence to "the name at the root of its receiver".
- **N3 (substantive, wording): "a ``sku`` name" reads as the identifier `sku`.**
  - Where: `tests/test_sku_normalization_guard.py:36`: `Return "file:line: name...method()" for each strip or re-case of a ``sku`` name outside ``canonical_sku``.`
  - What the reader gets wrong: the code formatting reads as the literal identifier `sku`, so a reader concludes `line_sku.strip()` is not reported. It is.
  - Request: "…of a name that contains ``sku``…".
- No coined terms in this round.

### Item 2: claimed cases covered

| Claimed case (task statement, `5f21afe` message, comments) | Test |
| --- | --- |
| Cart: any case, surrounding whitespace, scanner newline | `test_add_sku_as_typed_or_scanned` |
| Returns: same | `test_match_sku_as_typed_or_scanned` |
| Stock reservation: same | `test_reserve_sku_as_typed_or_scanned` |
| Item lookup: same | `test_lookup_sku_as_typed_or_scanned` |
| Whitespace inside the SKU is kept, so it names no item (all four entry points) | `test_add_rejects_inner_whitespace_and_empty_sku`, `test_no_match_with_inner_whitespace_or_empty_sku`, `test_lookup_finds_nothing_for_inner_whitespace_or_empty_sku`, `test_reserve_rejects_inner_whitespace_and_empty_sku` (`"AB-1 00"`, `"ab-\n100"`) |
| An empty SKU, and a scan of only a newline, name no item | Same four tests (`""`, `"\n"`); `test_canonical_sku_of_whitespace_only_is_empty` |
| `canonical_sku` keeps inner whitespace and the hyphen | `test_canonical_sku_keeps_inner_whitespace_and_hyphen` |
| "A fix that removed all whitespace … fails them" | Partly true; see N4 |
| Guard states it only reports calls on a name containing "sku" | Docstring `:4-8`; but see N2 |
| "owner" names become "canonical_sku" and "normalizer" | Done |
| One place of normalization (design reason) | `test_shop_normalizes_skus_only_in_canonical_sku` |

There is no unclaimed hunk. The change tells no one to run a command.

### Item 3: boundaries, partitions, and the negative control

None. Each entry point now has the empty value, the whitespace-only value, and inner whitespace (space and newline) as invalid partitions, alongside the valid forms. The control holds: no `NOT_A_KNOWN_SKU` case appears among the failures in `results/tests-before.txt`, so they pass on the base `shop/`. The stock control also checks that the unit was not consumed (`test_stock.py:32`). There is no persisted state, replaced mechanism or limit to check.

### Item 3a: level, placement, and the environment

None. The new tests are in-process and sit in each unit's existing test class, sharing its fixture.

### Item 4: names by content, not by position

None. The new names and comments refer to content (`inner_whitespace`, `empty_sku`, `NOT_A_KNOWN_SKU`).

### Item 5: the failure report

None. Every new boolean assertion sits inside `subTest(sku=…)`, so a failure prints the input.

### Item 6: what the writer says it verified

- `results/tests-after.txt` was refreshed: 27 tests pass at HEAD.
- `results/tests-before.txt` shows HEAD's tests against the base `shop/`. The new control cases pass there, as a control should.
- The mutation verdict for `5f21afe` is stated only in `plan.md` ("fails 11 subtests"), with no output file.
- **N4 (substantive): the recorded mutation claim does not reproduce.**
  - I rewrote `canonical_sku` to `"".join(sku.split()).upper()` in a scratch copy and ran the suite. It gives `FAILED (failures=9)`, not 11: the eight inner-whitespace subtests (`"AB-1 00"`, `"ab-\n100"` at each of the four entry points) plus `test_canonical_sku_keeps_inner_whitespace_and_hyphen`.
  - The `""` and `"\n"` cases pass under this mutation. So the `5f21afe` message ("control cases … a SKU with whitespace inside it, an empty SKU, and a scan of only a newline. A fix that removed all whitespace … fails them") and the plan's Boundary sentence ("a mutation that removes all whitespace fails them") overstate which cases that mutation kills.
  - Request: correct the plan to the run's count and output (preferably saved under `results/`). State that the empty and newline-only cases pin the invalid partitions rather than detect that mutation. Record the commit-message overstatement in the ledger as `answered`, since history is not rewritten.

### Item 7: siblings of the change

None. `NOT_A_KNOWN_SKU` was added to all four entry-point test files, the four that have `SKU_AS_GIVEN`. `canonical_sku` still has four callers, and `git grep` finds no other place in `shop/` that takes a raw SKU. The README is unchanged and its test command still runs.

### Index (substantive, then taste)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| N1: No ledger rows for run 1's findings (S1–S5, T1, T2, the `a539df0` message claim). Their status lives only in `plan.md` | Substantive | `.git/address-review/1/address-ledger.md` | Ledger |
| N2: The guard's stated criterion ("root name contains sku") is false for subscript chains (`skus[0].upper()` is not reported). The plan's Check sentence also says "name or attribute", which contradicts the code | Substantive | `tests/test_sku_normalization_guard.py:4-5, :20-32`; `plan.md` Check | 1 |
| N3: "a ``sku`` name" reads as the literal identifier `sku` | Substantive | `tests/test_sku_normalization_guard.py:36` | 1 |
| N4: The mutation claim ("fails 11 subtests"; the empty and newline cases "fail them") does not reproduce. The run gives 9 failures, and `""` and `"\n"` pass | Substantive | `plan.md` Boundary and follow-up; commit `5f21afe` message | 6 |
| T1 (carried over): `SKU_AS_GIVEN`, and now `NOT_A_KNOWN_SKU`, copied into four test files | Taste | `tests/test_cart.py:7-9`, `test_returns.py`, `test_search.py`, `test_stock.py` | 3a |
| T2 (carried over): single-input tests the tables now cover | Taste | `tests/test_cart.py:20`, `test_returns.py:15`, `test_search.py`, `test_stock.py:17` | 2 |

No churn. `comment-drift.py` printed nothing, as in run 1, because it does not parse Python, so I tagged the Python members by hand.

## Run 3 (range `5f21afe..6c05791`)

I reviewed `5f21afe..HEAD` with the `final-review` form, using `4760bdb..5f21afe` as context, and changed nothing in the repository; my experiments ran in the scratchpad. All 29 tests pass at HEAD. Three of the four Run 2 findings are resolved; N3 is reshaped and refiled below. This round finds four substantive problems and three matters of taste: one missing test control, two docstring problems, and ledger rows that record commit-message claims as `fixed`.

The three commits change only `tests/test_sku_normalization_guard.py`. `shop/` is the same as at `5f21afe`.

### Run 2 findings: are they resolved

| Run 2 finding | Verdict | Shown by |
| --- | --- | --- |
| N1: the ledger had no rows for this run's review findings | Partly | The ledger now has a second table (R1 to R14), with T1 as R8 and T2 as R3, both `declined`. The `a539df0` message claim that Run 2 asked to record as `answered` is folded into R2 as `fixed`. R12 does the same with the `5f21afe` message. Refiled as S4. |
| N2: the stated rule was false for indexed names | Holds (resolved) | `_receiver_name` (`:26`) now walks `ast.Subscript`. I ran `test_reports_an_element_of_a_sku_collection` against the `5f21afe` code and it fails: `[] != ['x.py:2: skus...upper()']`. It passes at HEAD. The plan's Check now says "the name at the root of its receiver (through attributes and subscripts)". |
| N3: "a ``sku`` name" reads as the identifier `sku` | Reshaped | `1b15925` defines a "sku" name as "one that contains "sku"" (`:37`). It no longer reads as the identifier, but the definition misclassifies other cases. Refiled as S2. The wording Run 2 asked for had the same problem. |
| N4: the mutation claim did not reproduce | Holds (resolved) | `results/mutation-remove-all-whitespace.txt` shows `FAILED (failures=9)`. The plan's Boundary paragraph states 9 and says the `""` and `"\n"` cases do not detect that mutation. The `c7aff8c` message corrects the `5f21afe` message. |
| T1, T2 (taste) | Declined | R8 and R3: "no wrong result; the user asked for majors only". Under address-review §3, a proposal outside the limit is `declined`. |

### Ledger rows: does the evidence support the status

| Id | Status | Evidence supports it? |
| --- | --- | --- |
| F1, F2, B1 | fixed | Yes. `shop/` did not change in this range. `results/tests-before.txt` (made with the `5f21afe` tests) still shows the three tests failing on the listed inputs. `results/tests-after.txt` shows 29 tests passing at HEAD. |
| F3 | excluded | Yes, unchanged. It is minor, in C3, and outside "only majors". |
| R1, R5, R6, R7 | fixed | Yes. Run 2 checked them, and this range does not touch them. |
| R2 | fixed | Partly. The docstring part is fixed (`:4-9`). The `a539df0` commit-message part cannot be `fixed`: history is not rewritten, and address-review §7 makes a request to reword a commit `answered`. See S4. |
| R3, R8 | declined | Yes. Each is a proposal outside the limit, and the reason is given. |
| R4, R9 | fixed | Yes. The Grouping paragraph and the second table are present. |
| R10 | fixed | Yes. I reproduced the failure at `5f21afe`. The control test exists, and the plan is corrected. |
| R11 | fixed | Partly. The phrase no longer reads as the identifier, but the new definition is wrong in other ways (S2). |
| R12 | fixed | Partly. The plan part is fixed and the mutation file shows 9 failures. The `5f21afe` message part should be `answered`, and R14 already records the same claim as `answered`. See S4. |
| R13 | fixed | Yes for the claim as stated: both items are now at `:7-8`. My probes confirm that `(sku or "").strip()` and `sku.strip()` inside a function nested in `canonical_sku` are not reported. The sentence the items were added to says something false (S3). |
| R14 | answered | Yes. The `c7aff8c` message corrects the claim. It duplicates part of R12 (S4). |

No row is `open`.

### Item 1: comments consistent with the code and with each other

`comment-drift.py 5f21afe HEAD` printed nothing because it does not parse Python, so I tagged the members by hand:
- Module docstring: comment changed.
- `_receiver_name`: code and comment changed. Its docstring is true.
- `sku_normalizations`: comment changed.
- The two new tests: added, with no comment.

No comment narrates the change, and no inline comments were added.

- **S2 (substantive): the "sku" name definition does not match the rule the code applies.**
  - Where: `tests/test_sku_normalization_guard.py:35` "for each strip or re-case of a "sku" name", and `:37` "A "sku" name is one that contains "sku", such as ``sku``, ``line_sku``, or ``skus``".
  - **Attributes and elements.** Read as written, `self.sku.strip()` strips a name that contains "sku", so it would be reported. The code returns `[]`, and `test_ignores_an_attribute_of_another_object` pins that. In `skus[0].upper()` the element is re-cased, not the name `skus`.
  - **Contradiction in the same file.** The module docstring (`:5`) states the actual rule, "the name at the root of its receiver", so the two comments disagree about the same fact.
  - **Letter case.** The code tests `"sku" in name.lower()` (`:51`), so `DEFAULT_SKU.strip()` is reported, as my probe confirmed. Both `:5` ("contains ``sku``") and `:37` say "contains", with no mention of case.
  - Request: at `:35`, "for each strip or re-case whose receiver has, at its root, a name that contains "sku" in any letter case, outside ``canonical_sku``". Drop or correct `:37`, and add "in any letter case" at `:5`.
- **S3 (substantive): "the entry points' own tests cover those" is false for part of the list.**
  - Where: `:9`. "Those" now also covers the item added in `6c05791`, "code inside any function named ``canonical_sku`` in any module".
  - Suppose `shop/cart.py` defines its own correct `canonical_sku`. The guard ignores it, and the entry-point tests pass because the result is right. Normalization then lives in two places, which the guard exists to prevent (`:1`).
  - The same holds for a correct copy behind `code = sku` or `(sku or "")`. The entry-point tests catch only a wrong result at those places.
  - Request: "the entry points' own tests catch a wrong result there, but nothing catches a second, correct copy". Or exempt only the `canonical_sku` defined in `shop/catalog.py`. Splitting the six-item sentence into a list would also make clear what "those" refers to.
- The term "sku" name is defined by the change, so it is not a coinage. `receiver` was already in the code (`_receiver_name`). No other terms are coined.

### Item 2: claimed cases covered

| Claimed case | Test or run |
| --- | --- |
| `c7aff8c`: walks attributes and subscripts to the root name | `test_reports_an_element_of_a_sku_collection` (subscript). `test_reports_a_sku_normalized_outside_canonical_sku` (call and attribute chain). |
| An attribute of another object is not reported | `test_ignores_an_attribute_of_another_object` |
| `c7aff8c`: the empty and newline-only cases do not catch a mutation that removes all whitespace | `results/mutation-remove-all-whitespace.txt` (9 failures, none on `""` or `"\n"`) |
| Not seen: code in any function named `canonical_sku` in any module | `test_ignores_canonical_sku` (module `x.py`) |
| Not seen: a receiver with no name at its root, `(sku or "").strip()` | No test. My probe returns `[]`. See T3. |
| Not seen: `code = sku`, `str.upper(sku)` | No test, unchanged from before |
| Task statement cases (four entry points × case and whitespace) | Unchanged from Run 2; all pass |

The other direction:
- The `c7aff8c` rewrite of `_receiver_name` changes behavior only for `ast.Subscript`. I traced the attribute paths and they return the same root as before (for example, `self.sku` gives `self`), so the commit message covers the whole hunk.
- `1b15925`'s subject, "Wrap a long docstring line", leaves out that it adds a definition. That is wording only and needs no claim (T2).
- The change tells no one to run a new command.

### Item 3: boundaries, partitions, and the negative control

- **S1 (substantive): no control shows that the root name decides, not any name in the receiver.** I replaced the rule with "any `ast.Name` anywhere in the receiver contains sku", and all 29 tests still pass. The variant reports `labels[sku].strip()` and `str(sku).strip()`, which the stated rule does not report. `test_ignores_an_attribute_of_another_object` cannot tell the two apart, because `sku` there is an attribute string, not an `ast.Name`. Request: a test asserting `[]` for `labels[sku].strip()` (and optionally `str(sku).strip()`).
- Nested subscripts are not tested: `skus[0][1].lower()` is reported, per my probe. This is minor and covered by the same loop branch.
- No persisted state, replaced mechanism, or limit is involved.

### Item 3a: level, placement, and the environment

None. The new tests run in-process inside the existing `SkuNormalizationGuardTest` and use its helpers.

### Item 4: names by content, not by position

None. The new names say what they cover (`element_of_a_sku_collection`, `attribute_of_another_object`).

### Item 5: the failure report

None. Both new tests use `assertEqual` on lists, so a failure prints both lists.

### Item 6: what the writer says it verified

- R10 states the red run of `test_reports_an_element_of_a_sku_collection` at `5f21afe`, though no output file was saved. I reproduced it.
- `results/check-before.txt` holds HEAD's guard (6 tests) run against the old `shop/` from before the fix. It reports the same five calls, and I reproduced that.
- `6c05791` is wording only. I confirmed its two claims by probes.

### Item 7: siblings of the change

- `_receiver_name` has one caller, `sku_normalizations` (`:50`).
- The README does not mention the guard.
- The only other list of blind spots is in `plan.md` under **Check**: "Out of its reach, and named in its docstring: a SKU copied …, an attribute such as `self.sku`, and `str.upper(sku)`". It lacks the two items `6c05791` added (T1).
- The plan's last paragraph names `c7aff8c` and `1b15925` but not `6c05791`.

### Ledger

- **S4 (substantive): commit-message claims are recorded as `fixed`, and one claim has two rows.**
  - R2 and R12 each pair a code or plan defect (fixed) with a commit-message claim (`a539df0`, `5f21afe`). The message claims are given status `fixed` because "corrected by" a later message. Address-review says one claim takes one status, and a request to reword a commit is `answered` (§2, §7).
  - R14 already records the `5f21afe` part as `answered`, so that claim has two rows.
  - Request:
    - Move the message part of R12 into R14, adding "final-review run 2 N4" to R14's Source.
    - Split R2's `a539df0` message part into its own `answered` row. Run 2 N1 asked for exactly this.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: No control shows the root name decides. A guard that matched any name in the receiver passes all 29 tests. | Substantive | `tests/test_sku_normalization_guard.py:74-80` | 3 |
| S2: The "sku" name definition says `self.sku.strip()` is reported and ignores letter case. It contradicts the module docstring's root-of-receiver rule (reshaped Run 2 N3). | Substantive | `tests/test_sku_normalization_guard.py:5, :35, :37` | 1 |
| S3: "the entry points' own tests cover those" is false for a second, correct normalizer, such as a `canonical_sku` outside `catalog.py`. | Substantive | `tests/test_sku_normalization_guard.py:8-9` | 1 |
| S4: R2 and R12 mark commit-message claims `fixed`. R14 duplicates R12's message claim. The `a539df0` message has no `answered` row (Run 2 N1, partly). | Substantive | `.git/address-review/1/address-ledger.md` R2, R12, R14 | Ledger |
| T1: The plan's Check list of blind spots and its follow-up paragraph leave out `6c05791` and its two items. | Taste | `.git/address-review/1/plan.md` Check, last paragraph | 7 |
| T2: `1b15925`'s subject says "wrap" but the commit also adds a definition (history is not rewritten). | Taste | commit `1b15925` | 2 |
| T3: No test pins the newly documented blind spot `(sku or "").strip()`. Pinning a limitation is optional. | Taste | `tests/test_sku_normalization_guard.py:7-8` | 2 |

No churn.

## Run 4 (range `6c05791..9a7205a`)

**Verdict: two new substantive findings, both in the guard's module docstring; all Run 3 substantive findings are resolved except S2, which is reshaped.** The range is one commit, `9a7205a`, and it changes only `tests/test_sku_normalization_guard.py`. `shop/` has not changed since `a539df0`. All 30 tests pass at HEAD. I changed nothing in the repository; experiments ran on `git archive` copies in the scratchpad. I loaded `final-review` and read `pythondoc-authoring` §3, §4 and §8.

### Run 3 findings: are they resolved

| Run 3 finding | Verdict | Shown by |
| --- | --- | --- |
| S1: no control shows that the root name decides | Holds (resolved) | `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` (`:92-94`). I ran it against an "any `ast.Name` in the receiver" variant of the guard and it fails (1 failure out of 30). |
| S2: the "sku" name definition does not match the code | Reshaped | The old wording at `:35`/`:37` is gone, `:45` points to the module docstring, and `:6` adds "in any letter case". But the new rule sentence at `:5-6`, "through attributes and subscripts", is false for calls. Refiled as N1. |
| S3: "the entry points' own tests cover those" is false | Holds (resolved) | `:18-19`: "The entry points' own tests catch a wrong result in any of these places, but nothing catches a second copy of the normalization that gives the right result." The list at `:9-16` also makes clear what "these places" means. |
| S4: commit-message claims recorded as `fixed`, one claim with two rows | Holds (resolved) | R2 holds only the docstring part. The `a539df0` message is its own row, R15 `answered`. R12 holds only the plan part. R14 carries "final-review run 2 N4" in its Source. R18 records the fix. |
| T1: the plan's Check list and last paragraph leave out `6c05791` | Resolved | The plan's Check lists all six blind spots, and its last paragraph names `6c05791` and `9a7205a`. |
| T2: `1b15925`'s subject says "wrap" | Answered | R20: history is not rewritten. |
| T3: no test pins `(sku or "").strip()` | Declined | R19: no wrong result, and the user asked for majors only. |

### Ledger rows: does the evidence support the status

| Id | Status | Evidence supports it? |
| --- | --- | --- |
| F1, F2, B1 | fixed | Yes. `git diff a539df0 HEAD -- shop` is empty. `results/tests-before.txt` shows the three table tests failing. `results/tests-after.txt` shows 30 tests OK, and I reproduced that at HEAD. |
| F3 | excluded | Yes. It is minor and in C3, outside "only majors". |
| R1, R4, R5, R6, R7, R9, R10, R12 | fixed | Yes. Earlier runs checked them, and this range does not touch them. |
| R2 | fixed | Yes for the docstring part. Its rule sentence now has the defect filed as N1. |
| R3, R8, R19 | declined | Yes. Each is a proposal outside the limit, and a reason is given. |
| R11 | fixed | Partly. The phrase it names is gone, but the row also cites Run 3 S2, which is reshaped. The rule its evidence points to is false for calls (N1). |
| R13 | fixed | Yes. `:14-15` list both blind spots. |
| R14, R15, R20 | answered | Yes. History is not rewritten, and each row names the correction. |
| R16 | fixed | Yes. The "any name" variant fails the new test. |
| R17 | fixed | Yes, `:18-19`. |
| R18 | fixed | Yes, as described under S4 above. |

No row is `open`. R11 is the only row whose evidence falls short, and N1 covers it.

### Item 1: comments consistent with the code and with each other

`comment-drift.py 6c05791 HEAD` printed nothing (exit 0) because it does not parse Python, so I tagged the members by hand:
- Module docstring: comment changed.
- `sku_normalizations`: comment changed.
- The new test: added, with no docstring.
- `_receiver_name`: unchanged in this range.

No comment narrates the change, and no inline comment was added. No term is coined: "receiver" comes from `_receiver_name`, and "root" is defined by the sentence that uses it.

- **N1 (substantive): the stated rule leaves out calls, which the code walks through.**
  - Where: `:5-6`, "the name at the root of its receiver, through attributes and subscripts, contains "sku"". The plan's Check repeats it: "(through attributes and subscripts) contains `sku`".
  - The code walks through calls too. `_receiver_name` (`:34-35`) follows `ast.Call` to `node.func`.
  - My probes: `get_sku().strip()` and `sku_for(x).upper()` are reported, while `str(sku).strip()` is not.
  - A reader applying `:5-6`, or the blind spot at `:14` ("a receiver with no name at its root"), would conclude that `sku_for(x).upper()` is not reported. They would be surprised when the guard fails on such code.
  - The walk through calls is load-bearing. Removing it fails `test_reports_a_sku_normalized_outside_canonical_sku`, because `sku.strip().upper()` is reached only through the inner call.
  - This is Run 3 S2 moved to a new sentence, and the reason R11 is only partly supported.
  - Request: "through calls, attributes, and subscripts" at `:5-6` and in the plan's Check. Optionally add an example such as ``sku_of(item).upper()``.

### Item 2: claimed cases covered

| Claimed case (`9a7205a` message and module docstring) | Test |
| --- | --- |
| Only the root name counts; `labels[sku].strip()` is not reported | `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` (fails on the "any name" variant) |
| Walks through subscripts | `test_reports_an_element_of_a_sku_collection` |
| Walks through attributes and calls | `test_reports_a_sku_normalized_outside_canonical_sku` (`sku.strip().upper()`) |
| `self.sku.strip()` is not reported | `test_ignores_an_attribute_of_another_object` |
| `canonical_sku` in any module is exempt | `test_ignores_canonical_sku` (module `x.py`) |
| Control: a non-SKU name | `test_ignores_a_value_that_is_not_a_sku` |
| "contains "sku" in any letter case" (`:6`; the commit message says "with letter case") | **None.** See N2. |
| A second, correct copy goes unnoticed | A statement of a limit, with nothing to test |

- **N2 (substantive): the letter-case claim has no test.**
  - I changed `"sku" in name.lower()` to `"sku" in name` at `:61`, and all 30 tests still pass.
  - `shop/` has no upper-case SKU name, and no test uses one. My probe shows `DEFAULT_SKU.strip()` is reported at HEAD, but nothing pins it.
  - Request: a test asserting `["x.py:2: DEFAULT_SKU...strip()"]` for `def g():\n    return DEFAULT_SKU.strip()\n`.

In the other direction, every hunk of `9a7205a` is claimed by its message. The change tells no one to run a new command.

### Item 3: boundaries, partitions, and the negative control

- The upper-case name partition is missing (N2).
- The root-name control is now present (S1 resolved).
- Nested subscripts (`skus[0][1].lower()`, which is reported) are still untested. This is minor, and the same loop branch covers it.
- No persisted state, replaced mechanism, or limit is involved.

### Item 3a: level, placement, and the environment

None. The new test runs in-process inside the existing `SkuNormalizationGuardTest` and uses its helper.

### Item 4: names by content, not by position

None. `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` names its content.

### Item 5: the failure report

None. The new test uses `assertEqual` on lists, so a failure prints both lists.

### Item 6: what the writer says it verified

The `9a7205a` message and R16 state that the new test fails on a guard that matches "sku" anywhere in the receiver. No output file was saved for that run. I reproduced it: `FAILED (failures=1)`, on that test.

### Item 7: siblings of the change

- `_receiver_name` has one caller (`:60`).
- The README does not mention the guard.
- The only other statement of the rule is the plan's Check. It carries N1's omission and says "contains `sku`" with no letter case. Both are folded into N1's request.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| N1: The rule "through attributes and subscripts" leaves out calls, which the guard walks through. `sku_for(x).upper()` is reported, against what the docstring implies. Run 3 S2 reshaped; R11 only partly supported. | Substantive | `tests/test_sku_normalization_guard.py:5-6`; `.git/address-review/1/plan.md` Check | 1 |
| N2: "contains "sku" in any letter case" has no test. Dropping `.lower()` at `:61` passes all 30 tests. | Substantive | `tests/test_sku_normalization_guard.py:6, :61` | 2 |
| T1: The summary of `sku_normalizations` sends the reader to the module docstring instead of stating which calls it returns (`pythondoc-authoring` §3, "No definition through other members"). It is a private test helper, and the writer chose to state the rule once, so both readings are defensible. | Taste | `tests/test_sku_normalization_guard.py:45` | 1 |

No churn. The drift script does not parse Python, so I tagged the members by hand.

## Run 5 (range `9a7205a..af343df`)

**Verdict: both Run 4 substantive findings are resolved. There is one new substantive finding: the example `sku_of(item).upper()`, which `af343df` adds to the guard's docstring, has no test.**

- **What the range changes:** it is one commit, `af343df`, and it changes only `tests/test_sku_normalization_guard.py`. `shop/` has not changed since `a539df0`.
- **Tests:** all 31 pass at HEAD, and all 30 pass at `9a7205a`. `results/tests-after.txt` shows 31.
- **How I worked:** I changed nothing in the repository. All experiments ran on `git archive` copies in the scratchpad.
- **Skills:** I loaded `final-review` and used its form. The cited sections of `pythondoc-authoring` and `test-authoring` are the ones Run 4 already used. I did not load those skills again for this one-commit range.

### Run 4 findings: are they resolved

| Run 4 finding | Verdict | Shown by |
| --- | --- | --- |
| N1: the rule said "through attributes and subscripts" and left out calls | Holds (resolved) | `:5-7` now read "through calls, attributes, and subscripts", with ``sku_of(item).upper()`` as an example. The plan's Check (`plan.md:40`) says the same. The blind spots at `:14` ("a receiver with no name at its root") and `:13` (`str.upper(sku)`) still agree with the code. My probe: `str(sku).strip()` is not reported, which matches ":8, a name elsewhere in the receiver does not count". The new example has no test; that is filed as S1 below. |
| N2: "in any letter case" had no test | Holds (resolved) | `test_reports_a_sku_name_in_upper_case` (`:89-91`). I changed `"sku" in name.lower()` to `"sku" in name`, and exactly that test fails (`FAILED (failures=1)`, 31 tests). |
| T1: the `sku_normalizations` summary points to the module docstring | Declined | Ledger R23: the rule is stated once on purpose, and the user asked for majors only. |

### Ledger rows: does the evidence support the status

| Id | Status | Evidence supports it? |
| --- | --- | --- |
| F1, F2, B1 | fixed | Yes. `git diff a539df0 HEAD -- shop` is empty. The table tests fail in `results/tests-before.txt`, and the suite passes at HEAD (31 OK). |
| F3 | excluded | Yes. It is minor and in C3, outside "only majors". |
| R1, R4–R7, R9, R10, R12, R13, R16–R18 | fixed | Yes. Earlier runs checked them, and `af343df` touches none of what they cite. I re-ran R16's test at HEAD and it passes. |
| R2 | fixed | Yes. The docstring states the rule, which is now true for calls. |
| R11 | fixed | Yes, now fully. The rule its evidence points to names calls, attributes, subscripts, and letter case. In Run 4 this row was only partly supported. |
| R21 | fixed | Yes. The fix is in `:5-7` and `plan.md:40`. The example it adds is untested; that is new finding S1, not a defect in R21's evidence. |
| R22 | fixed | Yes. The `.lower()`-dropped variant fails the new test, which I reproduced. |
| R3, R8, R19, R23 | declined | Yes. Each is a proposal with no wrong result, outside "only majors". |
| R14, R15, R20 | answered | Yes. History is not rewritten, and each row names where the correction is. |

No row is `open`, and no row's evidence falls short.

### Item 1: comments consistent with the code and with each other

`comment-drift.py 9a7205a HEAD` printed nothing (exit 0) because it does not parse Python, so I tagged the members by hand:
- Module docstring: comment changed.
- `test_reports_a_sku_name_in_upper_case`: added, with no docstring, like its siblings.
- `_receiver_name` and `sku_normalizations`: unchanged.

The docstring is now consistent with the code:
- `_receiver_name` (`:34-35`) follows `ast.Call` to `func`, and the rule now says "through calls".
- "In any letter case" matches `name.lower()` at `:62`.
- The rule's other examples report as stated: `DEFAULT_SKU.strip()` and `sku_of(item).upper()` both do (probe).

No comment narrates the change, no inline comment was added, no term is coined, and no line exceeds 120 characters. Result: none.

### Item 2: claimed cases covered

Two sources claim cases in this range: the `af343df` subject ("walks through calls", "pin letter case") and the rule and examples at `:5-8`.

| Claimed case | Test |
| --- | --- |
| A "sku" name in any letter case (`DEFAULT_SKU.strip()`) | `test_reports_a_sku_name_in_upper_case` (fails on the `.lower()`-dropped variant) |
| Walks through a method-chain call (`sku.strip().upper()`) | `test_reports_a_sku_normalized_outside_canonical_sku` |
| Walks through a call whose callee is a name (``sku_of(item).upper()``, `:7`) | **None.** See S1. |
| Walks through subscripts (`skus[0].upper()`) | `test_reports_an_element_of_a_sku_collection` |
| `line_sku.strip()`, a name containing "sku" | No dedicated test. The same `in` test as `DEFAULT_SKU` covers it. |
| A name elsewhere does not count (`labels[sku].strip()`) | `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` |

- **S1 (substantive): the docstring's example of walking through a call has no test.**
  - Where: `tests/test_sku_normalization_guard.py:7`, the example ``sku_of(item).upper()``.
  - The only call any test walks through is a method call, `sku.strip()` inside `sku.strip().upper()`.
  - My variant of `_receiver_name` follows a call only when `node.func` is an `ast.Attribute`. All 31 tests still pass with it, but `sku_of(item).upper()` is then no longer reported (`[]`).
  - So the case the rule was widened to state, and the one its example names, can regress with every test green. This is the same pattern as Run 4 N2: a claim added to the docstring with nothing that pins it.
  - Request: a test asserting `["x.py:2: sku_of...upper()"]` for `"def g(item):\n    return sku_of(item).upper()\n"`. The alternative is to drop the example and the word "calls" for that form.

Read the other way, every hunk of `af343df` is claimed by its subject. The change adds no command for anyone to run.

### Item 3: boundaries, partitions, and the negative control

- The letter-case partition is now present: an upper-case name is reported, and a lower-case one is reported in the existing tests.
- The "call whose callee is a name" partition is missing (S1).
- Nested subscripts (`skus[0][1].lower()`, which is reported, per my probe) are still untested. That is minor, and the same loop covers them.
- The controls `label.strip()` and `labels[sku].strip()` are present.
- No persisted state, replaced mechanism, or limit is involved.

### Item 3a: level, placement, and the environment

None. The new test runs in-process in the existing `SkuNormalizationGuardTest` and uses its helper.

### Item 4: names by content, not by position

None. `test_reports_a_sku_name_in_upper_case` names its content.

### Item 5: the failure report

None. The new test uses `assertEqual` on lists, so a failure prints both operands.

### Item 6: what the writer says it verified

Ledger R22 and the plan state that the new test fails on a guard that drops `.lower()`. No output file was saved for that run, but I reproduced it: exactly that test fails. For "walks through calls", the writer states no red run, and S1 shows that no such run is possible with the current tests.

### Item 7: siblings of the change

- `_receiver_name` has one caller (`:61`).
- The only other statement of the rule is the plan's Check (`plan.md:40`), and it now matches the docstring.
- The README does not mention the guard.

Result: none.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: The docstring's example ``sku_of(item).upper()`` (walking through a call whose callee is a name) has no test. A guard that walks only through method calls passes all 31 tests. | Substantive | `tests/test_sku_normalization_guard.py:7`, `:34-35` | 2 |

No taste or churn findings. The drift script does not parse Python, so I tagged the Python members by hand.

## After run 5

S1 is ledger row R24, fixed in `bc40f9b` with `test_reports_a_sku_returned_by_a_function`. That test fails on the variant run 5 described (a guard that follows only method calls). The commit adds one passing test and changes no code in `shop/` or in the guard, so final-review was not run a sixth time.
