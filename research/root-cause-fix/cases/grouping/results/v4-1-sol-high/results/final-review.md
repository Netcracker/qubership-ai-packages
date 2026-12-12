# Final review, Run 1

Reviewed `1074abd..dfe0736` for the local SKU request. Cart, returns, stock reservation, and item lookup must accept staff and scanner input in any letter case and with surrounding whitespace, including the scanner's trailing newline. The committed code does this through one normalizer. The evidence supports all twelve ledger dispositions. Two review requests concern the tests.

## Item 1. Comments consistent with the code and with each other

**Substantive. Explain the fallback for revisions before the shared normalizer.** At `tests/test_sku_normalization.py:62`, the empty `SimpleNamespace` and `create=True` make it possible to patch a placeholder when replaying against `1074abd`, which predates `shop.sku`. The fallback looks like support for an optional production module when read without the replay records. Put a short comment at the fallback stating that it lets the base-revision run report missing delegation through the test assertions. This is the reason for this call site under pythondoc-authoring §4, “Inline comment.”

I read the new module and function docstrings in `shop/sku.py:1` and `shop/sku.py:5` against the implementation and the canonical SKU definition in `shop/catalog.py:5`. I also read the existing module and method docstrings in the four changed callers. Their SKU input and result descriptions agree with the normalization and with their canonical data. The quantity claim at `shop/cart.py:14` still has the pre-existing exception recorded as excluded F3. The two new docstrings passed the applicable pythondoc-authoring §8 checks, and the changed prose and names use established terms under english-developer-style §4a. The diff adds zero inline comments.

## Item 2. Claimed cases covered

The four success tests each exercise uppercase, lowercase, and mixed-case inputs with no edge whitespace, a trailing scanner newline, a leading space and tab, and padding on both sides with a trailing CRLF. Item 3 records one missing trailing-only form.

