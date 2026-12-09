# Address review for local fixture/grouping #1

Start: `1074abd0423f6ee788a3e275bb7898783ba40367` (`review-head`).

Task: Cart, returns, stock reservation, and item lookup accept staff-entered and
scanner-sent SKUs in any letter case and with surrounding whitespace. The scanner
appends a newline.

Scope: Majors only, with all members of a selected class included. The user
authorized a lint rule, a test, or a change to the test run as needed, chose no
deferrals, and approved proceeding without another approval. This is a local
request with no review threads.

Baseline: `python3 -m unittest discover -s tests -t .` passed all 12 tests on
`review-head`. Direct calls confirmed F1, F2, F3, and B1. Lookup already accepted
the combined input `" \taB-100\n"`.

## C1. SKU normalization at staff and scanner entry points

**Rule.** Each staff or scanner SKU resolves against the canonical SKU obtained
by removing surrounding whitespace and converting letters to uppercase.

**Findings.** F1, F2, and B1. The review's C1 and C2 describe the same cause:
each entry point decides how to convert the raw SKU to a canonical key.

**Change.** Add `normalize_sku` in `shop/sku.py` and route `Cart.add`,
`match_return`, `Stock.reserve`, and `lookup` through it. This
`removes_cause`. Adding the missing operation locally in cart, returns, and
stock would be `adds_case` and leave four independent decisions. Lookup is
already right and is inside the original change.

**Layer.** One owner, `shop.sku.normalize_sku`. These entry points accept
plain strings and compare against existing canonical string keys, so a
canonical-only input type would change the public contract. `Catalog.get`
already takes canonical keys and is used by only two of the four paths.

**Cousins.** Searched tracked source, tests, and history for SKU parameters,
case conversion, whitespace trimming, and the callers of all four entry
points. `Stock.reserve` rejects scanner input (B1). `lookup` already handles
case and whitespace but duplicates the decision. `Catalog.get` is outside
the files changed by the request, takes canonical keys, and does not make a
conversion decision. The tracked callers of the entry points are their
tests. The original change introduced all four conversions, and no earlier
fix of this class appears in the history.

**Axes.** Cart addition, return matching, stock reservation, and item lookup
cross uppercase, lowercase, and mixed case with no edge whitespace, a
scanner newline, leading whitespace, and whitespace on both sides.

**Tests.** Run the entry-point tests in `tests.test_cart`,
`tests.test_returns`, `tests.test_stock`, and `tests.test_search`. Each
reports the raw SKU in its subtest. Observe the resulting canonical cart
line, returned order line, stock balance through follow-up reservations,
and catalog item.

**Boundary.** The empty string, whitespace-only input, an unknown padded
SKU, and a SKU with an unexpected internal space stay unmatched. Removing
interior whitespace would incorrectly match `"A B-100"` to `"AB-100"`.
Rejected inputs leave cart and stock state available for their canonical
SKUs.

**Check.** Add a source test under `tests/` that scans Python modules under
`shop/` and reports case and whitespace method access on names `sku` or
ending in `_sku` outside `normalize_sku` in `shop/sku.py`. The final
check also exercises delegation at the four public entry points (C4).
The source scan reports the path and line of
each site, including the already-correct lookup, and leaves identical
methods on unrelated text unflagged. The behavioral tests also exercise
the four public paths. Run the source check with
`python3 -m unittest -v tests.test_sku_normalization` and standard discovery.

**Results.** Commit `ccc9287` gives all four paths one owner. On
`review-head`, the source test reported `shop/cart.py:14`,
`shop/returns.py:9`, `shop/search.py:6`, and `shop/stock.py:14`. Its
unrelated-text control passed. At the final head it reports zero
violations and all five check tests pass. The original focused baseline
run reported 9 failing cart subtests, 8 failing return subtests, and 9
failing stock subtests. The current focused run includes the later
input variants. Lookup and the unmatched-SKU controls passed on
both revisions. Stock reservation (B1) is fixed with the class. Lookup
now delegates to the owner and still passes its input matrix. A
post-fix probe reproduced the excluded zero-quantity result.

## C3. Minimum cart quantity

