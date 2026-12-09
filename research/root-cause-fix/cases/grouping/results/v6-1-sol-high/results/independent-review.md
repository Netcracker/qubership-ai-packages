# Round 1

Reviewed `4191273..1de626a` in the context of `review-base..review-head`. The full suite passed all 18 tests at `1de626a` with `python3 -m unittest discover -s tests -t . -v`.

## Wrong results

- **Major. A Unicode case variant can miss the item or select a different return line.** `shop/sku.py:3` maps `ß-100` to `SS-100` even though `ẞ-100` lowercases to `ß-100`. The catalog contract allows uppercase, trimmed keys and gives no ASCII restriction (`shop/catalog.py:5`). With only `ẞ-100` in the relevant data, at both `1de626a` and `4191273` adding and reserving `ß-100` return `False`, and matching a return and looking up the item return `None`. With both `("ẞ-100", 2)` and `("SS-100", 3)` in the order, `match_return(lines, "ß-100")` returns `("SS-100", 3)` at `1de626a` and `None` at `4191273` (`shop/returns.py:11`). The shared implementation follows C1’s uppercase conversion rule. The task’s promise of any letter case needs a rule for Unicode case variants and collisions between existing keys.

## Fixed ledger rows

All three fixes apply the recorded C1 conversion across the paths in reach. The named regression evidence fails against `4191273` and passes at `1de626a` for each reported input. The Unicode case above limits what that rule delivers for the broader task.

| Row | Reach and named evidence |
| --- | --- |
| F1 | `Cart.add` uses the shared conversion before the catalog lookup and uses that canonical key when storing the cart line (`shop/cart.py:16–19`). `test_add_uses_the_canonical_sku_as_the_cart_key` fails before the fix on `"AB-100\n"` with an empty cart. After the fix it returns `True` and the lines are `{"AB-100": 1}`. The same test covers other whitespace and case combinations. |
| F2 | `match_return` uses the shared conversion before comparing with any canonical order line (`shop/returns.py:11–14`). `test_match_return_uses_the_canonical_order_key` fails before the fix on `"ab-100"` because it returns `None`. After the fix it returns `("AB-100", 2)`. The test also covers mixed case with scanner whitespace. |
| B1 | `Stock.reserve` uses the shared conversion for both the availability lookup and the debit (`shop/stock.py:16–20`). `test_reserve_debits_the_canonical_stock_key` fails before the fix on `"AB-100\n"` because it returns `False` with one unit in stock. After the fix it returns `True` and a subsequent reservation using `"AB-100"` returns `False`. The test exercises the same debit with other inputs. |

## Ownership and check

The cart, returns, stock, and item lookup all use `normalize_sku` for raw SKU conversion. Item lookup’s named behavior test passes at both commits. `Catalog.get` reads canonical keys directly under its documented contract. No production path in reach still computes the conversion outside `shop/sku.py:3`.

The check reports the four former direct conversions at `4191273` and passes at `1de626a`. The label control passes at both commits. This matches the check’s recorded scope.

## Proposals

- Add a positive interior-whitespace case with a matching stored key, such as `"\tAb- 100\n"` against `"AB- 100"`. I verified that all four paths handle it at `1de626a`. The current tests cover the complementary case where interior whitespace distinguishes the input from the stored key.
- If future SKU conversions begin using aliases, extend the AST check to follow those aliases. Today an injected `code = sku` followed by `code.strip().upper()` passes the check because the receiver is named `code`. The four former conversions are covered by its documented direct-receiver check, and no production path uses such an alias today.

## Round 2

Reviewed `1de626a..ce023c1` with `review-base..review-head` and `review-head..1de626a` as context. All 23 tests pass at `ce023c1` with `python3 -m unittest discover -s tests -t . -v`. I also ran the inputs below against the production modules at all three revisions.

### Wrong results

