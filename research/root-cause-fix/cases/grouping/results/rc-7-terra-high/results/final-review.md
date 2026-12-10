# Run 1

## Comments consistent with the code and with each other

**Substantive — [shop/cart.py:14](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-396ju4ps/session/shop/cart.py:14):** The unchanged `Cart.add` docstring says a quantity below 1 returns `False` and adds nothing. The method accepts such quantities and returns `True`. A caller relying on the documented contract would be misled. Correct the contract or the behavior; the ledger identifies the behavior as F3, excluded from the requested minor findings. See `pythondoc-authoring` §1.

The other changed members’ unchanged comments and the new `canonical_sku` docstring agree with their bodies. No added inline comments or unexplained expressions need review.

## Claimed cases covered

`test_sku_variants_match_on_every_path` covers canonical, lowercase, mixed-case, surrounding-space, scanner-newline, and combined inputs for cart, returns, stock, and lookup. `test_distinct_skus_do_not_match_on_any_path` covers an unknown SKU and an internal-space difference on all four paths. The existing stock test covers insufficient inventory.

The `Cart.add` quantity claim above has no corresponding test and is false. No commands or additional behavioral changes are claimed by the diff.

## Boundaries, partitions, and the negative control

**Substantive — [tests/test_sku_inputs.py:26](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-396ju4ps/session/tests/test_sku_inputs.py:26):** The SKU input admits an empty string, but the tests omit it. Add an empty-input case for each path, with its expected outcome. The rule is that matching ignores case and surrounding whitespace; the axes are the four paths and SKU representations. See `test-authoring` §4.

Canonical inputs supply the negative control, and internal whitespace and distinct SKUs supply nonmatching controls. The change does not move a limit, replace a waiting mechanism, or migrate persisted state.

## Level, placement, and the environment

**Substantive — [tests/test_sku_inputs.py:10](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-396ju4ps/session/tests/test_sku_inputs.py:10):** The new tests duplicate fixtures in a separate class even though each unit has an existing test file. Place each path’s cases beside its existing unit tests and reuse its fixture where applicable.

The tests run in process and require no optional service.

## Names by content, not by position

None. The added test names and subtest identifiers describe their inputs and paths.

## The failure report

**Substantive — [tests/test_sku_inputs.py:15](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-396ju4ps/session/tests/test_sku_inputs.py:15):** Boolean assertions on method results at lines 15, 21–22, 30, and 35 have no diagnostic message. Use assertions that print the actual result or add a message identifying the operation and expected result. See `test-authoring` §7.

## What the writer says it verified

The recorded before and after outputs show the behavioral test failing on the reported cart newline, lowercase return, and stock newline inputs before the fix and passing after it. The distinct-SKU control passes before the fix.

Ledger evidence supports F1, F2, and B1 as fixed. F3 is supported as excluded by the stated scope and the absence of a quantity guard. No ledger row remains open.

## Siblings of the change

`canonical_sku` has four callers: cart, returns, search, and stock. All are included in the change. `Catalog.get` accepts canonical keys by its documented contract; the search and cart callers supply normalized keys. The search found no remaining SKU `strip` or `upper` calls outside the shared helper.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Cart quantity docstring is false | Substantive | `shop/cart.py:14` | 1, 2 |
| Empty SKU input is untested | Substantive | `tests/test_sku_inputs.py:26` | 3 |
| Path tests duplicate existing unit fixtures | Substantive | `tests/test_sku_inputs.py:10` | 3a |
| Boolean result assertions lack diagnostics | Substantive | `tests/test_sku_inputs.py:15` | 5 |

The required comment-drift script could not run because `scripts/comment-drift.py` is absent; the changed members and their comments were checked manually.