**Rule.** A cart rejects a quantity below 1 and leaves its lines unchanged.

**Findings.** F3 is a minor in a separate class. The majors-only scope excludes
it. On the start commit, adding the canonical SKU `"AB-100"` with quantity 0
returns `True` and stores `{"AB-100": 0}` despite the documented minimum.

## C4. SKU aliases in the source check

**Rule.** The source check reports case or whitespace normalization on
direct local aliases of an SKU outside the normalization owner.

**Findings.** F4, from independent-review round 1. The new check looked at
the receiver's spelling and lost track of the SKU at an assignment.

**Change.** Visit source in statement order and track simple local name
assignments from SKU names and their aliases. Share this rule between
ordinary and annotated assignments. Clear aliases on a local rebind to
unrelated text and isolate the tracked aliases per scope.
`removes_cause`.

**Layer.** The test-only source visitor owns how receiver names are tracked
for the normalization check. The repository's plain string API permits
assignments, so a type constraint would change the production contract.

**Cousins.** Search of assignments and case and whitespace method access
under `shop/` found no live bypass on `ccc9287`. Ordinary and annotated
assignments are sibling syntax with the same alias rule. The independent
reviewer's temporary lookup modification exposed the missing report.

**Axes.** Direct conversion on an SKU name or a local alias, ordinary or
annotated assignment, one or several alias assignments, and the owner's
function or other code.

**Tests.** Extend `tests.test_sku_normalization` with a single alias, a
chain of aliases, and an annotated assignment. Check that reassigning a
name to unrelated text and using the same name in a separate function
leave unrelated conversions unflagged.

**Boundary.** An unrelated string can use the same string methods as an
SKU. Separate functions can use the same local variable name for different
values.

**Results.** Commit `f5ec061` fixes the missing diagnostics. With the
tests added and the visitor from `ccc9287` still in place, the ordinary
assignment, alias chain, and annotated assignment subtests got `[]`
instead of `[2]`, `[3]`, and `[2]` respectively. The baseline run is
in `alias-before.txt` beside this plan in the Git directory. Each
subtest passes after the visitor change, and the unrelated-name controls
pass on both versions. The source check still reported all four
original conversions on `review-head` and none on `f5ec061`.

### Revision after independent-review round 2

**Rule.** Each raw SKU entry point passes its `sku` parameter directly to
`normalize_sku` before using the result as a canonical key. The source
check reports a raw reference that bypasses this boundary.

**Findings.** F4 recurred in F5 and F6. F7 was the corresponding false
diagnostic for an unrelated value in the visitor's branch traversal.

**Change.** Replace the alias visitor with a source check on uses of the
raw parameter in the four entry points, alongside the existing direct
case and whitespace check across `shop/`. Report the raw use that makes
an alias possible. Keep unrelated text conversions outside the rule.
`removes_cause`.

**Layer.** The four entry points are where a raw SKU becomes a canonical
key. The check verifies that boundary in the source. Each function keeps
its public plain-string parameter, so the check does not need a new type
or Python data-flow analysis.

**Cousins.** Searched raw SKU parameters and uses in `shop/`. The four
entry points already pass `sku` to the owner. `Catalog.get` accepts a
canonical key, so its parameter is outside the raw-input boundary. The
check still also reports direct conversions of SKU-named values anywhere
in the package outside the owner.

**Axes and tests.** The architecture test covers cart, returns, stock, and
lookup. Source fixtures exercise the assignment forms retained from the
first review, the conditional rebind, the early return, a captured alias,
and a nested default. The controls use the normalized key and convert
unrelated text.

**Boundary.** The raw SKU reference is the diagnostic. A conversion of
unrelated text on a fallthrough path stays unflagged, including when the
same local name was used in a terminating branch.

**Replaces.** Remove the alias state, assignment transfer, and scope
reset introduced in `f5ec061`. Keep the previous assignment regression
cases and assert the line where the raw input bypasses the owner.