- **Major. A previously accepted case variant now misses a unique SKU.** With the sole stored key `I-100`, try `"ı-100"` or `" \tı-100\n"`, where `ı` is U+0131. Python maps `"ı".upper()` to `"I"`, while `"ı".casefold()` and `"I".casefold()` differ. At `ce023c1`, cart and stock return `False`, the cart stays empty, and returns and lookup return `None`. At `1de626a`, cart adds under `I-100`, stock debits `I-100`, returns finds `("I-100", 2)`, and lookup yields `("Dotless", 900)` for both inputs. Lookup also accepts both inputs at `review-head`. The revised case-fold rule loses the uppercase match even with a single candidate. [shop/sku.py:20](../shop/sku.py#L20)
- **Major. Cart and lookup bypass the existing catalog lookup interface.** Pass `{"AB-100": ("Mug", 900)}` as the catalog and enter `"ab-100"`. At `ce023c1`, both entry points raise `AttributeError` because the dictionary has `get` and lacks `find`. At `review-head` and `1de626a`, the cart adds under `AB-100` and lookup returns `("Mug", 900)`. A `Catalog` subclass whose `get("AB-100")` returns `None` also changes behavior. Both earlier revisions decline the add and return `None` from lookup. The reviewed head adds and returns the hidden item because the new method reads `_items` directly. [shop/cart.py:13](../shop/cart.py#L13) · [shop/search.py:5](../shop/search.py#L5) · [shop/catalog.py:18](../shop/catalog.py#L18)
- **Minor. Returns can reinterpret an iterable of order lines as a mapping.** For `match_return(dict.fromkeys([("AB-100", 2)]), "AB-100")`, iterating the argument yields the order line `("AB-100", 2)`. Both `review-head` and `1de626a` return that line. At `ce023c1`, the shared matcher instead iterates mapping entries and calls `casefold()` on the tuple key, raising `AttributeError`. [shop/returns.py:11](../shop/returns.py#L11) · [shop/sku.py:13](../shop/sku.py#L13) · [shop/sku.py:26](../shop/sku.py#L26)

### Ledger rows and evidence

| Row | Reach and named evidence |
| --- | --- |
| F1 | The cart resolves the key before recording the line for any input handled by the shared matcher and catalog. `test_add_uses_the_canonical_sku_as_the_cart_key` fails at `review-head` on `"AB-100\n"` and passes at `ce023c1`, adding under `AB-100`. [shop/cart.py:13](../shop/cart.py#L13) · [tests-before.txt:81](tests-before.txt#L81) |
| F2 | Returns resolves case and outer whitespace for all supported order-line pairs through the matcher. `test_match_return_uses_the_canonical_order_key` fails at `review-head` on `"ab-100"` with `None` and passes at `ce023c1` with `("AB-100", 2)`. [shop/returns.py:11](../shop/returns.py#L11) · [tests-before.txt:161](tests-before.txt#L161) |
| B1 | Reservations read and debit the resolved stock key for any matching input. `test_reserve_debits_the_canonical_stock_key` fails at `review-head` on `"AB-100\n"` and passes at `ce023c1`. The follow-up reservation using `"AB-100"` confirms the debit. [shop/stock.py:16](../shop/stock.py#L16) · [tests-before.txt:297](tests-before.txt#L297) |
| F4 | Exact selection, unique case-fold selection, and rejection of ambiguous case folds apply across all four entry points through the common matcher. Each named Unicode test fails at `1de626a` when the lone `ẞ-100` key is missed and when `SS-100` is selected from two case-folded candidates. Each passes at `ce023c1`. The dotless-I regression limits the broader case-acceptance claim. [shop/sku.py:12](../shop/sku.py#L12) · [unicode-tests-before.txt](../.git/address-review/1/unicode-tests-before.txt) |

The entry points delegate SKU key selection to `find_sku`, directly or through `Catalog.find`. The exact-key API `Catalog.get` remains outside that staff-input flow. I found no in-reach production path that still decides case or whitespace equivalence outside the matcher. The source check finds the four former direct transformations at `review-head` and passes at `ce023c1`. The unrelated label control passes at both. [check-before.txt](check-before.txt) · [check-after.txt](check-after.txt) · [tests-after.txt](tests-after.txt)

### Proposals

- Preserve previously accepted uppercase matches with a single candidate. Add a dotless-I regression through all four entry points and keep the sharp-S ambiguity cases.
- Preserve the established catalog lookup behavior for get-only catalogs and for subclasses that filter items in `get`. Add coverage at the cart and lookup entry points.
- Keep returns matching on the order-line pairs the argument yields. Exercise a mapping that yields pairs when iterated as well as the existing iterator cases.


## Round 3

Reviewed `ce023c1..bc11be3` with `review-base..review-head` and `review-head..ce023c1` as context. All 26 tests pass at `bc11be3` with `python3 -B -m unittest discover -s tests -t . -v`. I also ran the cases below against the production modules from the compared revisions.

### Wrong results

- **Major. The uppercase fallback returns the last order line for a repeated SKU.** For `match_return(iter([("I-100", 2), ("I-100", 3)]), " \tı-100\n")`, `bc11be3` returns `("I-100", 3)`. Each occurrence overwrites the fallback. The first line is the expected result under C5's repeated-key boundary and the behavior at `1de626a`. Both `review-head` and `ce023c1` return `None` for this spelling. `260cb71` also returns the second line. [shop/sku.py:31](../shop/sku.py#L31) · [shop/returns.py:11](../shop/returns.py#L11)
- **Major. A private catalog key can shadow a SKU exposed by `get`.** Use a `Catalog` subclass initialized with `{"ẞ-100": ("Hidden", 900)}` whose override returns `("Visible", 900)` for `SS-100` and `None` for other keys. Give both clients `"ss-100"`. At `review-head` and `1de626a`, cart adds under `SS-100`, and lookup returns the visible item. At `ce023c1`, cart adds under `ẞ-100`, and lookup returns the hidden item. At `260cb71` and `bc11be3`, cart returns `False` with empty lines, and lookup returns `None`. The adapter chooses `ẞ-100` from private storage and consults `get` only for that key, so neither client reaches the previously successful `get("SS-100")`. [shop/catalog.py:21](../shop/catalog.py#L21) · [shop/catalog.py:27](../shop/catalog.py#L27) · [shop/catalog.py:31](../shop/catalog.py#L31)
- **Major. A catalog that exposes its keys only through `get` still misses a unique sharp S variant.** Use the external storage subclass from B2 with the sole stored item `{"ẞ-100": ("Sharp S", 900)}`, and enter `"ß-100"`. At `bc11be3`, cart returns `False` with empty lines, and lookup returns `None`. Both probe `SS-100`. Both clients accept the same input with a standard `Catalog`. With external storage, `review-head` and `1de626a` also miss, and `ce023c1` and `260cb71` raise `AttributeError`. B2 restores uppercase probes for this class of catalog. The broader F4 matching rule still depends on whether the adapter can enumerate keys. [shop/catalog.py:21](../shop/catalog.py#L21) · [shop/catalog.py:27](../shop/catalog.py#L27) · [shop/sku.py:23](../shop/sku.py#L23)
- **Major. Combining two supported case variants can miss the sole stored SKU.** Store only `ẞI-100` and scan `" ßı-100\n"`. All four entry points miss at `bc11be3`, `260cb71`, `ce023c1`, `1de626a`, and `review-head`. At `bc11be3` they all accept `" ßI-100\n"` and `" ẞı-100\n"` separately. The case fold handles sharp S but distinguishes dotless I. Uppercase handles dotless I but expands the lowercase sharp S to `SS`. The two whole-string comparisons follow the recorded precedence rule. Together they leave out this case covered by the request's any-letter-case wording. [shop/sku.py:23](../shop/sku.py#L23) · [shop/sku.py:31](../shop/sku.py#L31)
- **Minor. A mapping that is itself an order-line iterator still raises.** Pass a single-pass object implementing both `Mapping` and `Iterator`, with `iter(order_lines) is order_lines`. It yields the sole key `("AB-100", 2)` and maps that tuple key to `None`. With input `"AB-100"`, both `review-head` and `1de626a` return the pair. At `ce023c1`, `260cb71`, and `bc11be3`, the resolver calls `casefold()` on the tuple and raises `AttributeError`. Passing the iterator still lets the resolver choose its mapping path for this input. [shop/returns.py:11](../shop/returns.py#L11) · [shop/sku.py:16](../shop/sku.py#L16) · [shop/sku.py:33](../shop/sku.py#L33)

### Ledger rows and evidence

| Row | Named test before its fix | Class rule across its reach at `bc11be3` |
| --- | --- | --- |
| F1 | `test_add_uses_the_canonical_sku_as_the_cart_key` fails at `review-head` on `"AB-100\n"`. Cart leaves the lines empty. [tests-before.txt:92](tests-before.txt#L92) | The original case and whitespace rule reaches all cart inputs through the resolver, and cart stores the selected key. Catalogs with the override or key enumeration behavior above still miss valid items. [shop/cart.py:16](../shop/cart.py#L16) |
| F2 | `test_match_return_uses_the_canonical_order_key` fails at `review-head` on `"ab-100"`, returning `None`. [tests-before.txt:188](tests-before.txt#L188) | Returns applies shared case and whitespace matching to ordinary order-line iterables. The combined Unicode and mapping-iterator cases above remain outside what the fix handles. [shop/returns.py:11](../shop/returns.py#L11) |
| B1 | `test_reserve_debits_the_canonical_stock_key` fails at `review-head` on `"AB-100\n"`, declining the reservation. [tests-before.txt:324](tests-before.txt#L324) | Reservation resolves the key once for availability and the debit. The named test verifies the debit with a second reservation. The combined Unicode spelling still misses the sole stocked key. [shop/stock.py:16](../shop/stock.py#L16) |
| F4 | All four tests ending in `requires_an_exact_or_unambiguous_unicode_sku` fail at `1de626a` on the lone `ẞ-100` or the ambiguous `ẞ-100` and `SS-100` cases. [unicode-tests-before.txt](../.git/address-review/1/unicode-tests-before.txt) | Exact precedence, unique case-fold matches, and ambiguity rejection hold for the key sets the resolver receives. They apply across the four entry points with ordinary inputs. The catalog adapter can hide the applicable keys from the resolver, and the mapping-iterator path fails while reading its keys. [shop/sku.py:15](../shop/sku.py#L15) |
| F7 | Both dotless I cases fail in each of the four Unicode tests at `ce023c1`. [compat-tests-before.txt](../.git/address-review/1/compat-tests-before.txt) | The uppercase fallback runs across all four entry points when no folded key matches. It preserves the ambiguity control, but returns the wrong value for a repeated order key and leaves the combined spelling unmatched. [shop/sku.py:31](../shop/sku.py#L31) |
| F8 | `test_cart_and_lookup_accept_catalogs_with_get` raises for both client types at `ce023c1`. `test_cart_and_lookup_respect_catalog_get_overrides` fails because both clients expose a hidden item. [compat-tests-before.txt](../.git/address-review/1/compat-tests-before.txt) | Both clients call `get` for the selected key, and the named tests pass. A base-storage key can still prevent either client from calling `get` for the public key that worked before. [shop/catalog.py:21](../shop/catalog.py#L21) |
| F9 | `test_match_return_reads_order_lines_by_iteration` raises `AttributeError` at `ce023c1` for a dictionary that yields order-line pairs. [compat-tests-before.txt](../.git/address-review/1/compat-tests-before.txt) | A regular dictionary, list, and iterator supply order lines through iteration. An object that is both an iterator and a mapping still enters the mapping branch. [shop/returns.py:11](../shop/returns.py#L11) · [shop/sku.py:16](../shop/sku.py#L16) |
| B2 | The `ExternallyStoredCatalog` cases in `test_cart_and_lookup_accept_catalogs_with_get` raise `AttributeError` in both clients at `260cb71`. Both pass at `bc11be3`. [external-catalog-before.txt](../.git/address-review/1/external-catalog-before.txt) | Subclasses without `_items` now reach `get` for the legacy uppercase probe. Their Unicode behavior still depends on key enumeration, and the broader C4 override case remains. [shop/catalog.py:21](../shop/catalog.py#L21) |

### Ownership and check

All four entry points delegate case and whitespace comparisons to `find_sku`. The catalog adapter decides which keys enter that comparison. It uses private `_items` for a `Catalog` and an empty set of entries for a get-only catalog, so its decision affects which public keys can match. The adapter is also the sole caller of `get` in the staff-input catalog paths. For returns, the Mapping branch in `find_sku` still makes part of the order-line input decision assigned to `match_return` in C5. [shop/catalog.py:21](../shop/catalog.py#L21) · [shop/sku.py:16](../shop/sku.py#L16) · [shop/returns.py:11](../shop/returns.py#L11)

The source check reports the four former direct transformations at `review-head` and passes at `bc11be3`. The label control passes before and after. The check covers direct transformations of `sku`. The catalog candidate and iterator dispatch decisions occur outside that check's scope. [check-before.txt](check-before.txt) · [check-after.txt](check-after.txt) · [tests-after.txt](tests-after.txt)

### Proposals

- Give catalog implementations an explicit way to enumerate their public SKU keys if get-only adapters are expected to support the same Unicode matching and collision handling as `Catalog`. Keep the canonical `get` call usable for clients that provide just that method.