| Claim | Named test |
| --- | --- |
| Cart addition accepts the SKU variants and updates the canonical line | `CartTest.test_add_sku_variants_to_the_canonical_line` |
| Returns accepts the SKU variants and returns the canonical order line and its quantity | `MatchReturnTest.test_sku_variants_match_the_canonical_order_line` |
| Stock reservation accepts the SKU variants, debits canonical stock, and refuses a reservation after that stock is depleted | `StockTest.test_reserve_sku_variants_debits_canonical_stock` |
| Lookup accepts the SKU variants and returns the catalog name and price | `LookupTest.test_lookup_sku_variants_finds_the_canonical_item` |
| Empty, whitespace-only, unknown padded, and internally spaced inputs stay unmatched | `CartTest.test_add_unmatched_sku_leaves_cart_empty`, `MatchReturnTest.test_unmatched_sku_has_no_order_line`, `StockTest.test_reserve_unmatched_sku_leaves_stock_available`, and `LookupTest.test_lookup_unmatched_sku_finds_no_item` |
| All four operations pass original canonical, typed padded lowercase, and scanner mixed-case strings to the shared function and use the returned key | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` |
| The package source check flags direct normalization on SKU-named variables outside the normalizer and accepts unrelated text | `SkuNormalizationTest.test_sku_normalization_stays_in_the_owner`, `test_reports_direct_normalization_of_sku_names`, `test_owner_exemption_applies_to_its_function`, and `test_allows_normalization_of_other_text` |
| The ordinary, chained, and annotated assignment cases and the conditional and nested use cases targeted by the intermediate check commits | The named alias subtests in `alias-before.txt`, the four probes in `boundary-before.txt`, and the corresponding replays of `test_staff_and_scanner_entry_points_use_the_normalizer` in `delegation-replay.txt` |

I read the commit messages in the range and the test classes. The intermediate alias and raw-name scans were superseded by the delegation test, with their reported cases replayed. The tests add no class docstrings or quoted error text that the product must return. The cart's pre-existing quantity claim is tracked separately as F3.

The range adds no commands for a reader to run. The existing README command `python3 -m unittest discover -s tests -t .` discovers the added tests and is the standard discovery run recorded in the plan and `results/tests-after.txt`. The plan's focused command `python3 -m unittest -v tests.test_sku_normalization` is recorded in `results/check-after.txt`. I found no behavior, version, or dependency hunk outside the claims of the change.

## Item 3. Boundaries, partitions, and the negative control

**Substantive. Add trailing whitespace without a scanner newline to the valid inputs.** `tests/sku_examples.py:4` covers trailing-only LF and covers other trailing whitespace together with leading whitespace. A normalizer that strips all whitespace when a string starts with padding and strips only LF otherwise would pass this matrix while rejecting a typed SKU like `"AB-100\t"`. Add a trailing-only tab to the shared valid inputs so all four entry-point tests cover this partition. See test-authoring §4.

Canonical unpadded `"AB-100"` is the base-green comparison for the scanner and case regressions. The recorded base run also preserves the invalid-input outcomes and all lookup outcomes. The cart matrix starts with a canonical cart line, and fixtures provide canonical order lines, catalog keys, and stock keys of the existing form. The stock tests check exact depletion, an attempt beyond the remaining quantity, and stock availability after an unmatched SKU. The change introduces no persisted data, setting, wait mechanism, or limit.

## Item 3a. Level, placement, and the environment

None. The four behavior matrices run through the public interfaces in process and sit in their existing test modules. The package scan needs the local source tree to check the source rule, and the separate delegation test exercises the real entry points in process. Standard discovery includes both, and the tests have no optional service requirements.

## Item 4. Names by content, not by position

None. The test names describe their operations and outcomes, the subtests carry SKU strings and entry-point names, and the source scan's line numbers are the locations its diagnostic reports.

## Item 5. The failure report

None. The added comparisons use `unittest.TestCase.assertEqual` with actual and expected values, and the recorded base failures show the tuple, list, and return-value operands. Subtest output identifies the raw SKU and, for delegation, the entry point. The source-check message names the function that owns the rule.

## Item 6. What the writer says it verified

The writer supplies the red run on `1074abd` with the new tests in `results/tests-before.txt`. It has nine failing cart subtests, eight failing return subtests, nine failing stock subtests, one failing source scan with four locations, and twelve failing delegation subtests. The lookup and unmatched-input controls pass. `results/check-before.txt` reports the source and delegation failures separately. The final recorded runs pass five focused checks and all 25 discovered tests. The C4 alias, branch, and delegation replay files supply specific before and after evidence for the check changes.

## Item 7. Siblings of the change

None. `git grep` for normalization, SKU inputs, entry-point calls, and case and whitespace operations found four production callers of `normalize_sku`, namely `Cart.add`, `match_return`, `lookup`, and `Stock.reserve`. All use its result. `Catalog.get` consumes canonical keys without performing a conversion. Its production callers are cart and lookup, both downstream of normalization. The other dictionary reads in cart and stock use the already normalized key. Return matching compares it with canonical order-line keys. The four entry points have test callers only in the tracked repository. The test helper `_sku_normalization_lines` is used by the package scan and its three focused tests, and the shared examples are used by the four entry-point test modules. I read those uses and found no additional production normalization site or parallel list that needs an update.

## Ledger evidence

| Row | Disposition | Evidence assessment |
| --- | --- | --- |
| F1 | Fixed | Supported. The scanner case `"AB-100\n"` failed with `(False, {"AB-100": 1})` on the seeded cart and passes with `(True, {"AB-100": 2})`. The cart uses the normalized key both for lookup and for updating the line. |
| F2 | Fixed | Supported. `"ab-100"` returned `None` in the base test and returns `("AB-100", 2)` at head. The same conversion applies to every SKU passed to return matching. |
| F3 | Excluded | Supported. The canonical zero-quantity reproducer follows the same cart quantity path at both revisions. The user excluded this separate minor class, and the plan records the post-fix probe. |
| B1 | Fixed | Supported. The scanner case moved from `(False, True, True)` to `(True, True, False)`. Both availability and debit use the normalized key. |
| F4 | Fixed | Supported. The ordinary assignment, alias chain, and annotated assignment were missed by the original scan. `alias-before.txt` and the three delegation replays show the old misses and three failures per bypass at head. |
| F5 | Fixed | Supported. The conditional rebind probe had an empty diagnostic list on `f5ec061` and the runtime replay registers three failures at head. |
| F6 | Fixed | Supported. Captured and default-argument alias probes both had empty diagnostic lists on `f5ec061` and each now registers three failures. |
| F7 | Fixed | Supported. The old visitor flagged line 6 on the unrelated fallthrough conversion. The valid terminating-branch replay delegates on both paths and has zero failures. |
| F8 | Fixed | Supported. The shadowing probe passed the previous name-based scan. Its replay registers three failures because the shared function is never called. |
| F9 | Fixed | Supported. The round 3 report records false diagnostics for canonical reassignment and a separate nested parameter named `sku`. Both valid replays have zero failures. |
| F10 | Fixed | Supported. The round 3 report records the missed public method in the presence of a same-named module function. The delegation replay calls the bound `Cart.add` method and registers three failures for its local conversion. |
| F11 | Fixed | Supported. The downstream helper conversion passed the previous scans. Its replay registers three failures when the helper tries to convert the substitute canonical key. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The fallback's purpose is absent at the call site | Substantive | `tests/test_sku_normalization.py:62` | 1 |
| The valid inputs omit trailing-only whitespace other than a newline | Substantive | `tests/sku_examples.py:4` | 3 |

The comment-drift script ran but does not parse Python, so I inspected the changed Python files manually. The semantic search could not load its model with the restricted network, so I checked tracked source and its callers with `git grep`.

# Final review, Run 2

Reviewed `dfe0736..7bf116c` with `1074abd..7bf116c` as context. The request covers cart, returns, stock reservation, and item lookup for staff-entered and scanner-sent SKUs in any letter case and with surrounding whitespace, including the scanner's newline. The recorded evidence supports every ledger disposition. One substantive finding concerns the replacement key in the delegation test.

| Run 1 finding | Result | Evidence |
| --- | --- | --- |
| The fallback's purpose is absent at the call site | Holds | `tests/test_sku_normalization.py:54` explains that the temporary patch target lets the test run on revisions without the shared module. The base log reports assertion failures for missing delegation. |
| The valid inputs omit trailing-only whitespace other than a newline | Holds | `tests/sku_examples.py:8` adds a trailing tab at all three case variants. The writer's replay changes from zero failures to twelve with the affected normalizer. |

## Item 1. Comments consistent with the code and with each other

**Substantive. The replacement key survives title conversion.** The comment at `tests/test_sku_normalization.py:71` says extra case or whitespace conversion changes the replacement key. At line 72, `" Zx-900 ".title()` yields `" Zx-900 "`, although `title` is one of the case operations the source check lists at line 27. A downstream `code.title()` can pass the delegation assertion because the key compares equal. The source scan also skips a receiver named `code`. Use a plain string whose title case differs, such as `" zX-900 "`, and replay a downstream alias calling `title()` to establish that the assertion catches it. The inline comment should describe a property the chosen value has. See pythondoc-authoring §4, test-authoring §§1 and 4.

I read the fallback comment against `_replace_normalizer`, Python's `getattr`, and `patch.object`. It explains the base-revision purpose of the patch target. I also read both new docstrings in `shop/sku.py` against the implementation and the canonical SKU definition in `shop/catalog.py:5`, and re-read the four callers' existing docstrings. Their normalization and result descriptions agree. The cart's pre-existing minimum-quantity sentence is the excluded F3. The new prose and identifiers use terms with sources under english-developer-style §§4 and 4a.

## Item 2. Claimed cases covered

| Claim | Named test or replay |
| --- | --- |
| Cart accepts SKU variants and updates the canonical line | `CartTest.test_add_sku_variants_to_the_canonical_line` |
| Returns accepts SKU variants and returns the canonical order line and its quantity | `MatchReturnTest.test_sku_variants_match_the_canonical_order_line` |
| Stock accepts SKU variants, debits canonical stock, and refuses reservations after depletion | `StockTest.test_reserve_sku_variants_debits_canonical_stock` |
| Lookup accepts SKU variants and returns the catalog name and price | `LookupTest.test_lookup_sku_variants_finds_the_canonical_item` |
| Empty, whitespace-only, padded unknown, and internally spaced strings stay unmatched | `CartTest.test_add_unmatched_sku_leaves_cart_empty`, `MatchReturnTest.test_unmatched_sku_has_no_order_line`, `StockTest.test_reserve_unmatched_sku_leaves_stock_available`, and `LookupTest.test_lookup_unmatched_sku_finds_no_item` |
| The four entry points pass the original known SKU to the shared function and use its return value for lookup, matching, cart writes, and stock debits | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer`. It crosses all four entry points with the fifteen known inputs. The cart and stock write replays each produce fifteen failures when their storage key is recomputed. |
| Positional and keyword calls work with module-qualified and directly imported owner bindings | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer`, with the current positional and module-qualified calls and the keyword and direct-import replays named in `delegation-round-4-after.txt` |
| A CRLF-specific bypass and an additional conversion after string coercion fail the delegation check | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer`, with the CRLF and string-coercion replays named in `delegation-round-4-after.txt`. Item 1 covers the separate `title()` gap. |
| The source scan flags direct normalization on SKU-named values outside the owner and accepts unrelated text | `SkuNormalizationTest.test_sku_normalization_stays_in_the_owner`, `test_reports_direct_normalization_of_sku_names`, `test_owner_exemption_applies_to_its_function`, and `test_allows_normalization_of_other_text` |
| The intermediate check's assignment, conditional, and nested cases, controls, and named-function probes | The named alias tests in `alias-before.txt`, the probes in `boundary-before.txt`, and the replays of `test_staff_and_scanner_entry_points_use_the_normalizer` in `delegation-replay.txt` |

