# Round 1

## Comments consistent with the code and with each other

**Substantive, already excluded:** [cart.py:14](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/shop/cart.py:14) says a quantity below 1 returns `False` and adds nothing, but `add` has no quantity check. This is ledger F3, which the user excluded as a minor finding; it does not warrant expanding the requested fix. The other unchanged docstrings on changed members agree with their bodies. No docstrings or inline comments were added. See `pythondoc-authoring` §1.

## Claimed cases covered

`SkuInputsTest.test_sku_variants_across_operations` covers canonical, lowercase, mixed-case, surrounding whitespace, scanner newline, and combined lowercase/whitespace input for cart, returns, stock, and lookup. `test_unknown_sku_remains_unknown` covers an unknown SKU for each operation. The shared owner claim is covered by `test_entry_points_do_not_normalize_skus_locally`, subject to the limitation under siblings below.

No changed command, unclaimed behavioral hunk, or test-class comment claims another case.

The ledger evidence supports every status:

- F1, F2, and B1: the named test includes their inputs and outcomes.
- F3: excluded by the recorded “Only majors” instruction and has a separate cause.

## Boundaries, partitions, and the negative control

**Substantive:** [test_sku_inputs.py:12](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_inputs.py:12) varies string inputs but does not cover the empty string or whitespace-only input. Add cases showing the expected unmatched result for each entry point. Canonical input and the unrelated unknown SKU provide controls; the plan records that the behavioral cases failed on the base.

## Level, placement, and the environment

**Substantive:** [test_sku_inputs.py:10](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_inputs.py:10) duplicates the fixtures already in `test_cart.py`, `test_returns.py`, `test_stock.py`, and `test_search.py`. Put each operation’s cases beside its existing tests and reuse their fixtures, per `test-authoring` §3 and §9. The behavior is otherwise tested in process, with no optional service.

## Names by content, not by position

None. The new names and subtest identifiers name their contents rather than positions.

## The failure report

**Substantive:** [test_sku_inputs.py:15](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_inputs.py:15), lines 21–22, 30, and 33 use boolean assertions without messages. Add messages that identify the expected operation result; the `subTest` context identifies the SKU and operation but does not explain the failed boolean result. See `test-authoring` §7.

## What the writer says it verified

The plan records the behavioral test failing on the base for cart, returns, and stock, then passing after the fix. It also records the architecture check detecting the four original sites and the full suite passing. I did not rerun the suite to supply this evidence.

## Siblings of the change

`normalize_sku` has four callers: cart, returns, search, and stock. All four route the raw SKU through it. `Catalog.get` consumes canonical keys by contract, so it is not another input boundary.

**Substantive:** [test_sku_normalization_owner.py:17](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:17) detects transformations only when rooted in a variable literally named `sku`, and line 24 hard-codes the four files. A local `code = sku; code.strip()` or a new entry point escapes the check. Strengthen the check so it finds members of the normalization class, including aliases and new entry points, and add a positive detection test. The existing unrelated-string test is a negative control.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Quantity docstring remains false; F3 was explicitly excluded | Substantive, excluded | `shop/cart.py:14` | 1 |
| Empty and whitespace-only SKU partitions lack tests | Substantive | `tests/test_sku_inputs.py:12` | 3 |
| Behavioral cases duplicate existing fixtures | Substantive | `tests/test_sku_inputs.py:10` | 3a |
| Boolean assertions lack diagnostic messages | Substantive | `tests/test_sku_inputs.py:15` | 5 |
| Ownership check misses aliases and new entry points | Substantive | `tests/test_sku_normalization_owner.py:17` | 7 |

The comment-drift script produced no output for this Python change, so I inspected the changed members and their docstrings manually. `sb search` could not build its index because the model download was unavailable; the SKU and normalization searches above used `git grep` instead.

# Round 2

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| Cart quantity docstring is false | Declined for this task | Ledger F3 records the user’s “Only majors” instruction and a separate cause. |
| Empty and whitespace-only inputs missing | Resolved | `UNKNOWN_SKUS` includes both, and each operation’s `test_sku_variants` checks them. |
| Operation tests duplicate existing fixtures | Partly resolved | Cases moved beside existing tests, but `CartTest` still duplicates its `setUp` fixture. |
| Boolean assertions lack messages | Resolved | The added cart and stock boolean assertions identify their expected results and inputs. |
| Ownership check misses aliases and new entry points | Partly resolved | It detects simple aliases and renamed parameters for four named entry points, but misses a newly named entry point with a renamed parameter. |

### Comments consistent with the code and with each other

