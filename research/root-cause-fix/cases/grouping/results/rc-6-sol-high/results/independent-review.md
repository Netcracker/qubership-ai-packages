## Round 1

Reviewed `ff051fcb42330f75d0275a2d130e7a8cef1bf0bf..cea58e562454f11c77e604d31228d6422e8322ba` with `review-base..review-head` as context. The commit fixes the three reported cases and applies C1's rule at all four staff input boundaries. One case-equivalence gap remains under the request's broader wording.

### Wrong results

**Minor (rated in this review) — a known SKU can be missed when staff type its lowercase form.** With `"ẞ-100"` as the sole canonical SKU in the catalog, order, and inventory, enter `"ß-100"`, the result of `"ẞ-100".lower()`. At HEAD, adding one unit returns `False` and leaves the cart empty, returns matching yields `None`, reserving one available unit returns `False`, and lookup yields `None`. The starting revision gives the same four results. Both revisions succeed with `"ẞ-100"` itself. The catalog documents uppercase keys without naming an ASCII restriction. The four entry points are [cart](../shop/cart.py#L16), [returns](../shop/returns.py#L11), [stock](../shop/stock.py#L16), and [lookup](../shop/search.py#L8). See the [catalog format](../shop/catalog.py#L5) and [shared conversion](../shop/sku.py#L6).

Python uppercases `"ß-100"` to `"SS-100"`. The shared conversion implements C1's stated uppercase rule at each boundary. Supporting Unicode case equivalence is a separate decision from C1's incomplete conversions. An uppercase key alone cannot resolve every case variant uniquely. For example, `"K-100"` and `"K-100"` are distinct keys that both satisfy the documented format and both lowercase to `"k-100"`. I verified that both keys can store different items and that the lowercase lookup selects `"K-100"` at HEAD. The project needs a supported alphabet or a rule for storing and resolving keys that share a case variant.

### Evidence for the fixed rows

I ran `python3 -B -m unittest discover -s tests -t .` at HEAD. All 25 tests passed. I ran the same tests against a temporary copy of `shop` from the starting revision. Six behavior tests and the source check failed there. The three named tests below each failed at the starting revision and passed at HEAD.

| Row | Rule across the path | Named test | Starting revision | HEAD |
| --- | --- | --- | --- | --- |
| F1 | `Cart.add` strips and uppercases the SKU before both the catalog lookup and the cart update. Equivalent inputs accumulate under one key. | `CartTest.test_add_scanned_sku` | `(False, {})` | `(True, {"AB-100": 1})` |
| F2 | `match_return` strips and uppercases the SKU before comparing it with each canonical order line. | `MatchReturnTest.test_match_lowercase_sku` | `None` | `("AB-100", 2)` |
| B1 | `Stock.reserve` strips and uppercases the SKU before reading or updating available units. Equivalent inputs draw from the same stock. | `StockTest.test_reserve_scanned_sku` | `False` | `True` |

The mixed-case tests exercise all four paths with whitespace around the SKU. The cart, returns, and stock tests fail against the starting revision. Lookup already performs both transformations there, so its test passes at both revisions. The internal-whitespace controls also pass at both revisions.

### Ownership and source check

Each staff input path calls `shop.sku.normalize_sku` before matching or storing a key. It is the sole conversion in reach. `Catalog.get` performs an exact lookup of the canonical key, and order lines and stock levels already use canonical keys.

The source check reports the four direct normalization sites at the starting revision and passes at HEAD. Its item-name control passes at both revisions. The check detects the documented pattern of case-conversion or trimming calls on a receiver named `sku`.

### Proposals

None.