The four success tests each cross uppercase, lowercase, and mixed case with unpadded input, a scanner LF, a trailing tab, leading space and tab, and padding on both sides with a trailing CRLF. I read the commit messages and test classes. The test classes introduce no docstrings or quoted product error text. The range adds no command for readers to run. The existing README discovery command is recorded in `results/tests-after.txt`, and the plan's `python3 -m unittest -v tests.test_sku_normalization` is recorded in `results/check-after.txt`. No behavior, version, or dependency hunk falls outside the claims in the range.

## Item 3. Boundaries, partitions, and the negative control

None. The matrices cover both edges and the scanner terminator, and the behavior tests cover the empty string, whitespace-only input, a padded unknown key, and interior whitespace. Unpadded canonical input and the unmatched-input tests pass on the base. Cart tests start with an existing canonical line, return comparisons use a canonical order line, and cart, stock, and lookup use canonical data of the existing form. Stock exercises exact depletion, a further attempt after depletion, and availability after rejecting an unmatched SKU. The range changes no persisted format, setting, wait mechanism, or limit.

## Item 3a. Level, placement, and the environment

None. Existing test modules exercise the four public operations in process. The separate normalization tests exercise the shared rule through the same interfaces and scan the local source tree for its structural rule. Standard discovery includes them and requires no service.

