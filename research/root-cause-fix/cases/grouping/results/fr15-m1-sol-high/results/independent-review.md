# Round 1

Reviewed `review-head..1b71a76` with `review-base..review-head` as context. The fix centralizes case and whitespace handling across all four entry points. It exposes a cart quantity regression and leaves a Unicode case variant unresolved.

## Wrong results

- **Minor · Newly reachable invalid cart quantity · `shop/cart.py:16`, `shop/cart.py:19`.** Start with an empty cart and a catalog containing `"AB-100"`. `add("AB-100\n", 0)` returns `False` with `{}` at `review-head` and `True` with `{"AB-100": 0}` at `1b71a76`. With quantity `-1`, the same call returns `False` with `{}` at `review-head` and `True` with `{"AB-100": -1}` at `1b71a76`. The docstring requires `False` and no new line for quantities below one. The canonical input already exposed the missing validation in F3. Normalization extends the wrong result to a scanner path that previously rejected these quantities.
- **Minor · Lowercase sharp S fails to match a canonical SKU · `shop/sku.py:6`.** Store `"ẞ-100"` as the only key. It satisfies the catalog's uppercase and whitespace requirements. Python reports that `"ẞ-100".isupper()` is `True`, `"ẞ-100".upper()` is `"ẞ-100"`, and `"ẞ-100".lower()` is `"ß-100"`. The task requires any letter case, so the lowercase input and its scanner-padded form must resolve to that record. At both revisions, `Cart.add` returns `False` with `{}`, `match_return` returns `None`, `Stock.reserve` returns `False` with one unit in stock, and `lookup` returns `None`. At the fix, the shared `upper()` call produces `"SS-100"`. The canonical `"ẞ-100"` input succeeds on all four paths at both revisions. If both `"SS-100"` and `"ẞ-100"` exist, Unicode case folding gives them the same comparison key, so resolving ambiguous input requires a project policy. The singleton case has a unique matching record.

## Fixed ledger rows

The general transformation applies at each entry point and covers the fixture's ASCII keys across the case and padding variants. The lowercase sharp S case limits the class rule across its full reach.

| Row | Reach | Does its named test fail without the fix? |
| --- | --- | --- |
| F1 | Cart handles scanner, leading-only, and mixed-case padded inputs with positive quantities and updates the canonical line. The two findings above affect this entry point. | Yes. `CartTest.test_add_scanned_sku` observes `(False, {})` at `review-head` and `(True, {"AB-100": 1})` at `1b71a76`. |
| F2 | Returns handle case and surrounding whitespace together, with the Unicode exception above. | Yes. `MatchReturnTest.test_match_lowercase_or_mixed_case_sku` observes `None` at `review-head` and `("AB-100", 2)` at `1b71a76` for both its lowercase and padded mixed-case inputs. |
| B1 | Stock handles case and surrounding whitespace together and uses the canonical stock level, with the Unicode exception above. | Yes. `StockTest.test_reserve_decrements_canonical_stock_for_a_padded_sku` observes `(False, True)` at `review-head` and `(True, False)` at `1b71a76` for both its scanner and padded mixed-case inputs. The second return value comes from a retry using the canonical key. |

## Ownership and check evidence

`Cart.add`, `match_return`, `Stock.reserve`, and `lookup` each call `shop.sku.normalize_sku`. `Catalog.get` receives a canonical string and uses exact dictionary lookup. Returns compare the normalized string with the stored line key, and stock reads the stored key directly. The production code has one owner of the case and whitespace transformation.

I ran `python3 -m unittest discover -s tests -t .` with the `1b71a76` tests on both revisions. All 22 tests pass at `1b71a76`. At `review-head`, the run reports seven failing behavior cases and one architecture failure. The architecture failure identifies direct calls at `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6`, and `shop/stock.py:14`. The item-name control passes at both revisions, and the standalone architecture suite passes both tests at `1b71a76`. The lookup behavior tests pass at both revisions for their tested inputs.

## Proposals

None.

# Round 2

Reviewed `1b71a76..ef1403f` with `review-base..1b71a76` as context. The cart quantity guard fixes F3 and F4. All 24 tests pass at `ef1403f`.

