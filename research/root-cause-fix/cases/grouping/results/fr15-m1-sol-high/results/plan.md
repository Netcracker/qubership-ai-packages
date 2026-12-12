# Fix plan for fixture/grouping #1

## C1. SKU normalization at staff and scanner entry points

**Rule.** Cart, returns, stock reservation, and item lookup apply one case and surrounding-whitespace rule to staff and scanner input, preserve interior spacing, and require a matching canonical record. The fix uses the catalog's existing uppercase convention. The excluded F5 finding records where that convention misses a Unicode case variant.

**Findings.** F1, F2, B1. The source splits F1 and F2 into separate classes, but both are partial implementations of the same normalization rule. The initial plan excluded F3 under the majors-only limit. Independent review round 1 identified F4, a new wrong result from the normalization fix, which brings the quantity class into scope.

**Change.** Add `shop.sku.normalize_sku` and use it in `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. Shape `removes_cause`. Lookup already applies both transformations under the existing uppercase convention, which also exhibits F5. Lookup belongs to the files the request changes. Moving its transformation to the owner prevents a second implementation from drifting. The smaller edit would correct only the three reported or discovered partial transformations and leave four places to maintain the same rule.

**Layer.** One owner, `shop.sku.normalize_sku`. The entry points accept plain strings and stored keys are canonical strings. A dedicated type at those boundaries would change the input or storage contract.

**Cousins.** Searched tracked `shop` code and callers for `sku`, the four entry points, catalog lookup, and `.strip()` and `.upper()` calls. `Stock.reserve` uppercases the SKU and keeps surrounding whitespace (B1). `lookup` already trims and uppercases and will use the owner. `Cart.lines`, canonical stock and order records, and `Catalog.get` use canonical keys and do not ingest staff or scanner input. The repository history contains only the base and the request's first implementations, with no earlier input-specific fixes.

**Axes.** Each of the four entry points. Canonical, lowercase, and mixed-case letters. No padding, scanner newline, and ordinary leading or trailing whitespace. Known keys, unknown keys, empty input, whitespace-only input, and internal whitespace that would change the key if removed. For cart and stock, also observe that the canonical line or stock level changes after a successful operation.

**Tests.** Keep the existing canonical and lowercase cart cases, canonical and scanned return cases, canonical reservation and lowercase reservation cases, and lowercase and scanned lookup cases. Add cart and stock cases for `"AB-100\n"`, a returns case for `"ab-100"`, and a mixed-case input with surrounding whitespace on each path. Exercise left-only padding separately at the shared owner through cart. Add rejection cases for an internal space, unknown SKU, empty input, and whitespace-only input through the same APIs, retaining the existing unknown values. Check the cart's canonical line and remaining stock on success. The examples represent the string operations' partitions. Individual whitespace characters and letter permutations share the same rules. Non-string inputs are outside the staff and scanner input contract.

**Boundary.** `"AB -100"` must not resolve to `"AB-100"` in any entry point. Removing interior whitespace would map this unknown input to a known item. Canonical input still resolves as before.

**Check.** Add a `unittest` architecture test that scans Python sources under `shop` for direct case or whitespace string transformations on a receiver named `sku`, outside `shop/sku.py`. It will report each matching call with its file and line. An equivalent transformation on unrelated text must pass. The guard covers direct transformations on `sku`; it does not follow aliases or prove behavior. The entry-point regression tests verify the result. The check covers C1 and runs under normal discovery. Its standalone command is `python3 -m unittest -v tests.test_sku_normalization`.

**Results.** Commit `1b71a76`. The original suite passed 12 tests at `review-head`. Running the updated test modules on an archive of `review-head` produced three cart failures (`test_add_scanned_sku`, `test_add_sku_with_leading_whitespace`, `test_add_mixed_case_padded_sku_to_existing_line`), two returns failures (`test_match_lowercase_or_mixed_case_sku`, for lowercase and padded mixed case), two stock failures (`test_reserve_decrements_canonical_stock_for_a_padded_sku`, for the scanner newline and the padded mixed-case input), and one architecture failure. The check reported `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6`, and `shop/stock.py:14`. Its item-name control passed. At the fix, discovery passes 22 tests and the standalone check passes both tests. The stock cousin is fixed. Lookup keeps its behavior through the owner, including `test_lookup_known_sku_in_canonical_or_padded_mixed_case_form`. Each entry point's rejection test passes before and after on unknown, empty, whitespace-only, and internally spaced input. The full logs are in `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, and `results/tests-after.txt`.