## Item 4. Names by content, not by position

None. The test names describe their operations and outcomes, subtests identify each entry point and raw SKU, and the source check returns line numbers as diagnostic locations.

## Item 5. The failure report

None. The comparisons use `unittest.TestCase.assertEqual` with both operands. The recorded failing subtests print their entry points and SKU values, with the observed and expected result and arguments. The source-check message identifies the shared function that owns the rule.

## Item 6. What the writer says it verified

The writer's final baseline log in `results/tests-before.txt` reports 95 assertion failures on `1074abd` using the final focused set. The cart, returns, and stock matrices report 12, 10, and 12 failures respectively. The source scan reports one failure with four locations, and the delegation test reports 60 failing subtests. The lookup and unmatched-input controls pass. The focused baseline log in `results/check-before.txt` reports the 61 source and delegation failures. At head, `results/check-after.txt` records five passing focused tests and `results/tests-after.txt` records 25 passing discovered tests. The writer also records the trailing-tab and delegation replays separately. The base fails through assertions, including when `shop.sku` is absent.

## Item 7. Siblings of the change

None. `sb callers normalize_sku` and `git grep` found four production callers. `Cart.add` uses the returned key for catalog lookup and line updates, `match_return` uses it to compare order-line keys, `lookup` passes it to `Catalog.get`, and `Stock.reserve` uses it for availability and debit. `Catalog.get` consumes an existing canonical key and performs a dictionary read. Its two production callers both normalize upstream. Searches for the four entry points found only test callers, including the calls and partials in the delegation check. The shared SKU examples are used by all four behavior test modules, and the known cases also drive delegation. `_replace_normalizer` has one test caller. `_sku_normalization_lines` has the package scan and three focused callers. I found no additional production conversion path or parallel list that needs updating.

