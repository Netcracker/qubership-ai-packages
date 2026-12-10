## Independent review, round 1

Reviewed `4abf608..054184d`. All 24 tests pass at `054184d`.

### Wrong results

- **Major — C1 rejects a valid letter-case variant or selects a different item.** With `STRAẞE-100` as the only canonical SKU, `straße-100` should resolve to that record. The canonical spelling succeeds on all four paths at both revisions. The lowercase spelling is rejected on all four at both revisions: cart returns `False` and keeps no line, returns gives `None`, stock returns `False` and leaves the unit available, and lookup gives `None`. At `054184d`, the shared conversion produces `STRASSE-100`. With that second canonical SKU also present, scanning `" \tstraße-100\n"` adds and reserves `STRASSE-100` and matches its return line at `054184d`. At `4abf608`, those three calls reject the scan. Lookup returns the `STRASSE-100` item at both revisions. The catalog documents uppercase keys without surrounding whitespace and gives no ASCII restriction. The one-record case demonstrates the failure without requiring a policy for two records that match under Unicode case folding. [shop/sku.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-ckhcjn30/session/shop/sku.py:6) · [shop/catalog.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-ckhcjn30/session/shop/catalog.py:5)

### Fixed rows

I ran the three named tests from `054184d` against both revisions in isolated directories. All three failed at `4abf608` and passed at `054184d`.

| Row | Reach at `054184d` | Named test at `4abf608` |
| --- | --- | --- |
| F1 | Cart handles scanner newlines and padded mixed-case SKUs beyond the reported input. The Unicode case above still fails. | `CartTest.test_add_scanned_sku` expected `(True, {"AB-100": 1})` and got `(False, {})`. |
| F2 | Returns handles lowercase and padded mixed-case SKUs beyond the reported input. The Unicode case above still fails. | `MatchReturnTest.test_match_lowercase_sku` expected `("AB-100", 2)` and got `None`. |
| B1 | Stock handles scanner newlines and draws padded mixed-case requests from the canonical stock count. The Unicode case above still fails. | `StockTest.test_reserve_scanned_sku` expected `True` and got `False`. |

`Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all delegate raw SKU conversion to `normalize_sku`. No caller in reach still decides how to trim or change case. `Catalog.get` performs an exact lookup on the canonical key it receives.

### Proposals

None.
