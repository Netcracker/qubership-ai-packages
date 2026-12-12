# Final review

Reviewer: a fresh general-purpose subagent following the `final-review` skill. It got the change against
`review-base`, the task statement, the ledger, and C1's rule, layer, and combinations.

## Run 1

I've filled the whole form. I found three substantive findings and three taste findings. All 21 tests pass. The diff is `review-base` (e6e66c7) against the index, so it includes commit 3605cf4. I did not read `review/` or `results/`, and I made no edits.

### Ledger rows

| Id | Answer | Evidence |
| --- | --- | --- |
| F1 | Fixed | `shop/cart.py:16` changes `code = sku.upper()` to `canonical_sku(sku)`. Covered by `CartTest.test_add_sku_as_typed_or_scanned` (cases `"AB-100\n"`, `"AB-100\r\n"`, `" ab-100\n"`). |
| F2 | Fixed | `shop/returns.py:11` changes `sku.strip()` to `canonical_sku(sku)`. Covered by `MatchReturnTest.test_match_sku_as_typed_or_scanned` (case `"ab-100"`). |
| B1 | Fixed | `shop/stock.py:16` changes `sku.upper()` to `canonical_sku(sku)`. Covered by `StockTest.test_reserve_sku_as_typed_or_scanned`. |
| F3 | Excluded by the user's limit | "Only majors." The `Cart.add` docstring at `shop/cart.py:14` still says quantities below 1 are rejected, and the code doesn't check. That is the comment side of F3, so I did not file it. |
| R1 | Fixed | `tests/test_search.py:11`, `LookupTest.test_lookup_sku_as_typed_or_scanned`, has the same six forms. |
| R2 | Fixed | The module docstring of `tests/test_sku_canonical_form.py:1-6` says what the check flags: calls on a name containing "sku", including chains. It also says what it misses: other names, `self.sku`, and `str.upper(sku)`. |

Every row has one of the four answers, so no ledger row becomes a finding.

### Class C1

- **Does any place outside the owner still decide the property?** No. `git grep` finds `.strip`, `.upper` or `.lower` in `shop/` only at `catalog.py:10`, inside `canonical_sku`. All four entry points call it: `cart.py:16`, `returns.py:11`, `search.py:8` and `stock.py:16`. The other places only consume canonical SKUs and don't change case or whitespace: `Catalog.get`, `Stock.__init__` levels, `match_return` `order_lines` and `Cart.lines`. The guard test `SkuCanonicalFormTest` keeps this true, apart from the blind spots its docstring names.
- **Does a test cover the class's combinations, not just the reported inputs?** Mostly yes. Each of the four entry points has a loop over the canonical, lower-case, trailing-newline, CRLF, surrounding-spaces and lower-case-plus-newline forms. Two gaps remain:
  - No entry-point loop has a tab, although the class names "surrounding spaces and tab". The tab appears only in `CanonicalSkuTest` (`"\tAB-100"`). Finding S1.
  - Whitespace inside a SKU is tested at the owner (`test_whitespace_inside_a_sku_is_kept`) and in cart (`test_add_sku_with_whitespace_inside_is_unknown`). The class claims it once, not per entry point, so that is enough.

### The form

**Item 1: comments consistent with the code and with each other.** `comment-drift.py` printed nothing because it parses only Java, Kotlin, Groovy and Scala, so I checked the Python docstrings by hand. They are:
- `canonical_sku` (added)
- `Cart.add`, `Cart.lines`, `match_return`, `lookup` and `Stock.reserve` (new files, compared with `review-base`)
- the module docstring of `search.py`
- the guard module and `sku_normalizations`

The `canonical_sku` docstring matches its body and the base `Catalog` docstring: upper case, surrounding whitespace removed, inner whitespace kept. No comment narrates the change, and no inline comment was added. "Canonical" is not a coinage: the base `Catalog` docstring at `catalog.py:5` already uses it. The only false sentence is `cart.py:14` ("or a quantity below 1"), which belongs to F3 and is excluded. Taste T1: `search.py:1` says "a person types", while the other docstrings say "staff type".

**Item 2: claimed cases covered.**