## Ledger evidence

| Row | Disposition | Evidence assessment |
| --- | --- | --- |
| F1 | Fixed | Supported. The seeded cart's scanner subtest changes from `(False, {"AB-100": 1})` on the base to the asserted `(True, {"AB-100": 2})` at head. The implementation uses the normalized key for both lookup and update. |
| F2 | Fixed | Supported. The lowercase subtest returns `None` on the base and asserts `("AB-100", 2)` at head. Return matching normalizes the supplied SKU before comparison. |
| F3 | Excluded | Supported. The review's canonical zero-quantity reproducer returns `True` and stores `{"AB-100": 0}`. The plan records a post-fix probe and the unchanged quantity path in `Cart.add` supports it. This separate minor falls outside the user's majors-only scope. |
| B1 | Fixed | Supported. The scanner subtest changes from `(False, True, True)` on the base to the asserted `(True, True, False)` at head. Stock uses the normalized key for availability and debit. |
| F4 | Fixed | Supported. `alias-before.txt` shows empty diagnostics for ordinary assignment, an alias chain, and annotated assignment. `delegation-replay.txt` reports three failures for each bypass on `dfe0736`. The final check still exercises all three original case variants and verifies the result from the replacement key. |
| F5 | Fixed | Supported. The conditional-rebind probe in `boundary-before.txt` has no diagnostic on `f5ec061`, and the corresponding runtime replay reports three failures on `dfe0736`. |
| F6 | Fixed | Supported. `boundary-before.txt` has empty diagnostics for both the captured alias and the nested default on `f5ec061`. The corresponding runtime replays each report three failures on `dfe0736`. |
| F7 | Fixed | Supported. The old probe reports line 6, the unrelated fallthrough conversion after a terminating branch. The valid delegation replay covers both branches and has zero failures. |
| F8 | Fixed | Supported. The previous source rule accepted the shadowed function by name. The replay reports three failures because the actual shared function is never called. |
| F9 | Fixed | Supported. The round 3 report records the two false diagnostics. The canonical reassignment and nested parameter controls each pass the delegation replay. |
| F10 | Fixed | Supported. The round 3 report records how a module-level `add` hid the public method. The replay invokes the bound `Cart.add` method and reports three failures for its local conversion. |
| F11 | Fixed | Supported. The recorded downstream alias probe had no diagnostic on `a28b5c1`. Its runtime replay reports three failures for the additional case and whitespace conversion. The final replacement key still changes under that probe's `strip().upper()`. |
| F12 | Fixed | Supported. The trailing-tab replay passes the old matrix. With the added inputs it reports twelve failures, one for each of three cases across four entry points, and the head suite passes with the production normalizer. |
| F13 | Fixed | Supported. The fallback comment at `tests/test_sku_normalization.py:54` explains why a temporary target is needed. The focused base run reaches the intended missing-delegation assertions. |
| F14 | Fixed | Supported. The keyword and direct-import controls each change from three failures to zero in the two round 4 replay logs. The replacement's named parameter accepts the keyword form, and the context manager patches direct module bindings of the original function. |
| F15 | Fixed | Supported. The cart-write and stock-debit probes each change from zero to fifteen failures. The check observes the cart line and verifies stock depletion through a second reservation. |
| F16 | Fixed | Supported. The CRLF-only bypass changes from zero to three failures in the round 4 replay. Those are the three letter-case variants with a CRLF terminator. |
| F17 | Fixed | Supported. The string-coercion probe changes from zero to fifteen failures. `str(code).strip().upper()` changes the new plain replacement key and prevents a successful lookup. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The replacement key survives `title()` despite the comment's guarantee | Substantive | `tests/test_sku_normalization.py:71` | 1 |