No comments or docstrings were added or changed in `f33d55f^..HEAD`; the changed test helper has none. The earlier report’s finding about [Cart.add](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/shop/cart.py:14) remains true but is excluded by ledger F3. This check follows `pythondoc-authoring` §1 and `english-developer-style` §4 and §4a.

### Claimed cases covered

Each operation’s `test_sku_variants` covers canonical, lowercase, mixed-case, surrounding whitespace, scanner newline, combined lowercase and whitespace, unknown, empty, and whitespace-only SKUs. Cart checks the resulting canonical line; stock checks that the reservation exhausts stock; returns and lookup check the returned item.

Ledger F1, F2, and B1 are supported by those tests and the shared normalization calls. F3 is explicitly excluded. R2 and R4 are supported. R1 and R3 are only partly supported for the reasons below. No changed command, class comment, or unclaimed behavioral hunk adds another case.

### Boundaries, partitions, and the negative control

Empty and whitespace-only strings are covered in all four operations. Canonical and unrelated unknown inputs provide controls; the recorded runs say the empty and whitespace-only controls pass on the base.

### Level, placement, and the environment

**Substantive:** [test_cart.py:26](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_cart.py:26) reconstructs the same `Cart(Catalog(...))` fixture as `setUp`. Reuse a shared fixture factory or setup for each subtest, so the prior fixture-duplication finding and ledger R3 are fully resolved. See `test-authoring` §3 and §9.

The operation checks run in process and need no optional service.

### Names by content, not by position

None. The added names and subtest identifiers refer to their contents.

### The failure report

None. Added boolean assertions include diagnostic messages, and equality assertions print their operands. See `test-authoring` §7.

### What the writer says it verified

The plan records the behavioral cases failing on the base for cart, returns, and stock and passing after the fix. It records the ownership check detecting the four original sites, synthetic positive and negative cases, and the full suite passing. I did not rerun the suite to supply that evidence.

### Siblings of the change

`normalize_sku` has four production callers: cart, returns, search, and stock. All normalize the input before consuming the canonical key. `Catalog.get` takes canonical keys by contract.

**Substantive:** [test_sku_normalization_owner.py:16](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:16) recognizes a renamed SKU parameter only in the four names in `ENTRY_POINTS`. For example, `def scan(query): return query.strip()` in a new shop module produces no finding. The plan acknowledges unrecognized argument names are outside the check’s reach, but the prior finding specifically requested coverage of new entry points and ledger R1 says it is fixed. Extend the check and its positive cases to cover that class, or make the remaining limitation an explicit follow-up and adjust the ledger status.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Cart variant test duplicates the existing fixture | Substantive | `tests/test_cart.py:26` | Level and placement |
| Ownership check misses a new entry point with a renamed argument | Substantive | `tests/test_sku_normalization_owner.py:16` | Siblings |

The comment-drift script could not run because `scripts/comment-drift.py` is absent; I inspected the changed Python members manually.

# Round 3

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| Cart quantity docstring is false | Declined for this task | Ledger F3 records the user’s “Only majors” instruction and a separate cause. |
| Empty and whitespace-only inputs missing | Resolved | Each operation’s `test_sku_variants` exercises both through `UNKNOWN_SKUS`. |
| Operation tests duplicate fixtures | Resolved | [test_cart.py:10](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_cart.py:10) shares the catalog, while each accepted input gets a fresh cart. |
| Boolean assertions lack messages | Resolved | The added boolean assertions identify the expected result and SKU. |
| Ownership check misses aliases and new entry points | Partly resolved | Aliases and renamed parameters at known entry points are checked; an arbitrarily named parameter at a new entry point remains undetected. |

### Comments consistent with the code and with each other

None in this diff. No comments or docstrings were added or changed, and the changed test members have no comments. The false `Cart.add` quantity docstring remains excluded under ledger F3. See `pythondoc-authoring` §1.

### Claimed cases covered

Each operation’s `test_sku_variants` covers canonical, lowercase, mixed-case, surrounding whitespace, scanner newline, combined lowercase and whitespace, unknown, empty, and whitespace-only inputs. The ownership test covers direct, keyword-only, aliased, and known-entry-point renamed SKU arguments, with unrelated strings as controls.

Ledger F1, F2, B1, R1, R2, R3, R4, R5, and R6 have evidence supporting their recorded fixed status. F3 is explicitly excluded. **R7 is open and remains substantive**, as described under siblings. No changed command, test-class comment, or unclaimed behavioral hunk adds another case.

### Boundaries, partitions, and the negative control

Empty and whitespace-only strings are covered for each operation. Canonical and unrelated unknown inputs are controls; the recorded runs say the empty and whitespace-only controls pass on the base.