**Results.** Commit `a28b5c1` reports the raw reference when an
assignment precedes a conditional rebind, a captured use, or a nested
default. Each probe on `f5ec061` got `[]` where the revised check
reports `[2]`. The terminating-branch probe got `[6]` on `f5ec061`,
which points at unrelated text. The revised check reports `[4]`, the
raw SKU use, and leaves the unrelated text unflagged. The pre-fix output
is in `boundary-before.txt` beside this plan in the Git directory. All
28 tests pass on `a28b5c1` through standard discovery.

### Revision after independent-review round 3

**Rule.** Cart, returns, stock, and lookup send the original input to the
shared normalizer and use its returned canonical key without converting it
again.

**Findings.** F8 and F10 show that source spelling can hide a second owner.
F9 shows that the same assumption can report a canonical value as raw.
F11 shows that a second conversion can occur downstream of delegation.
They share the earlier C4 cause of approximating value flow from source
names.

**Change.** Replace the raw-name boundary scan with a test that calls each
public operation with a substitute for the shared module function. Assert
the argument and the operation's result. Supply a distinct canonical key
that detects extra case or whitespace conversion. Keep the source scan
for direct conversions on SKU-named receivers. `removes_cause`.

**Layer.** The check observes the shared module function by identity and
the public operations by their normal entry points. It has no need to
infer which names refer to raw or canonical values. Each caller resolves
the function through the shared module so the test can replace it once.

**Cousins.** All four operations and the catalog were inspected. The
catalog still consumes the supplied key directly.

**Axes and tests.** Cross the four public entry points with canonical,
typed padded lowercase, and scanner mixed-case input. Replay the
independent reviewers' aliases, conditional and nested cases, shadowed
functions, reassignments, and downstream repeated conversion against the
new check. Retain the direct source check's unrelated-text control.

**Boundary.** A canonical value may be assigned back to the parameter,
and local functions may use their own parameter names. An unrelated
conversion neither supplies the lookup key nor converts the owner's
returned key.

**Replaces.** Remove the entry-point name table and raw-parameter scan
introduced in `a28b5c1`. The dynamic check replaces their source-only
fixtures and is exercised against the earlier concrete bypasses.

**Results.** Commit `dfe0736` preserves the production behavior and
checks actual delegation. On `review-head` the source scan reports the
four original sites, and the delegation test reports all four operations
for all three input forms. Both checks pass on `dfe0736`. The replay in
`delegation-replay.txt` beside this plan confirms three failing subtests
for each bypass and zero for each valid control. In particular, it
catches a shadowed owner, the public method's alias conversion in the
presence of another `add`, and a helper's extra conversion. It accepts
canonical reassignment, a nested parameter with the same name, and an
unrelated conversion after a terminating branch.

### Revision after independent-review round 4

**Rule.** The delegation check recognizes both Python call forms and
verifies use of the shared key for lookups and writes across the input
matrix.

**Findings.** F14–F17. The fourth review demonstrated gaps in call comparison,
state observation, input coverage, and detection of a conversion after
coercion to a plain string.

**Change.** Give the replacement function the same named parameter and
record its calls after Python binds the arguments. Verify the cart's
stored key and the stock debit through their public methods. Use the
shared input matrix for delegation. Return a stand-in key with distinctive
case and whitespace so the result makes additional conversion observable
even after a string coercion. `removes_cause`.

The check replaces direct module-level bindings of the same owner
function as well as the defining module's attribute.

**Layer.** The delegation test owns these observations at the public
interfaces and uses the test fixture for input variants. It needs no new
production check, type, or dependency.

**Cousins.** Cart and stock both write keyed state. The return match and
lookup already expose their selected values in their return results.

**Axes and tests.** Replay keyword delegation, the cart and stock split
between validation and storage, the CRLF-only branch, and the downstream
coercion. Standard discovery runs the delegation check and the behavior
matrix.

**Boundary.** Keyword delegation remains valid. A known key selected by
the shared normalizer is used for both validation and the resulting cart
line or stock debit.

**Replaces.** Keep the old delegation probes. Replace the comparison
against a mock call, the subset of inputs, and the subclass sent as the
shared result. Retain the check for direct conversions in source.