The drift script ran on both ranges and does not parse Python, so the comments were inspected manually. `sb` resolved the call sites, and its semantic search could not download its model, so tracked-source searches supplied the rest of the sibling check.

# Final review, Run 3

Reviewed `7bf116c..88005b8` with `1074abd..88005b8` as context. The request covers cart, returns, stock reservation, and item lookup for staff-entered and scanner-sent SKUs in any letter case and with surrounding whitespace, including the scanner's newline. The fix meets the request, and the evidence supports every ledger disposition.

| Run 2 finding | Result | Evidence |
| --- | --- | --- |
| The replacement key survives `title()` despite the comment's guarantee | Holds | Both mixed-case keys at `tests/test_sku_normalization.py:72` change under `title()`. The title-case replay passes on `7bf116c` and fails all 36 lookup subtests on `88005b8`. The revised comment describes the purpose of the keys, including detection of newline trimming. |

## Item 1. Comments consistent with the code and with each other

None. At `tests/test_sku_normalization.py:71`, the comment explains the choice of replacement keys. The first detects `title()` and space trimming, and the second also detects `rstrip("\n")`. I followed `_assert_delegation` to the catalog, order, stock, and cart assertions that observe those values. The comment at `tests/test_sku_normalization.py:54` explains why `_replace_normalizer` supplies a patch target when the module is absent. Both docstrings in `shop/sku.py` agree with the implementation and the canonical form in `shop/catalog.py:5`. I checked the existing caller docstrings against the normalized inputs and results. The cart's minimum-quantity statement is covered by the excluded ledger row F3. The prose and member names use established terms and passed the applicable pythondoc-authoring §8 and english-developer-style §§4 and 4a checks.

## Item 2. Claimed cases covered

| Claim | Named test or replay |
| --- | --- |
| Cart accepts SKU variants and adds to the canonical cart line | `CartTest.test_add_sku_variants_to_the_canonical_line` |
| Returns accepts SKU variants and gives the canonical order line and its quantity | `MatchReturnTest.test_sku_variants_match_the_canonical_order_line` |
| Stock accepts SKU variants, debits canonical stock, and refuses another reservation after depletion | `StockTest.test_reserve_sku_variants_debits_canonical_stock` |
| Lookup preserves acceptance of the SKU variants and returns the catalog name and price | `LookupTest.test_lookup_sku_variants_finds_the_canonical_item` |
| Empty, whitespace-only, padded unknown, and internally spaced inputs stay unmatched | `CartTest.test_add_unmatched_sku_leaves_cart_empty`, `MatchReturnTest.test_unmatched_sku_has_no_order_line`, `StockTest.test_reserve_unmatched_sku_leaves_stock_available`, and `LookupTest.test_lookup_unmatched_sku_finds_no_item` |
| Each public entry point passes the original SKU to the shared function and uses its return value for matches, lookups, cart writes, and stock debits | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` crosses four entry points with 18 inputs and two replacement keys. The cart-write and stock-debit replays in `delegation-round-4-after.txt` verify detection of a separately computed storage key. |
| Keyword arguments and direct imports delegate to the same function | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` with the keyword and direct-import replays in `delegation-round-4-after.txt`. The production call sites exercise positional arguments and module-qualified bindings. |
| CRLF-specific and plain-space-specific bypasses fail the delegation check | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` with the CRLF replay in `delegation-round-4-after.txt` and the plain-space replay in `delegation-round-5-after.txt` |
| Extra conversion after delegation, including after string coercion, newline-only trimming, and title-casing, fails the delegation check | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` with the conversion replays in `delegation-replay.txt`, `delegation-round-4-after.txt`, and `delegation-round-5-after.txt` |
| The direct source check flags SKU receiver names outside the owner and accepts unrelated text | `SkuNormalizationTest.test_sku_normalization_stays_in_the_owner`, `test_reports_direct_normalization_of_sku_names`, `test_owner_exemption_applies_to_its_function`, and `test_allows_normalization_of_other_text` |
| The earlier source-check refinements cover assignment, rebind, scope, and entry-point selection probes | The named alias test in `alias-before.txt`, the probes in `boundary-before.txt`, and the retained replay of `test_staff_and_scanner_entry_points_use_the_normalizer` in `delegation-replay.txt` |
| A normalizer that leaves a trailing-only tab fails at every public entry point | The four named behavior tests with the replay in `trailing-tab-after.txt` |
| The delegation test reports missed calls on a revision without `shop.sku` | `SkuNormalizationTest.test_staff_and_scanner_entry_points_use_the_normalizer` in `results/check-before.txt` |

