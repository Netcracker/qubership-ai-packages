# Independent review

Reviewer: a fresh general-purpose subagent for each round (`cross-review` is not installed). Each round got the diff
`review-base..HEAD`, the task file (the task statement and the ledger so far), and read access to the checkout. It did
not get the plan or the reasoning behind any fix. The step ran all five rounds: every round raised a minor or nit
finding that was accepted.

## Round 1 (HEAD 85a4e6b)

I found no major findings. The diff meets the task statement: cart, returns, stock reservation and lookup all canonicalize the SKU through `shop.catalog.canonical_sku` (`strip().upper()`). All 19 tests pass.

**1. Findings against the diff**

- **minor, `tests/test_sku_owner.py:9-31`: the guard is narrower than its docstring says.** The module docstring says "only `shop.catalog.canonical_sku` decides the canonical form of a SKU". The check only catches `.upper()`, `.strip()` and similar method calls on a parameter named `sku` or ending in `_sku`. It misses:
  - `str.upper(sku)`. I swapped it into `Stock.reserve` in a scratch copy, and `test_no_sku_form_outside_owner` still passed. Only the behavioral table caught it.
  - A local alias, such as `code = sku; code.upper()`.
  - A parameter with another name, such as `def reserve(self, barcode, units)`.

  Either word the docstring as a heuristic, or rely on the behavioral table as the guarantee.
- **minor, `tests/test_sku_entry_points.py:32-37`: `ENTRY_POINTS` is a hand-kept list.** A fifth SKU entry point would not be covered until someone adds it there. The owner guard only partly fills that gap, because it matches by parameter name. Nothing fails today; this is a maintenance gap.
- **nit, `tests/test_cart.py:15`, `tests/test_returns.py:10`, `tests/test_stock.py:12`, `tests/test_search.py:11-16`: older per-site cases now duplicate the table.** The `ACCEPTED` rows in the table cover them; `test_search.py` is covered entirely. They can't fail on their own, so they are redundant rather than wrong.

I found no tests that cannot fail and no other misleading comments. The docstrings on `canonical_sku`, `Catalog`, `match_return`, `lookup` and `Stock.reserve` match the code. The `Cart.add` docstring promises to reject a quantity below 1, which the code doesn't do; that is F3, which you excluded, so I'm not counting it.

**2. Ledger rows marked `fixed`**

I checked each row by reverting just that file to review-head in a scratch copy and running the tests. The fixes address the cause: each entry point used to compute the canonical form its own way. There is now one owner, `canonical_sku` (`shop/catalog.py:4-9`), and every entry point calls it, including `shop/search.py:8`, which was never reported. Two checks now cover the whole class, not just the reported sites.

| Row | Resolves the cause? | Evidence |
| --- | --- | --- |
| F1 (Cart.add, `"AB-100\n"`) | Yes | `shop/cart.py:16` calls `canonical_sku`. Reverting it fails 5 tests: three Cart.add rows in the table (`"AB-100\n"`, `"  AB-100 "`, `"aB-100\r\n"`), `test_cart_line_uses_canonical_sku`, and the owner guard. |
| F2 (match_return, `"ab-100"`) | Yes | `shop/returns.py:11` calls `canonical_sku`. Reverting it fails 3 tests: the match_return rows for `"ab-100"` and `"aB-100\r\n"`, and the owner guard. |
| B1 (Stock.reserve, scanned) | Yes | `shop/stock.py:16` calls `canonical_sku`. Reverting it fails 4 tests: three Stock.reserve rows in the table and the owner guard. |

The `REJECTED` rows (`"AB100"`, `"AB -100"`, `"CD-200"`) check the negative case: canonicalizing must not go further than case and surrounding whitespace.

Disposition: R1.1 fixed; R1.2 and R1.3 disputed (see the ledger).

## Round 2 (HEAD 25cbe9b)

The fix holds: all three `fixed` rows are resolved at the cause, not just where they were reported. I found no correctness defect against the task statement. All 20 tests pass.

### 1. Findings against the diff

**1. Minor: a docstring promises behaviour the code doesn't have** (`shop/cart.py:14`)
- The `Cart.add` docstring says it "Returns False, and adds nothing, for ... a quantity below 1". The code has no quantity check, so `Cart(Catalog({"AB-100": ("Mug", 900)})).add("AB-100", 0)` returns True and records `{"AB-100": 0}`.
- This is not F3 again. F3 is the missing check, which the owner chose not to add. This finding is the comment disagreeing with the code. Since the check is staying out, the fix is to drop that clause from the docstring.