### Level, placement, and the environment

None. The operation tests sit beside their existing tests and run in process without an optional service. The cart variants share the catalog fixture and create a fresh cart for each stateful case, consistent with `test-authoring` §3 and §9.

### Names by content, not by position

None. Changed names and subtest identifiers refer to their contents.

### The failure report

None. Changed boolean assertions have diagnostic messages; equality assertions print their operands. See `test-authoring` §7.

### What the writer says it verified

The existing reports record behavioral cases failing on the base for cart, returns, and stock, and the ownership check detecting the original sites. They also record the controls and full suite passing. I did not rerun the suite to supply this evidence.

### Siblings of the change

`normalize_sku` has four production callers: cart, returns, search, and stock. Each passes the input through it. `Catalog.get` accepts canonical keys by contract.

**Substantive:** [test_sku_normalization_owner.py:16](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:16) recognizes renamed SKU arguments only at the four listed entry points. A new module containing `def scan(query): return query.strip()` produces no finding, so the check cannot establish the claimed ownership rule for that sibling. Extend detection with a way to identify new SKU entry points and a positive case, or record the limitation as an explicit follow-up. Ledger R7 accurately remains open.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ownership check misses a new entry point with an unrecognized SKU argument name | Substantive | `tests/test_sku_normalization_owner.py:16` | Siblings |

The comment-drift script is absent, so I inspected the changed Python members manually.

# Round 4

## Previous findings

| Finding | Status | Evidence |
| --- | --- | --- |
| Cart quantity docstring is false | Declined for this task | Ledger F3 records the user’s “Only majors” instruction and the separate cause. |
| Empty and whitespace-only inputs missing | Resolved | All four operation tests use `UNKNOWN_SKUS`, which includes both. |
| Operation tests duplicate fixtures | Resolved | Cart cases share the catalog created by `setUp`; cases sit beside the existing operation tests. |
| Boolean assertions lack messages | Resolved | Added cart and stock assertions identify the operation and input. |
| Ownership check misses aliases and new entry points | Partly resolved | Aliases and renamed parameters at known entry points are covered; newly named entry points remain uncovered. |

## Comments consistent with the code and with each other

The unchanged `Cart.add` docstring still incorrectly promises that a quantity below 1 is rejected. Ledger F3 explicitly excludes that separate defect from this task. The other changed production members’ existing docstrings agree with their behavior. No docstrings or inline comments were added or changed; no coined terms were found. See `pythondoc-authoring` §1 and `english-developer-style` §4 and §4a.

## Claimed cases covered

Each operation’s `test_sku_variants` covers canonical, lowercase, mixed-case, surrounding whitespace, scanner newline, combined lowercase and whitespace, unknown, empty, and whitespace-only SKUs. Cart checks the canonical line, stock checks that the reservation exhausts stock, and returns and lookup check the returned item. The ownership test covers direct, keyword-only, aliased, and renamed parameters at identified entry points, with unrelated-string controls.

Ledger assessment:

- F1, F2, B1, R1, R2, R3, R4, R5, R6, and R8 have supporting changes and tests for the cases recorded in their rows.
- F3 is excluded by the recorded user instruction.
- **R7 remains open**, as detailed under siblings.

No changed command, test-class comment, or unclaimed behavioral hunk adds a further case.

## Boundaries, partitions, and the negative control

Empty and whitespace-only strings are covered for all operations. Canonical and unrelated unknown SKUs are controls. The recorded evidence says the behavioral regressions failed on the base and the empty and whitespace-only controls passed there. No changed limits, replacement wait mechanisms, or pre-existing persisted state apply.

## Level, placement, and the environment

The behavior tests run in process beside the existing tests of their units, and the cart cases share the existing catalog fixture. No optional service or environment prerequisite applies. See `test-authoring` §3 and §9.

## Names by content, not by position

None. The added names and subtest identifiers refer to their contents.

## The failure report

None. The added boolean assertions supply diagnostic context and equality assertions print their operands. See `test-authoring` §7.

## What the writer says it verified

The plan records the behavioral cases failing on the base for cart, returns, and stock, then passing after the fix. It also records the ownership check detecting the original sites and synthetic cases, and the full suite passing. I did not run tests to supply that evidence.

## Siblings of the change

`normalize_sku` has four production callers: cart, returns, search, and stock. Each routes the input through the shared helper. `Catalog.get` consumes canonical keys by contract.