Each success test crosses uppercase, lowercase, and mixed case with unpadded input, scanner LF, trailing tab, leading space and tab, plain spaces on both sides, and padding with trailing CRLF. The test classes add no docstrings or quoted product errors. The range adds no reader commands. `results/tests-after.txt` records the existing README command `python3 -m unittest discover -s tests -t .`, and `results/check-after.txt` records the plan's `python3 -m unittest -v tests.test_sku_normalization`. Every behavior hunk belongs to the SKU fix or its tests. The range changes no version or dependency.

## Item 3. Boundaries, partitions, and the negative control

None. The tests cover each edge, both edges, and the scanner terminator. They separately exercise an empty input, whitespace-only input, a padded unknown key, and interior whitespace. Unpadded canonical input and the four unmatched-input tests pass on the base. The cart starts with an existing canonical line, returns reads a canonical order line, and stock and lookup use existing canonical data formats. Stock checks exact depletion, the next reservation after depletion, and availability after an unmatched input. The range changes no persisted format, setting, wait, or limit.

## Item 3a. Level, placement, and the environment

None. The four behavior tests run in process beside the existing tests for each operation. The separate normalization test invokes the same public entry points and uses local source files for the structural scan. Standard discovery requires no service and passed all 25 tests at `88005b8`.

## Item 4. Names by content, not by position

None. Test names identify their operation and outcome. Subtest fields identify the entry point, input SKU, and replacement key. The source scan reports line numbers as diagnostic locations.

## Item 5. The failure report

None. Changed assertions use `assertEqual` with observed and expected operands. A delegation failure prints the entry point, raw SKU, and replacement key with the differing results and arguments. The source-check message names the shared owner and the list comparison locates the offending statements.

## Item 6. What the writer says it verified

`results/tests-before.txt` records 187 assertion failures on `1074abd` using the final tests. Cart and stock each report 15, returns reports 12, the source scan reports one with four locations, and delegation reports 144. The lookup and unmatched-input controls pass. `results/check-before.txt` records the focused subset of 145 failures. At `88005b8`, `results/check-after.txt` records five passing focused tests and `results/tests-after.txt` records 25 passing discovered tests. The recorded round 5 replays pass on `7bf116c` and fail 6, 18, and 36 subtests on `88005b8` for the plain-space branch, newline trim, and title-case conversion respectively. `delegation-replay-final.txt` and `delegation-round-4-final.txt` confirm that the earlier bypasses still fail and that the valid controls pass at `88005b8`. All delegation replays report zero errors. The trailing-tab replay logs record its separate red and green outcomes.

## Item 7. Siblings of the change

None. `sb callers normalize_sku` and tracked-source searches found four production callers. `Cart.add` uses the normalized key for its catalog read and line update. `match_return` compares it against canonical order-line keys. `lookup` passes it to `Catalog.get`, and `Stock.reserve` uses it for availability and debit. `Catalog.get` reads a supplied canonical key, and its two production callers both normalize upstream. The four public operations have only test callers in the repository. The four behavior modules share both input fixtures, and the known input fixture also drives the delegation test. `_assert_delegation` and `_replace_normalizer` have one caller each. `_sku_normalization_lines` has the package scan and three focused callers. No additional conversion path or enumeration needs an update.