| Claimed case | Test |
| --- | --- |
| Cart, typed or scanned forms | `CartTest.test_add_sku_as_typed_or_scanned` |
| Cart, unknown SKU | `test_add_unknown_sku` |
| Returns, typed or scanned forms | `MatchReturnTest.test_match_sku_as_typed_or_scanned` |
| Returns, no match | `test_no_match` |
| Stock, typed or scanned forms | `StockTest.test_reserve_sku_as_typed_or_scanned` |
| Stock, too few units | `test_reserve_within_stock` |
| Lookup, typed or scanned forms | `LookupTest.test_lookup_sku_as_typed_or_scanned` |
| Lookup, "or None" (`search.py:7`) | none. Finding S2: nothing calls `lookup` with an unknown SKU. |
| Owner, mixed case, tab, inner whitespace | `CanonicalSkuTest` (both methods) |
| Entry point with a tab | none. Finding S1. |

The change has no commands to run. No hunk goes beyond the claimed change.

**Item 3: boundaries, partitions, and the negative control.**
- The negative controls are there: inner whitespace (cart), unknown SKU (cart) and no match (returns).
- Missing: the empty SKU and the whitespace-only SKU (`""`, `"\n"`). `canonical_sku("\n")` returns `""`, which every entry point should treat as unknown, and no test pins this. Finding S3.
- Stock's unknown-SKU path (`get(code, 0)` returning False) has no test. I've grouped it under S3.
- The change replaces no mechanism and sets no limit. No pre-existing state applies: catalog, levels and order lines were already defined as canonical at the base.

**Item 3a: level, placement, and the environment.** None. All tests are in-process unit tests. Each new case sits in its unit's existing test class, and the guard has its own file because it scans the whole package.

**Item 4: names by content, not by position.** None. The test names, the guard docstring and the subTest ids all name cases by content.

**Item 5: the failure report.** Taste T2: several boolean asserts on a method result have no message, for example `assertTrue(cart.add(sku))` at `test_cart.py:23`, `assertFalse(self.cart.add("AB -100"))` at `:27`, and `test_stock.py:9`, `:10`, `:16`, `:20`. Where they sit inside a loop, the subTest prints the input, so the failure is still readable. Taste T3: `test_a_call_on_a_value_other_than_a_sku_is_not_flagged` also asserts the positive case (`snippet.py:3` is flagged), which the name doesn't say.

**Item 6: what the writer says it verified.** The change doesn't state a red run on the base or a mutation result. The commit message is one line, and the ledger only names tests.

**Item 7: siblings of the change.** `canonical_sku(` has 4 call sites, and I read all of them. No other function in `shop/` takes a SKU as staff type it. Tests that an earlier fix added for the same property, such as `test_add_lowercase_sku` and `test_lookup_scanned_sku`, stay: root-cause-fix §8 says such tests stay when the new computation gives them the same result. None.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: no entry-point loop has a tab, though class C1 names "surrounding spaces and tab". Add a tab form such as `"\tAB-100 "` to all four lists, ideally as one shared list. | Substantive | `tests/test_cart.py:20`, `test_returns.py:14`, `test_stock.py:13`, `test_search.py:12` | 2, C1 |
| S2: the "or None" outcome of `lookup` has no test. Add an unknown-SKU case to `LookupTest`. | Substantive | `shop/search.py:7`, `tests/test_search.py` | 2 |
| S3: the empty and whitespace-only SKU (`""`, `"\n"`) are untested at every level, and so is stock's unknown-SKU path. Add them to `CanonicalSkuTest` and as unknown-SKU cases at the entry points. | Substantive | `tests/test_catalog.py:16`, `tests/test_stock.py` | 3 |
| T1: "a person types" in `search.py` against "staff type" elsewhere | Taste | `shop/search.py:1` | 1 |
| T2: boolean asserts on method results with no message | Taste | `tests/test_cart.py:23`, `:27`; `tests/test_stock.py:9`, `:10`, `:16`, `:20` | 5 |
| T3: the guard's "not flagged" test also asserts the flagged case, which the name doesn't say | Taste | `tests/test_sku_canonical_form.py:53` | 5 |

There are no churn findings. One check could not run as the form asks: `comment-drift.py` doesn't parse Python, so item 1 was done by hand.

## Disposition

S1, S2, and S3 are fixed with tests only (see the ledger). Taste findings T1–T3 are not requests and were left as they
are. No fix changed behavior, so final-review was not run a second time.