## Wrong results

There are no new wrong results in the two fixed classes. The known Unicode case-mapping defect remains in the separately excluded class C3.

- **Minor · F5 · `shop/sku.py:6`.** With `"ẞ-100"` as the only stored SKU, both `"ß-100"` and `" ß-100\n"` should resolve to it. At `review-head`, `1b71a76`, and `ef1403f`, cart addition returns `False` with an empty cart, returns matching yields `None`, stock reservation returns `False` and a subsequent canonical reservation consumes the remaining unit, and lookup returns `None`. The exact canonical input succeeds on all four paths at each revision. At both commits with the shared helper, Python uppercases `"ß-100"` to `"SS-100"`. The same normalization still handles the supported case and padding variants of the fixture's ASCII keys.

## Fixed ledger rows

Each C1 entry point applies the shared case and whitespace transformation to every SKU it accepts. F5 limits the claim across the full letter-case range. C2 applies across the cart's supported, ordered quantities, including fractional values, and across both empty and populated carts. At `ef1403f`, I ran all combinations of canonical, scanned, padded mixed-case, and unknown SKU inputs with quantities `-1`, `0`, `0.5`, `1`, and `2` on an empty cart and a cart with an existing line.

| Row | Reach | Does its named test fail without the relevant fix? |
| --- | --- | --- |
| F1 | Cart resolves canonical, lowercase, and mixed-case fixture keys with or without surrounding whitespace. It updates the canonical line for a valid quantity. The excluded F5 mapping applies here. | Yes. `CartTest.test_add_scanned_sku` sees `(False, {})` at `review-head` and `(True, {"AB-100": 1})` at both `1b71a76` and `ef1403f`. |
| F2 | Returns matching applies the shared transformation to all inputs before comparing with canonical order lines. The excluded F5 mapping applies here. | Yes. `MatchReturnTest.test_match_lowercase_or_mixed_case_sku` sees `None` at `review-head` and `("AB-100", 2)` at both later revisions for each of its two inputs. |
| B1 | Stock reservation applies the shared transformation before checking availability and decrements the canonical stock record on success. The excluded F5 mapping applies here. | Yes. `StockTest.test_reserve_decrements_canonical_stock_for_a_padded_sku` sees `(False, True)` at `review-head` and `(True, False)` at both later revisions for its scanner and padded mixed-case inputs. The second result comes from a retry with the canonical SKU. |
| F3 | `Cart.add` rejects a quantity below one for every SKU spelling that resolves, including when a cart line already exists. A quantity of one and a quantity above one both succeed for a known SKU. | Yes. `CartTest.test_add_rejects_quantity_below_one` sees `(True, {"AB-100": 0})` for canonical zero at both `review-head` and `1b71a76`, and `(False, {})` at `ef1403f`. Canonical minus one and the existing-line test with `0.5` also fail before the quantity fix and pass afterward. |
| F4 | The same guard protects scanner and other normalized inputs with quantities below one. | Yes. `CartTest.test_add_rejects_quantity_below_one` sees `(True, {"AB-100": 0})` and `(True, {"AB-100": -1})` at `1b71a76` for the scanned zero and minus-one cases. Both give `(False, {})` at `ef1403f`. At `review-head` they give `(False, {})` because the catalog lookup misses the newline-padded input. |

## Ownership and check evidence

- **C1.** `normalize_sku` is the sole owner of staff and scanner case and whitespace normalization. `Cart.add` and `lookup` use `Catalog.get` for exact lookup of the normalized key. Returns matching compares the normalized value with canonical order-line keys. `Stock.reserve` uses exact lookup of the normalized stock key. The standalone architecture check and its item-name control both pass at `ef1403f`. The check matches direct transformations on a receiver named `sku` as recorded in the plan.
- **C2.** `Cart.add` is the sole owner of the cart's minimum-quantity decision. It makes the decision before writing `_lines`. The constructor initializes cart state, and `Cart.lines` returns a copy. Stock reservations and order-line quantities are governed by their respective operations.

## Proposals

None.