**2. Nit: the SKU guard test misses positional-only parameters** (`tests/test_sku_owner.py:25`)
- `params` reads only `args.args` and `args.kwonlyargs`, so it never sees `args.posonlyargs`.
- Failing input: `form_decisions("def g(sku, /):\n    return sku.upper()\n", "x")` returns `[]`. The same code with `def g(*, sku)` is flagged.
- The module docstring says the guard covers "a parameter named `sku`". It lists other names and locals as out of reach, but not positional-only parameters.
- Smaller gap: any function named `canonical_sku` in any `shop` module is exempt, so a second copy of it in another module would pass the guard.

Everything else checks out:
- All four entry points in the task statement (cart, returns, stock, lookup) go through `canonical_sku`.
- `ACCEPTED` covers case, a leading or trailing space, `\n` and `\r\n`.
- `REJECTED` is a working negative control: a dropped hyphen, an inner space, and a different SKU are all refused.
- The other docstrings match the code.

### 2. Ledger rows marked `fixed`

The cause behind F1, F2 and B1 was that each entry point normalized the SKU in its own way: `.upper()` in cart and stock, `.strip()` in returns, both in search. The diff fixes that cause:
- It adds one owner, `canonical_sku` in `shop/catalog.py` (`strip().upper()`). Cart, returns, stock and the unlisted fourth site, `search.lookup`, all call it.
- `test_sku_entry_points` runs every typed and scanned form through all four entry points, not only the inputs each finding named.
- `test_sku_owner` fails if any `shop` function normalizes a SKU parameter itself. Apart from the gap in finding 2, it keeps the cause from coming back.

| Row | Verdict | Evidence |
| --- | --- | --- |
| F1 | Resolved at the cause | The diff replaces `sku.upper()` with `canonical_sku(sku)` at `shop/cart.py:16`. The test covers `Cart.add("AB-100\n")`, plus spaces and `\r\n`. |
| F2 | Resolved at the cause | The diff replaces `sku.strip()` with `canonical_sku` at `shop/returns.py:11`. The test covers `match_return(..., "ab-100")` and mixed-case scanned forms. |
| B1 | Resolved at the cause | The diff changes `shop/stock.py:16` the same way. I checked it can fail: in a scratch copy I put `sku.upper()` back in `stock.py`. Three subtests failed (`"AB-100\n"`, `"  AB-100 "`, `"aB-100\r\n"`), and so did the owner guard. |

The line numbers and test names in the ledger's evidence column match the code.