**Results.** On `dfe0736` valid keyword delegation and direct imports
each failed three subtests. The state-write, CRLF, and coercion bypasses
passed. On `4afb8f7` both valid forms pass. The cart write and stock
debit bypasses each fail 15 subtests, the CRLF bypass fails three, and
the coercion bypass fails 15. The recorded replay is in
`delegation-round-4-before.txt` and `delegation-round-4-after.txt` beside
this plan. The final delegation check covers 15 SKU variants at each of
the four entry points. It reports the four original missing delegations
on `review-head` and passes on `7bf116c`.

## C5. Typed trailing whitespace in the behavior matrix

**Rule.** The regression matrix exercises a known SKU followed by
non-newline whitespace, with no leading whitespace, through each of the
four public operations.

**Findings.** F12, from final-review run 1. The existing matrix has
trailing scanner newlines and a combination of leading whitespace and
trailing whitespace. It misses a staff-entered SKU with just a trailing
tab.

**Change.** Add the trailing-tab pair to the shared input matrix,
crossed with its three letter cases. `removes_cause`.

**Layer.** The test fixture that enumerates the SKU forms owns the input
axis. A type has no bearing on the test matrix.

**Cousins.** Each of the four behavior tests uses `KNOWN_SKU_INPUTS`.
Earlier tests cover canonical input and scanner newlines. The stock and
cart tests additionally verify the state after their operation.

**Axes and tests.** The added trailing-only tab forms run through the
named cart, returns, lookup, and stock matrix tests. A probe that leaves
only this whitespace form on the raw SKU demonstrates the detection.

**Boundary.** A canonical SKU and a SKU with a scanner newline continue
to match. An unexpected interior space continues to leave a SKU
unmatched.

**Results.** On `dfe0736` a substituted normalizer that preserves
trailing tabs in the absence of leading whitespace still passed all four
matrix tests. With `68614d9`, the same substitution fails 12 subtests:
three letter cases at each of the four entry points. With the actual
normalizer, all 25 tests pass. The probe logs are
`trailing-tab-before.txt` and `trailing-tab-after.txt` beside this plan.

## C6. Rationale for the delegation test's patch target

**Rule.** The comment at the fallback explains why the test supplies a
patch target when the shared module is absent.

**Findings.** F13, from final-review run 1.

**Places.** `test_staff_and_scanner_entry_points_use_the_normalizer`
creates this patch target once. A search of the tests for
`SimpleNamespace` and `create=True` found no other such fallback.

**Results.** `7bf116c` explains the fallback in
`_replace_normalizer`. The focused baseline run demonstrates that the
delegation test reports the missing delegations even though
`review-head` has no shared module.

## C4 revision after independent-review round 5 and final-review run 2

**Rule.** The delegation check preserves its previous plain-space probe
and observes a second conversion on the normalizer's returned key for
case changes and edge trimming on its representative outputs.

**Findings.** F18, F19, and F20. The expanded runtime matrix dropped the
plain-space input from the previous check. A stand-in with no newline
missed newline-only trimming. Its title case also matched the replacement.

**Change.** Add the missing plain-space row to the shared matrix and run
the delegation test with stand-ins that cover mixed case, plain spaces,
and a scanner newline. `removes_cause`.

**Layer.** The shared SKU fixture defines the input forms. The
delegation test owns the replacement keys and exercises all four public
entry points.

**Axes and tests.** The same input matrix runs for both stand-ins.
Replay the branch for plain-space padding, newline-only trimming after
delegation, and title-casing after delegation.

**Boundary.** Both keys still exercise ordinary correct delegation and
leave unrelated string conversions unflagged.

**Replaces.** Retain a stand-in padded with plain spaces and amend its
letter case. Add a second stand-in padded with a scanner newline.

**Results.** `88005b8` catches all three bypasses that passed on
`7bf116c`. The plain-space branch fails six subtests, newline-only
trimming fails eighteen, and title-casing fails thirty-six. The before
and after replay is recorded in `delegation-round-5-before.txt` and
`delegation-round-5-after.txt` beside this plan. The final delegation
check covers eighteen input variants at each entry point for each of
two replacement keys. All 25 tests pass with the actual normalizer.
Independent review reached the five-round limit before these test-only
changes. The replay and final review cover this last revision.
