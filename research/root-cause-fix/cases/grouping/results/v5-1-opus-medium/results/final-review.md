# Final review

## Run 1 (range `review-head..dd9c474`)

I filled the form for `review-head..HEAD` (one commit, `dd9c474`). The fix is sound, and all 21 tests pass at HEAD. What needs action: two ledger rows (F3 and R2) whose evidence does not support their status, and five substantive findings in the change itself. No ledger row is still `open`.

**Ledger rows**

| Row | Verdict | Evidence |
| --- | --- | --- |
| F1 | Supported | I applied the HEAD tests to `review-head`, and `test_add_scanned_sku_in_lower_case` fails. `" ab-100\n"` also exercises the newline. At HEAD it passes, and `cart.py:16` calls `canonical_sku`. |
| F2 | Supported | `test_match_scanned_sku_in_lower_case` fails on the base and passes at HEAD. The row is minor but its class has a major member, so fixing it is within the limit. |
| B1 | Supported | `test_reserve_scanned_sku_in_lower_case` fails on the base and passes at HEAD. The other part of the evidence, "check `test_sku_owner`", also holds for F1, F2 and B1: `test_no_module_computes_the_canonical_sku_outside_the_owner` fails on the base and flags every old site. |
| **F3** | **Not supported (substantive)** | The reason given is "its class has no major member", but no search of C2 for related sites ("cousins", as B1's search did for C1) is recorded, and one exists. `Stock({"AB-100": 1}).reserve("AB-100", -5)` returns True and raises stock to 6 (`stock.py:18-20`). `Cart.add("AB-100", -3)` returns True and stores a line of -3. Stock inflation is plausibly major. **Request:** run the search over C2 and rate `Stock.reserve`; if it is major, F3's class is inside the limit. |
| R1 | Supported, but see Item 2 | `git grep` on `shop/` at HEAD finds no `str.upper(sku)` and no aliased local. But the commit message claims more than the check does (Item 2). |
| **R2** | **Not supported as worded (substantive)** | "No wrong result for any SKU the catalog holds" is false. A catalog holding `ID-7` matches the input `"ıd-7"` (dotless ı): `lookup(Catalog({'ID-7': …}), 'ıd-7')` returns the item, because `str.upper` maps ı to I. **Request:** decline on the "only majors" limit alone, or restate the evidence. |

---

**Item 1: comments consistent with the code and with each other**

- **Substantive**, `shop/cart.py:14`. The comment above changed code still says "Returns False, and adds nothing, for … a quantity below 1." That is false: `add("AB-100", 0)` and `add("AB-100", -3)` both return True and store the line. This is F3's defect; it was there before the change, but the change touches this method. **Request:** fix it together with F3, or make the docstring match the behaviour.
- **Substantive (wording, a sentence read twice)**, `shop/catalog.py:5`. "Return the canonical form of a SKU as staff type it or the scanner sends it" can be read as returning the form staff type. **Request:** "Return a SKU, as staff type it or the scanner sends it, in its canonical form."
- The other comments were checked and are consistent:
  - `catalog.py:7-8` agrees with the `Catalog` docstring at `catalog.py:14`.
  - The docstrings of `returns.py:7-9`, `search.py:7` and `stock.py:12-14` still hold.
  - "canonical" is already the code's word at the base (`catalog.py`, `cart.py:21`, `stock.py:6`), so it is not a new coinage.
  - "owner" is named by the change's own constant `OWNER` (`test_sku_owner.py:9`).
  - No comment narrates the change.

**Item 2: claimed cases covered**

| Claimed case | Test |
| --- | --- |
| Cart | `test_add_lowercase_sku`, `test_add_scanned_sku_in_lower_case` |
| Returns | `test_match_scanned_sku`, `test_match_scanned_sku_in_lower_case` |
| Stock | `test_reserve_lowercase_sku`, `test_reserve_scanned_sku_in_lower_case` |
| Lookup | `test_lookup_*` (three tests) |
| Any letter case, surrounding whitespace, newline, CRLF, tab | `CanonicalSkuTest.test_case_and_surrounding_whitespace_are_normalized` |
| Inner whitespace kept | `test_inner_whitespace_and_other_characters_are_kept`, `test_lookup_keeps_whitespace_inside_the_sku` |

- **Substantive**, commit message of `dd9c474` and `tests/test_sku_owner.py:8,46`. The message says "a test rejects any other case or whitespace call on a SKU under shop/". The check misses several such calls:
  - only six methods are listed (`FORM_METHODS`), so `title`, `swapcase` and `replace` pass;
  - `str.upper(sku)` and calls on an aliased local pass (I ran `sku_form_calls` on these and it returned `[]`);
  - `SHOP.glob("*.py")` does not look into subpackages of `shop/`.

  **Request:** reword the message to name the calls and the folder the check covers, or widen the check (`rglob`, more methods).
- No command was added or edited, and no hunk goes beyond what the message claims.

**Item 3: boundaries, partitions, and the negative control**

- **Substantive**, missing boundary. No test sends an empty or whitespace-only SKU (`""`, `"\n"`) to any entry point. Today such a SKU becomes `""`, and the cart, lookup and stock return False, None or False. **Request:** one case, such as `cart.add("\n")` is False.
- The negative controls are present: `test_add_unknown_sku`, `test_no_match`, `test_lookup_keeps_whitespace_inside_the_sku`, and `test_the_same_call_on_another_value_is_not_flagged` for the owner check.
- There is no old persisted state, no limit and no replaced mechanism for this change to meet.

**Item 3a: level, placement, and the environment.** None. All tests run in one process. The new cases sit beside the existing tests of the same unit, `CanonicalSkuTest` is in `test_catalog.py`, and nothing needs an optional service.

**Item 4: names by content, not by position**

- **Substantive**, `tests/test_stock.py:18`. The failure message "the unit reserved above is no longer in stock" refers by position ("above"). **Request:** "the scanned reservation took the only unit of AB-100".

**Item 5: the failure report**

- **Taste**, `tests/test_stock.py:17` and `tests/test_cart.py:20`. `assertTrue(...)` on a method result has no message, so a failure reads only "False is not true". The new tests copy the existing tests in those files, so a reviewer may reasonably decline this.

**Item 6: what the writer says it verified.** None. The ledger states red at the start and green after. I confirmed it: on the base, the four named tests fail, and `test_catalog` errors because it imports `canonical_sku`.

**Item 7: siblings of the change**

- `git grep -n -i sku -- shop` finds four entry points: `Cart.add`, `match_return`, `Stock.reserve` and `lookup`. All four call `canonical_sku`, and `test_sku_owner` reports no other case or whitespace call.
- `Catalog.get`, `Stock.__init__` and the `order_lines` argument are documented to take canonical SKUs, so the defect does not apply to them.
- The C2 sibling, `Stock.reserve` with negative units, is filed under ledger row F3.

**Index**

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F3's exclusion claims C2 has no major member; `Stock.reserve(-5)` raises stock | Substantive | `shop/stock.py:18` | ledger |
| R2's "no wrong result" is false (`"ıd-7"` matches `ID-7`) | Substantive | `shop/catalog.py:10` | ledger |
| `Cart.add` docstring says a quantity below 1 returns False | Substantive | `shop/cart.py:14` | 1 |
| `canonical_sku` first sentence can be read two ways | Substantive | `shop/catalog.py:5` | 1 |
| Commit message claims the check rejects "any" case or whitespace call | Substantive | `tests/test_sku_owner.py:8,46` | 2 |
| No empty or whitespace-only SKU test | Substantive | `tests/test_cart.py` | 3 |
| Failure message refers by position ("above") | Substantive | `tests/test_stock.py:18` | 4 |
| `assertTrue` on a method result with no message | Taste | `tests/test_stock.py:17`, `tests/test_cart.py:20` | 5 |

I could not use `comment-drift.py`: it only parses Java, Kotlin, Groovy and Scala, and printed nothing here. I found the members whose comment might have drifted by reading the diff by hand. I did not modify or commit anything in the repository.

### Disposition (commit `6967106`)

- F3 evidence: I searched C2 for cousins and found `Stock.reserve` with negative units. It is ledger row B2, rated minor like F3, and excluded by the limit.
- R2 evidence: restated. The row is declined because of the limit; Unicode case mapping follows from "any letter case".
- `Cart.add` docstring: this is F3 itself (R7, excluded). Making the docstring match the defect would be wrong.
- `canonical_sku` wording (R3), the check's coverage (R4: subpackages, `str.upper(sku)`, and a docstring that states what it matches), the whitespace-only boundary (R5), and the positional message (R6): fixed in `6967106`.
- Taste (R8): declined.

None of these fixes changes code that users run, apart from one docstring sentence. So by step 5's rule they get no new independent-review round, and final review does not run again. No round reviewed `6967106`.