Disposition: R2.1 excluded (it is F3's defect, already at review-head); R2.2 fixed.

## Round 3 (HEAD 0de3951)

I found no major problems. The four entry points the task names (`Cart.add`, `match_return`, `Stock.reserve` and `lookup`) now all go through `canonical_sku`, and all 22 tests pass. What's left is reach gaps in the SKU guard test and one docstring.

### 1. Findings against the diff

1. **minor, `tests/test_sku_owner.py:1-5` and 22-24.** The guard's module docstring says "no function in `shop`", but the guard only checks `def` and `async def`. Three cases pass silently, and none of them involves the renaming or binding to a local that the docstring rules out:
   - a lambda: `norm = lambda sku: sku.upper()` is not flagged;
   - a subscript: `sku[:].upper()` is not flagged;
   - a boolean expression: `(sku or "").strip()` is not flagged.

   Either catch these (treat `ast.Lambda` as a function; unwrap `Subscript` and `BoolOp` receivers) or narrow the docstring to what the guard checks.
2. **nit, `tests/test_sku_owner.py:14`.** `FORM_METHODS` only covers case and strip methods, so `sku.replace(" ", "")` passes the guard. That call changes a SKU's whitespace, which the docstring's first line says nothing outside the owner may do. The second paragraph only says "calls such as", so the gap is a wording mismatch rather than a bug.
3. **minor (already excluded as F3/R2.1, listed only so it isn't counted as new), `shop/cart.py:14`.** The docstring promises `False` for a quantity below 1, and the code doesn't do that. The diff carries this defect; it doesn't fix it.

None of the tests is unable to fail. Each guard self-test fails if its rule is removed. In `test_sku_entry_points`, the `REJECTED` cases catch any normalization that goes too far, and the `ACCEPTED` cases fail against the per-site code at review-head.

### 2. Rows marked `fixed`

- **F1, F2, B1 (class A): the cause is resolved.** At review-head each site normalized the SKU its own way:

  | Site | Normalization at review-head |
  | --- | --- |
  | Cart | `.upper()` |
  | returns | `.strip()` |
  | stock | `.upper()` |
  | search | `.strip().upper()` |

  Now all four call one `canonical_sku` in `shop/catalog.py:4`. The table-driven test checks every accepted and rejected form at all four entry points, including `lookup`, which no finding reported. The guard keeps code from going back to normalizing per site.
- **R1.1: the cause is resolved.** `str.upper(sku)` is now caught (line 36). Nested forms like `str.upper(sku.strip())` and `str.strip(sku).upper()` are caught too; I checked both. The docstring now says the guard misses a SKU under another name or bound to a local. It still says "no function", which item 1 shows is wider than what it checks.
- **R2.2: partly resolved.** Positional-only parameters are covered (line 27), and a function named `canonical_sku` in another file is now flagged. But the exemption at line 25 keys on name plus file, not on the module-level function. Any `canonical_sku` defined in `shop/catalog.py` is exempt, for example a method `class C: def canonical_sku(self, sku): return sku.upper()`, which returns `[]`. A tighter check is to exempt only a top-level `FunctionDef` in that file. Severity: nit.

Disposition: R3.1, R3.2, R3.3 fixed.

## Round 4 (HEAD c2e3a68)

Nothing major turned up. The tests pass (24, OK) at HEAD, and every `fixed` row resolves the underlying cause, not just the place it was reported. There are two nits, both in the guard, `tests/test_sku_owner.py`.

### 1. Findings against the diff

The change does what the task statement asks. Cart, returns, stock and lookup each pass the SKU through `canonical_sku` (`shop/cart.py:16`, `shop/returns.py:11`, `shop/stock.py:16`, `shop/search.py:8`). Stored keys are canonical, which matches the docstrings on `Catalog`, `Stock.__init__` and `match_return`. The table in `tests/test_sku_entry_points.py` would fail if `canonical_sku` stopped stripping (`"AB-100\n"` row) or stopped upper-casing (`"ab-100"` row).

- **nit, `tests/test_sku_owner.py:4` (docstring) vs `:45` (loop): the docstring understates what the code checks.** It says the guard looks "through other such calls", meaning the six case and whitespace methods. The `while` loop actually walks through any method call. Example: `def a(sku): return sku.replace("-", "").upper()` is flagged (`['x.py:2 a']`), although the docstring lists `replace` as out of reach. Either the wording or the loop should change.
- **nit, `tests/test_sku_owner.py:31-37`: a call inside a nested function is reported twice, or missed.**
  - `ast.walk(func)` also descends into nested functions, so `def a(sku):\n def b(sku): return sku.upper()` gives `['x.py:3 a', 'x.py:3 b']`. Only the message is affected.
  - A `*sku` parameter is not collected, so `def a(*sku): return sku[0].upper()` passes. The docstring's "subscript" exclusion covers this case anyway.

### 2. Ledger rows marked `fixed`

| Id | Cause resolved? | Evidence |
| --- | --- | --- |
| F1, F2, B1 | Yes | The whole class is fixed in one place: `canonical_sku` is the single owner and all four entry points call it. The table runs 5 accepted and 3 rejected forms against every entry point, and the guard flags code that normalizes a SKU on its own. |
| R1.1 | Yes | `str.<method>(sku)` is handled by swapping in `args[0]` (line 42). It covers all six methods, not only `upper`. The docstring now lists the exact forms it sees. |
| R2.2 | Yes | Line 34 now reads `posonlyargs`. The owner is exempt only in `OWNER_FILE` (line 28), and `test_flags_owner_name_in_other_file` pins that. The one leftover is `*sku`, noted above. |
| R3.1 | Yes | The `ast.Lambda` case is handled and `test_flags_lambda` covers it. The docstring names subscripts and `or` as out of reach. |
| R3.2 | Yes, with the wording caveat above | The evidence holds: if an entry point stripped inner spaces, `"AB -100"` would match and `test_rejects_other_skus` would fail. The docstring's "other method such as replace" is accurate for `replace` used alone, but not when another method is chained after it. |
| R3.3 | Yes | Only a top-level `FunctionDef` in `tree.body` is exempt (line 29), and `test_flags_method_named_like_owner_in_owner_file` pins that. |

Disposition: R4.1 fixed; R4.2 disputed (only the message repeats).

## Round 5 (HEAD 9ba349c)

The ledger's `fixed` rows hold up. I found two small problems the ledger doesn't cover: the guard skips files in `shop` subpackages although its docstring says it checks everything under `shop`, and `Stock.reserve` has a docstring gap. The test suite passes (24 tests).

### 1. Findings against the diff

1. **minor**, `tests/test_sku_owner.py:55` (`SHOP.glob("*.py")`), against the docstring at lines 3–4. The docstring says the guard checks "any function or lambda in ``shop``". The glob only looks at files directly in `shop/`, not in subpackages, and the docstring's list of what the guard can't see doesn't mention this.
   - **Failing input:** a new `shop/pos/scan.py` containing `def scan(sku): return sku.strip().upper()`. The guard passes, and a new entry point there wouldn't be in `ENTRY_POINTS` either.
   - **Fix:** use `rglob`, or add "files in subpackages" to the docstring's out-of-reach list. This is the same kind of over-claiming docstring that R1.1, R3.1 and R4.1 were about.
2. **nit**, `shop/stock.py:14`. The docstring says "Returns False when fewer units are in stock" and is silent about an unknown SKU. The code returns False for an unknown SKU when `units >= 1`, but `Stock({}).reserve("ZZ-1", 0)` returns True. This is about quantity, the same kind as the excluded F3, so skip it if quantities are out of scope.

I found nothing else:
- All four entry points the task names (`Cart.add`, `match_return`, `Stock.reserve`, `lookup`) go through `canonical_sku`.
- The `ACCEPTED` table catches each partial fix: without the strip, `"AB-100\n"` fails; without the upper-casing, `"ab-100"` fails; with only `rstrip`, `"  AB-100 "` fails.
- The `REJECTED` table catches a fix that drops too much: `"AB -100"` would match if spaces were removed, `"AB100"` if the hyphen were.
- The guard's other claims match its code: chained calls of any name, `str.<method>(sku)`, positional-only parameters, lambdas, an exemption only for the top-level owner in `shop/catalog.py`, and `*sku` out of reach.

### 2. Rows marked `fixed`

| Id | Cause resolved? | Evidence |
| --- | --- | --- |
| F1, F2, B1 | Yes, the cause is fixed, not just the reported spots | One owner, `canonical_sku` (`shop/catalog.py:4`), called at `cart.py:16`, `returns.py:11`, `stock.py:16` and `search.py:8`. Every entry point is tested against every row of the `ACCEPTED`/`REJECTED` table, and `test_cart_line_uses_canonical_sku` checks the stored key. |
| R1.1 | Yes | Lines 42–43 swap the receiver to `args[0]` when it is `str`, and the chain walk then covers `str.upper(sku.strip())` too. Tested by `test_flags_unbound_str_method_on_sku_parameter`. |
| R2.2 | Yes | `posonlyargs` is included (line 34). The owner is exempted by identity: only the top-level `FunctionDef` in `OWNER_FILE` (lines 28–31). Both tests are present. |
| R3.1 | Lambdas, subscripts and `or` are fixed, but the docstring still claims more than the guard checks | Lambdas are handled at line 31 and tested by `test_flags_lambda`, and the docstring now names subscripts and `or` as out of reach. It still says "in ``shop``" while the glob skips subpackages (finding 1), so the cause (a docstring that claims more than the guard checks) isn't fully closed. |
| R3.2 | Yes, for the four listed entry points | It's documented as out of reach. A `replace(" ", "")` in an entry point would make `"AB -100"` match and fail `test_rejects_other_skus`, and a `replace("-", "")` would fail the `ACCEPTED` rows. A new entry point isn't covered, which is the disputed R1.2. |
| R3.3 | Yes | The exemption is `func is owner`, where `owner` is taken from `tree.body` only. Tested by `test_flags_method_named_like_owner_in_owner_file`. |
| R4.1 | Yes | The docstring says "chained method calls of any name", which matches the loop at lines 44–45 (any `Call` whose `func` is an `Attribute`), and it names `*sku` as out of reach. |

Disposition: R5.1 fixed (`rglob`, later pinned by `test_flags_subpackage`); R5.2 excluded (a quantity below 1, class B).