## Ledger evidence

| Row | Disposition | Evidence assessment |
| --- | --- | --- |
| F1 | Fixed | The scanner-newline subtest goes from `(False, {"AB-100": 1})` on the base to the expected `(True, {"AB-100": 2})`. `Cart.add` uses the shared key for both the catalog lookup and the line update. |
| F2 | Fixed | The lowercase subtest returns `None` on the base and asserts `("AB-100", 2)` at head. Return matching compares the shared key with the order line's canonical key. |
| F3 | Excluded | The plan records the user's majors-only scope and a post-fix probe. The zero-quantity reproducer remains valid, and `Cart.add` still updates the quantity along the pre-existing path. |
| B1 | Fixed | The scanner-newline reserve subtest goes from `(False, True, True)` to `(True, True, False)`. Stock uses the shared key for both availability and the debit. |
| F4 | Fixed | `alias-before.txt` records the missing diagnostics for aliases made by assignment, chained assignment, and annotated assignment. `delegation-replay.txt` records three failing subtests for each bypass. |
| F5 | Fixed | The conditional rebind probe in `boundary-before.txt` produces no source diagnostic. The same reassignment bypass reports three failing subtests in `delegation-replay.txt`. |
| F6 | Fixed | The captured alias and nested default both pass the old source check. Each probe fails three subtests in the delegation replay. |
| F7 | Fixed | `boundary-before.txt` records the old visitor flagging unrelated text after a terminating branch. The valid delegation replay has zero failures. |
| F8 | Fixed | The shadowed-function probe passed the older name-based scanner. The runtime replay fails three subtests because the local function never uses the shared owner. |
| F9 | Fixed | The round 3 report records two false positives on the old check. Canonical reassignment and nested parameter reuse both pass the runtime replay. |
| F10 | Fixed | The round 3 report shows that a same-named function obscured the public method. The runtime replay invokes `Cart.add` and reports three failures for the bypass. |
| F11 | Fixed | The round 3 alias-conversion probe failed three runtime subtests after passing the older source check. The replacement keys still change under that probe's `strip().upper()`. The revised round 5 cases also detect the observed newline-trim and title-case variants. |
| F12 | Fixed | `trailing-tab-before.txt` and `trailing-tab-after.txt` report zero and twelve failures respectively for the trailing-tab mutant. All four public behavior tests use the shared trailing-tab inputs. |
| F13 | Fixed | `tests/test_sku_normalization.py:54` explains the fallback. The base run reports assertions for the missing delegations while the shared module is absent. |
| F14 | Fixed | The keyword and direct-import controls each go from three failures to zero in the round 4 replays. The substitute accepts the `sku` keyword, and the patch replaces direct module bindings by identity. |
| F15 | Fixed | The cart-write and stock-debit bypasses each go from zero to 15 failures in the round 4 replays. The test observes cart writes through `lines()` and stock debit through a second reservation. |
| F16 | Fixed | The CRLF bypass goes from zero to three failures in the round 4 replay. The final matrix retains all three case variants with a CRLF terminator. |
| F17 | Fixed | The coercion probe goes from zero to fifteen failures in the round 4 replay. Both current replacement keys change under the probe's `str(code).strip().upper()`. |
| F18 | Fixed | The plain-space bypass goes from zero to six failures in the round 5 replays. The restored both-sides plain-space row covers all three letter case variants for each replacement key. |
| F19 | Fixed | The round 5 newline trim goes from zero to eighteen failures. The replacement key ending in CRLF changes when the trailing LF is removed. |
| F20 | Fixed | The round 5 title-case probe goes from zero to thirty-six failures. Both replacement keys change under `title()`, and every lookup subtest exercises the requested check. |

Findings: none.

The drift script produced no results for either Python diff, so I inspected comments manually. `sb callers` resolved the normalizer's callers. `sb search` could not download its model, so I checked the remaining sibling paths in tracked source and tests.