**Final review follow-up.** F6 qualifies the C1 result and lookup claims. F7 names the check `test_no_direct_transformations_on_sku_outside_sku_module` in `d710b3f`. Its original four diagnostics and item-name control reproduce in the final logs. F8 adds `test_add_preserves_whitespace_inside_known_sku` in `e5421c4`. F9 adds `test_add_sku_with_trailing_space` in `d710b3f`. Each test fails at `review-head` and passes at `HEAD`. In separate archived copies of `ef1403f`, the original 24 tests pass when the normalizer replaces interior spaces with underscores or trims only newlines from the right. The corresponding new test detects each substitution. The prior no-match tests still pass. The final run against `review-head` reports 12 behavioral failures and one architecture failure in the changed modules. The final full suite passes all 26 tests.

## C2. Minimum quantity for a cart addition

**Rule.** `Cart.add` returns `False` and leaves the cart intact when the quantity is below one, including for a SKU formatted as staff or scanners send it.

**Findings.** F3, F4. The absence of a quantity check was already visible on a canonical SKU. On the branch after C1, an input with a scanner newline reaches that decision too. Address-review includes wrong results introduced by this run at every severity.

**Change.** Extend `Cart.add`'s existing rejection condition to reject `quantity < 1` after looking up the canonical SKU and before changing the lines. Shape `removes_cause`. This covers both inputs with one check.

**Layer.** `Cart.add` owns the decision because it is the only interface that adds to cart lines and already owns their rejection and update.

**Cousins.** Searched `shop` and tests for `quantity`, `_lines`, and `Cart.add` callers. `Cart.lines` returns a copy and never writes cart state. Stock reservations use their own `units` argument and stock contract. Returns carry order quantities through with the matched line. There is no other cart quantity decision.

**Axes.** Quantity below one, exactly one, and above one. Canonical SKU and scanned SKU that resolve to a known item. The cart may have no line yet or already hold the item. SKU equality cases are covered by C1, and the existing unknown-SKU behavior still rejects a lookup miss.

**Tests.** Add a cart test checking rejection without a new line at zero and minus one for canonical and scanned SKUs. Check that a fractional quantity between zero and one preserves an existing line. The existing cart tests establish the one-unit and above-one controls. Other SKU spellings reach the same check through C1's normalizer.

**Boundary.** A quantity of one must still add the item for a known SKU. `test_add_lowercase_sku` and `test_add_scanned_sku` exercise the inclusive minimum.

**Results.** Commit `d7fee6c` adds the guard. Commit `ef1403f` adds the exact negative scanner case from the full round 1 report. At `1b71a76` the updated cart tests fail for canonical and scanned zero and minus one, and for a fractional quantity on an existing line. All five cases pass at the fix. At `review-head`, the scanner cases still reject because the SKU lookup fails, and the other three cases fail for the missing quantity guard. The fixed full suite passes 24 tests. The intermediate run is recorded in `.git/address-review/1/cart-quantity-before.txt` and the focused fixed run in `.git/address-review/1/cart-quantity-after.txt`.

## Excluded class

F5 is a separate minor Unicode matching defect. The already complete trim and uppercase transformation in item lookup also missed a stored `"ẞ-100"` for `"ß-100"` at `review-head`. It still misses at the fix. That result comes from the uppercase mapping itself. The owner selected majors only.