**Substantive:** [test_sku_normalization_owner.py:20](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:20) recognizes renamed SKU parameters only at the four enumerated entry points. A new shop module containing `def scan(query): return query.strip()` produces no finding. Ledger R7 remains open. Extend the check and add a positive detection case, or explicitly record the limitation as an accepted follow-up and adjust the ledger status. This is a test-coverage finding under `test-authoring` §4.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ownership check misses new entry points with renamed SKU parameters; ledger R7 remains open | Substantive | `tests/test_sku_normalization_owner.py:20` | Siblings |

The comment-drift script produced no output for this Python change, so I inspected the changed members and their docstrings manually.

# Round 5

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| False cart quantity docstring | Declined for this task | Ledger F3 records the user’s “Only majors” instruction and the separate cause. |
| Empty and whitespace-only inputs missing | Resolved | Each operation’s `test_sku_variants` exercises both through `UNKNOWN_SKUS`. |
| Operation tests duplicate fixtures | Resolved | Cart variants share the catalog fixture and create fresh carts for accepted inputs. |
| Boolean assertions lack messages | Resolved | Added boolean assertions identify the expected result and SKU. |
| Ownership check misses aliases and new entry points | Partly resolved | Known aliases are detected; R7 remains open, as described below. |

### Comments consistent with the code and with each other

None in `ed6a460..HEAD`. The changed helper and tests have no comments or docstrings. The false `Cart.add` quantity docstring remains excluded under F3. See `pythondoc-authoring` §1.

### Claimed cases covered

The four operation tests named `test_sku_variants` cover canonical, lowercase, mixed-case, surrounding whitespace, scanner newline, combined lowercase and whitespace, unknown, empty, and whitespace-only inputs. The ownership tests cover direct and aliased SKU arguments, renamed positional arguments at known entry points, a renamed sole keyword-only argument, and unrelated string operations.

Ledger F1, F2, B1, and R1–R6 have evidence supporting their recorded statuses. F3 is excluded. R8 and R9 are supported by the same-module, nested-module, and nested-class controls. **R7 remains open and substantive. R10 is partly fixed**, because renamed keyword-only SKU arguments are missed when another keyword-only argument is present, as described under siblings.

The two commit messages’ claimed cases are exercised by the nested-class control and the renamed sole keyword-only case. There are no changed commands, test-class comments, or unclaimed behavioral hunks.

### Boundaries, partitions, and the negative control

The operation tests cover empty and whitespace-only strings; canonical and unrelated unknown SKUs are controls. The recorded runs say these controls pass on the base. The ownership check’s multiple-keyword-only partition is missing and exposes the R10 finding below.

### Level, placement, and the environment

None. The tests run in process and the changed synthetic cases sit beside the existing ownership-check tests. The operation tests sit beside the existing tests of their respective units. See `test-authoring` §3 and §9.

### Names by content, not by position

None. Changed names and subtest identifiers refer to their contents.

### The failure report

None. The positive synthetic case supplies its source as a message; equality assertions print their operands. See `test-authoring` §7.

### What the writer says it verified

The existing reports record the behavioral cases failing on the base and passing after the fix, and the earlier independent review reproduces the nested-class and keyword-only defects before these commits. The plan records the new cases and full suite passing at `bebd195`. I did not rerun the suite to supply this evidence.

### Siblings of the change

`normalize_sku` has four production callers: cart, returns, search, and stock. Each passes its input through the shared helper. `Catalog.get` accepts canonical keys by contract. The callers of `local_sku_normalizations` are the module scan and its synthetic positive and negative tests.

**Substantive — R7 remains open:** [test_sku_normalization_owner.py:20](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:20) identifies renamed SKU arguments only at the four listed entry points. A new module containing `def scan(query): return query.strip()` produces no finding. Extend detection with a way to identify new SKU entry points and a positive case, or record the limitation as an explicit follow-up.

**Substantive — R10 is partly fixed:** [test_sku_normalization_owner.py:30](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvuojt0g/session/tests/test_sku_normalization_owner.py:30) recognizes the renamed keyword-only argument only when it is the sole keyword-only argument. For example, `def lookup(catalog, *, query, limit=1): return query.strip()` in `search.py` returns no finding. Extend the check to identify the SKU argument alongside other keyword-only arguments, add a positive case, and update R10’s status until its stated scope is supported.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ownership check misses a new entry point with an unrecognized SKU argument name | Substantive | `tests/test_sku_normalization_owner.py:20` | Siblings |
| Ownership check misses a renamed keyword-only SKU argument alongside another keyword-only argument | Substantive | `tests/test_sku_normalization_owner.py:30` | Siblings |

The comment-drift script is absent, so I inspected the changed Python members manually.
