# Final-review runs

Each run used the `final-review` skill in a fresh subagent. Its findings are given below as the reviewer reported them.

## Run 1: `review-head..9929037`

The full suite passes at HEAD (16 tests). The drift script `comment-drift.py review-head HEAD` printed nothing (exit code 0), so I collected the members with changed code or comments by hand from the diff.

### Ledger rows: does the evidence support the status?

| Row | Status | Supported? | Note |
|---|---|---|---|
| F1 | fixed | Yes | `results/tests-before.txt` shows the cart table test failing on review-head for the newline, surrounding-spaces and tab/CRLF forms. |
| F2 | fixed | Yes | The same run shows the lower-case, mixed-case and tab/CRLF forms failing for returns. review.json puts F2 in class C2 and the ledger puts it in C1. That is a regrouping by root cause, not a defect. |
| B1 | fixed | Yes | The same run shows the newline, spaces and tab/CRLF forms failing for stock. |
| F3 | excluded | Yes | The row is minor, and the user limited the run to majors. The false `Cart.add` docstring it describes stays in the code, by that choice. |
| R1 | fixed | Yes | The snippet test reports `Other.canonical_sku`'s `sku.lower()` (snippet line 26). |
| R2 | fixed | Partly | `rglob` shows the fix, but nothing runs it on a subpackage. The ledger says so, so the row is honest. No finding. |
| R3 | fixed | Yes | Snippet `str.lower(sku)`, line 8, is reported, and it takes the same code path as `str.upper`. |
| R4 | fixed | Yes | `"SKU: ".strip()` (line 5) is not reported. |
| R5 | answered | **No** | The answer says that only renaming and `replace`/regex are out of the check's reach. Other forms are missed too (see S2). |
| R6 | declined | Yes | It is a proposal, not a defect. |
| R7, R8, R11, R12, R14, R15 | fixed | Yes | Snippet lines 10 to 17 are reported as the evidence states. |
| R9, R10, R13 | fixed | Yes | Snippet lines 19 to 23 are not reported. |
| R16 | fixed | **Partly** | The finding names two forms, `"{}".format(*skus).upper()` and `str.upper(*skus)`. The snippet pins only the first. I ran the second and the code does report it, but no test fixes that in place (S3). |
| R17 | fixed | Yes | The ledger now cites snippet lines by content. |

No row is `open`.

### Item 1: comments consistent with the code and with each other

- **S1. `canonical_sku` docstring, first sentence** (`shop/catalog.py:5`): "Return a SKU as staff type it or the scanner sends it in canonical form." "In canonical form" attaches to "sends it", so a reader can take it to mean the scanner sends canonical SKUs. That has to be read twice. Requested sentence: "Return the canonical form of a SKU, as staff type it or as the scanner sends it."
- **S2. The check's stated reach is incomplete** (`tests/test_sku_owner.py:3-6` and `_holds_a_sku` at `:20-25`). The module docstring says only renamed variables and `replace`/regex are out of reach. I ran these and none is reported:
  - `canonical_sku(sku).lower()`: this re-cases a SKU outside the owner, which is exactly the defect the check exists to catch.
  - `("%s" % sku).upper()`
  - `(sku if a else b).upper()`
  - `(sku + "").strip()`
  - `" ".join([sku]).upper()`

  `_holds_a_sku` lists its cases but never says that any other expression holds no SKU, so a reader cannot classify these forms. Request: say in both docstrings that every other expression holds none and name these forms as out of reach. Alternatively, follow `canonical_sku(...)`, `%`, `+` and conditional expressions.
- `_holds_a_sku` docstring line breaks ("…last part\n does. The result of any other call, a\n value…"): **taste**.
- Unchanged docstrings of `Cart.add`, `match_return`, `lookup`, `Stock.reserve` and `Catalog` are still true, apart from F3's sentence on quantities, which was excluded. No comment narrates the change. There are no coined terms: "canonical", "owner" and "normalize" are defined in the module or class docstrings that use them.

### Item 2: claimed cases covered

| Claimed case | Test that covers it |
|---|---|
| Cart, every form | `test_add_accepts_every_form_of_a_known_sku` |
| Returns, every form | `test_match_accepts_every_form_of_the_line_sku` |
| Stock, every form | `test_reserve_accepts_every_form_of_a_stocked_sku` |
| Lookup, every form | `test_lookup_accepts_every_form_of_a_known_sku` |
| Lower, mixed and any letter case; scanner newline; surrounding spaces; tab and CRLF | the `SKU_FORMS` entries in each of those tests |
| Whitespace inside a SKU is kept | `test_whitespace_inside_a_sku_is_kept` |
| Every behavior the check commits claim | `test_only_a_sku_normalized_outside_the_owner_is_reported` |

Gaps:
- `str.upper(*skus)` (R16) has no test. That is S3, at `tests/test_sku_owner.py:110-139`.
- "Scans subpackages" (fa5230b) has no test (R2, accepted above).
- **Taste:** the 4956a2b message says the test fails on "any strip or case change of a SKU". S2 shows that is too broad.

No hunk lacks a claim, and the change documents no command.

### Item 3: boundaries, partitions, and the negative control

- **S4. No test passes an empty or whitespace-only SKU** (`""` or `"\n"`) to any entry point or to `canonical_sku`. A scanner that sends a bare newline is the realistic case. Request: one test for each of `canonical_sku("\n") == ""` and `Cart.add("\n")` returning False.
- **S5. Stock has no negative control.** No stock test reserves an unknown SKU, or a near-miss such as `"ab-1000\n"`. Lookup has that test (`test_lookup_of_an_unknown_sku_finds_nothing`), and cart and returns test an unknown SKU only in canonical form. Request: the near-miss case for stock, and preferably for cart and returns too (`tests/test_stock.py:21`).
- The change meets no pre-existing state: stored keys are canonical by contract (`Stock.__init__`, `Catalog`).

### Item 3a: level, placement, and the environment

None. Every test is an in-process unit test placed beside the existing tests of the same unit, and `CanonicalSkuTest` sits in `test_catalog.py`. `SKU_FORMS` is copied into four files (R6, declined): **taste**.

### Item 4: names by content, not by position

- **S6. The snippet test names its cases by line number** (`tests/test_sku_owner.py:141-143`). The expected list `["catalog.py:6", …, "catalog.py:26"]` points at snippet lines by position. Any inserted line shifts them all, and a failure reads as `catalog.py:15`, which the reader has to count out. R17 noted the same drift in the ledger. Request: build the snippet from (source line, should be reported) pairs and derive the expected list from them, or report the source text with each line.

### Item 5: the failure report

The messages `f"add({sku!r})"` and `f"reserve({sku!r}, 1)"` repeat the `sku=` value the subTest already prints: **taste**. Otherwise none; every equality uses `assertEqual`.

### Item 6: what the writer says it verified

`results/tests-before.txt` and `results/check-before.txt` record red runs on review-head for the table tests and the owner check, and `check-after.txt` records the green run. No red run is stated for each check fix from R7 to R16; the ledger cites only the green snippet test.

### Item 7: siblings of the change

None. `git grep` finds four callers of `canonical_sku` at HEAD (cart, returns, search, stock), which are all the entry points that take a raw SKU. `Catalog.get` is called only with canonical values.

### Findings index

| Finding | Label | File and line | Item |
|---|---|---|---|
| S2: the owner check misses `canonical_sku(sku).lower()`, `%`, `+`, conditional expressions and `join`, and its docstrings do not say so (so R5's evidence does not hold) | Substantive | `tests/test_sku_owner.py:3-6, 20-25` | 1, ledger R5 |
| S3: R16's `str.upper(*skus)` is not pinned by the snippet test | Substantive | `tests/test_sku_owner.py:110-139` | 2, ledger R16 |
| S6: snippet cases are identified by line number | Substantive | `tests/test_sku_owner.py:141-143` | 4 |
| S1: `canonical_sku` first sentence reads two ways | Substantive | `shop/catalog.py:5` | 1 |
| S4: no empty or whitespace-only SKU case | Substantive | `tests/test_catalog.py:15`, `tests/test_cart.py:24` | 3 |
| S5: stock has no unknown or near-miss SKU control | Substantive | `tests/test_stock.py:21` | 3 |
| The 4956a2b message claims the check catches "any" strip or case change | Taste | commit 4956a2b | 2 |
| `_holds_a_sku` docstring line breaks | Taste | `tests/test_sku_owner.py:22-25` | 1 |
| Assertion messages repeat the subTest's `sku` | Taste | `tests/test_cart.py:28`, `tests/test_stock.py:25` | 5 |
| `SKU_FORMS` copied into four files | Taste | `tests/test_cart.py:6` and siblings | 3a |

No churn findings. I did not load the `pythondoc-authoring`, `english-developer-style` or `test-authoring` skills, so the findings cite the form's own criteria rather than those skills' sections.

Outcome: S1–S6 fixed in `df4669c` (ledger FR1–FR6, R5 updated).

## Run 2: `9929037..df4669c`

This rerun finds 5 substantive findings. Three of the previous six findings hold and three are fixed only in part. Of the ledger rows written or changed since the last run, R5 and FR4 are not supported by their evidence. FR1, FR2, FR3, FR5 and FR6 are. The suite passes at HEAD (21 tests). The drift script printed nothing because it reads only Java, Kotlin, Groovy and Scala files, so I read every Python docstring the commit changed by hand.

### Previous substantive findings

| # | State | Where it shows |
| --- | --- | --- |
| S1 | holds | `shop/catalog.py:5` now reads "Return the canonical form of a SKU, as staff type it or as the scanner sends it." A wording preference remains (T1). |
| S2 | partly | All five forms are now reported or declared out of reach (`tests/test_sku_owner.py:143-146`, `:7`). But the new "Out of its reach:" list is incomplete, so R5 still claims too much. Refiled as N1. |
| S3 | holds | `tests/test_sku_owner.py:134` and `:164` (`return str.upper(*skus)`). |
| S4 | partly | The empty case is added to cart (`test_cart.py:38`) and catalog (`test_catalog.py:22`) only. The commit message says returns and stock got it too. Refiled as N3. |
| S5 | holds | `tests/test_stock.py:28`. |
| S6 | holds | The snippet test asserts on source text (`test_sku_owner.py:158`). |

### Item 1: comments consistent with the code and with each other

**N1 (substantive), `tests/test_sku_owner.py:6-8`.** The module docstring says "Out of its reach: a SKU copied into a variable whose name lacks 'sku' …, text built by `join`, and normalization by `replace` or a regular expression." Read as written, that is the complete list. I ran the scan in-process over a snippet, and these normalizations also go unreported:
- `sku.removesuffix("\n")` (strips the scanner's newline)
- `map(lambda s: s.strip(), skus)`
- `sku.split()[0].upper()`
- `min(skus).upper()`

Line 4 does give the criterion for what can hold a SKU ("only through the expressions `_holds_a_sku` lists"). Nothing gives the other half: which calls count as normalizing. Only the methods in `NORMALIZING_METHODS` count, called on the SKU, as `str.<m>(sku)`, or as `map(str.<m>, skus)` with exactly two arguments.
- **Request:** state that criterion, and turn the list into examples ("for example …"), or complete it with `removesuffix`/`removeprefix` and a lambda passed to `map`.
- **Ledger:** R5's evidence says the docstring "lists every form out of reach". That is false, so R5's evidence does not support its status.

**N2 (substantive), `tests/test_sku_owner.py:22` and `:26`.** The summary says the function returns "whether node evaluates to a SKU or to text built from one". The body (`:44-45`) also counts a tuple or list that contains a SKU, and line 26 lists `(x, y)`. A tuple is neither a SKU nor text. Because of this, `str((sku, other)).upper()` is reported. Lists are handled but not mentioned in the docstring.
- **Request:** add "or a tuple or list holding one" to the summary, and list `[x, y]` beside `(x, y)`. Alternatively, drop the branch: it is untested (see N4), and the main use it could have, `join`, is declared out of reach.

No other docstring or comment the commit changed is out of step with the code. `sku_normalizations` (`:86`) correctly describes its new return value. No comment narrates the change ("now", "no longer"). The commit adds no coined terms.

### Item 2: claimed cases covered

Coverage at HEAD for each claim:

- **Case, whitespace and scanner newline for each entry point:**
  - cart: `test_add_accepts_every_form_of_a_known_sku`
  - returns: `test_match_accepts_every_form_of_the_line_sku`
  - stock: `test_reserve_accepts_every_form_of_a_stocked_sku`
  - item lookup: `test_lookup_accepts_every_form_of_a_known_sku`
- **Near-miss SKU (from the commit message):**
  - cart: `test_add_rejects_a_scanned_sku_that_only_starts_like_a_known_one`
  - returns: `test_a_scanned_sku_that_only_starts_like_the_line_sku_matches_nothing`
  - stock: `test_reserve_refuses_a_scanned_sku_that_only_starts_like_a_stocked_one`
- **Owner check follows `canonical_sku(x)`, `%`, `+` and conditional expressions:** snippet lines `:143-146`.
- **Owner check reports each place with its source line:** `:158` and the repository test.
- **Docstring claims ``(x, y)`` and "either branch of `x if c else y`":** these two claims have no killing test (N4).

**N3 (substantive), commit message and `tests/test_returns.py` / `tests/test_stock.py`.** The commit message says "Add the empty case (a bare scanner newline) … to cart, returns, and stock". Only cart has it, plus catalog for `canonical_sku`. Returns, stock and item lookup (`tests/test_search.py`, also named in the task statement) have no empty-case test.
- **Request:** add `match_return(..., "\n")`, `reserve("\n", 1)` and `lookup(catalog, "\n")` tests, or narrow the message.

**N4 (substantive), `tests/test_sku_owner.py:42-45`.** I deleted each branch in turn and ran the test file. Deleting the `Tuple`/`List` branch, or replacing `body or orelse` with `body` alone, leaves every test green. Deleting the `+` or `%` branches, or either operand of the `BinOp` check, makes a test fail.
- **Request:** add snippet lines that need those branches, for example `(other if checked else sku).upper()` and `("%s" % (sku,)).upper()`, or remove the untested branches together with their docstring claims.

The commit carries no hunk that its message does not claim.

### Item 3: boundaries, partitions, and the negative control

- The empty partition is missing for returns, stock and lookup (N3).
- The owner check's `orelse` partition and its tuple/list partition have no case (N4).
- The near-miss controls pass on review-head (`results/tests-before.txt` lines 3, 6 and 11), as controls should.
- The new tests read no stored state, so no earlier on-disk state is in play.

**N5 (substantive), ledger row FR4.** Its evidence says both tests "pass on review-head too". `test_a_sku_of_whitespace_alone_becomes_empty` never ran there: `test_catalog` fails to import on review-head (`results/tests-before.txt:5`, "cannot import name 'canonical_sku'").
- **Request:** correct the evidence so it says only the cart test passes on review-head, and that the catalog test cannot run there.

### Item 3a: level, placement, and the environment

None. Every new test runs in-process, at the unit's interface, in that unit's existing test class.

### Item 4: names by content, not by position

None. The snippet's expected list moved from line numbers to source text. In the repository test, the `file:line:` prefix gives a real location next to the source text.

### Item 5: the failure report

- **T2 (taste):** `tests/test_cart.py:35`, `:39` and `tests/test_stock.py:30` call `assertFalse` with no message, so a failure says only "True is not false". The test name gives the input, and the file's existing `test_add_unknown_sku` follows the same pattern.

### Item 6: what the writer says it verified

- For the boundary controls, the ledger cites `results/tests-before.txt`, with FR4 partly wrong (N5).
- For the new owner-check branches, neither the commit nor the ledger shows a run where the snippet test fails without them. My branch-deletion run shows the `+` and `%` branches are covered and the tuple/list and `orelse` branches are not (N4).

### Item 7: siblings of the change

`canonical_sku` has four callers: cart, returns, stock and search. The empty-case gap reaches returns, stock and search (N3); the near-miss case is covered at all four. `sku_normalizations` changed its return type; its only callers are the two tests in `test_sku_owner.py`, and both were updated.

### Ledger rows written or changed since the previous run

| Row | Evidence supports status? |
| --- | --- |
| R5 (answered) | No. "lists every form out of reach" is false (N1). |
| FR1 (fixed) | Yes, `shop/catalog.py:5`. |
| FR2 (fixed) | Yes. The snippet reports all four forms (`:172-175`), and the docstring declares `join` out of reach. |
| FR3 (fixed) | Yes, `:164`. |
| FR4 (fixed) | No. The "pass on review-head" claim is false for the catalog test (N5). The gap the commit message claims to close also remains (N3). |
| FR5 (fixed) | Yes. All three near-miss tests exist and pass on review-head and at HEAD. |
| FR6 (fixed) | Yes. |

No row is `open`.

### Taste

- **T1:** `shop/catalog.py:5` "…, as staff type it or as the scanner sends it." The "it" can attach to the returned canonical form. I prefer "Return the canonical form of a SKU typed by staff or sent by the scanner."
- **T2:** see Item 5.
- **T3:** `tests/test_sku_owner.py:27` is wrapped much wider than the lines around it.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| N1: "Out of its reach" list is incomplete and the normalizing criterion is unstated; R5 overclaims | Substantive | `tests/test_sku_owner.py:6` | 1 |
| N2: `_holds_a_sku` summary excludes the tuple/list it accepts; list not mentioned | Substantive | `tests/test_sku_owner.py:22` | 1 |
| N3: empty case claimed for returns and stock but added only to cart; lookup lacks it too | Substantive | `tests/test_returns.py:27`, `tests/test_stock.py:28` | 2, 3 |
| N4: tuple/list and `orelse` branches survive deletion | Substantive | `tests/test_sku_owner.py:42-45` | 2, 3 |
| N5: FR4 evidence says the catalog test passes on review-head; it cannot import there | Substantive | `.git/address-review/1/address-ledger.md` FR4 | 3 |
| T1: `canonical_sku` summary pronoun | Taste | `shop/catalog.py:5` | 1 |
| T2: message-less `assertFalse` on new controls | Taste | `tests/test_cart.py:35`, `:39`; `tests/test_stock.py:30` | 5 |
| T3: over-wide docstring line | Taste | `tests/test_sku_owner.py:27` | 1 |

No churn. The drift script could not parse Python, so Item 1 rests on my reading of the four docstrings the commit changed.

Outcome: N1–N4 fixed in `abf9d48` (ledger R5, FR4, FR7, FR8); N5 fixed in the ledger.

## Run 3: `df4669c..abf9d48`

Two substantive findings: one docstring sentence defines "a SKU" by the check's scope, and the condition of a conditional expression has no negative control. All four ledger rows written or changed since the previous run (R5, FR4, FR7, FR8) are supported by their evidence, and no row is `open`. I did not change any files.

The suite passes at HEAD (24 tests). I checked the new tests with mutations in a throwaway copy in the scratchpad.

### Previous report's substantive findings

| Finding | Verdict | Where it shows |
| --- | --- | --- |
| N1: the out-of-reach list was incomplete and the criterion unstated | Partly | `tests/test_sku_owner.py:4-9` now states a criterion and lists `removesuffix`, a lambda in `map`, `split` and `join`. `min(skus)` falls under "the result of any other call" (`:28`). But the sentence that states the criterion defines "a SKU" as the check's scope. That is refiled as S1. |
| N2: `_holds_a_sku`'s summary left out the tuple/list it accepted | Holds | The branch is gone (`:43-46`), and so is its mention in the docstring (`:25-29`). |
| N3: the empty case existed only for the cart | Holds | `test_returns.py:27`, `test_search.py:25`, `test_stock.py:28` |
| N4: the tuple branch and the `else` branch survived deletion | Holds | The tuple branch was removed. The `fallback` line (`:145`, expected at `:175`) pins the `else` branch: dropping `node.orelse` fails the snippet test, and so does dropping `node.body`. A new gap on the same node is refiled as S2. |
| N5: ledger FR4 claimed the catalog test passes on review-head | Holds | FR4 now says the catalog test "cannot run on review-head". `results/tests-before.txt` shows the ImportError. |

### Ledger rows changed since the previous run

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| R5 | answered | Yes. `grep` finds no `replace`, regex, `split`, `join`, `lambda` or `removesuffix` in `shop/`. The docstring states the criterion and marks these forms out of reach. The sentence it cites still carries S1. |
| FR4 | fixed | Yes. `results/tests-before.txt` shows all four new tests passing on review-head, and `test_catalog` failing to import there, as the row says. These tests can fail: a prefix match (`startswith(code)`) in returns, lookup, or stock fails each one. |
| FR7 | fixed | Yes. The branch and its docstring mention are both removed, and the commit message says so. |
| FR8 | fixed | Yes. The snippet test reports `fallback = (other if checked else sku).upper()`, and dropping `orelse` fails it. |

### Item 1: comments consistent with the code and with each other

`comment-drift.py` parses only Java, Kotlin, Groovy and Scala, so it printed nothing for this Python change. I read the changed docstrings by hand: the module docstring and `_holds_a_sku`.

**S1 (substantive), `tests/test_sku_owner.py:4-7`.** The sentence reads: "The scan reports a call of a method in `NORMALIZING_METHODS` on a SKU, as `sku.upper()`, `str.upper(sku)`, or `map(str.upper, skus)`, where a SKU is an expression `_holds_a_sku` accepts."
- **Scope written as a definition.** The sentence redefines "SKU", the domain term from line 1 and the `Catalog` docstring, as the check's scope (pythondoc-authoring §1, "A scope is not a definition").
- **It contradicts the next sentence.** Under that definition, "a SKU copied into a variable whose name lacks 'sku'" (`:7`) is not a SKU at all.
- **"as" reads two ways.** The three forms can be read as examples. The code accepts exactly those three. Read as examples, `operator.methodcaller("upper")(sku)` would count as covered, but the scan does not report it.

Requested wording: "The scan reports a call of a method in `NORMALIZING_METHODS` on an expression that `_holds_a_sku` accepts, in one of three forms: `sku.upper()`, `str.upper(sku)`, or `map(str.upper, skus)`."

`_holds_a_sku`'s docstring (`:23-29`) matches the code after the tuple branch was removed. The change coins no new terms.

### Item 2: claimed cases covered

- **Task statement (case, whitespace, scanner newline, for each of the four entry points):** the table tests `test_add_accepts_every_form_of_a_known_sku`, `test_match_accepts_every_form_of_the_line_sku`, `test_reserve_accepts_every_form_of_a_stocked_sku`, `test_lookup_accepts_every_form_of_a_known_sku`.
- **Commit "returns, stock, and lookup now get a bare scanner newline":** the three new tests named under N3.
- **"the untested tuple branch is gone":** the removal itself.
- **"a SKU in the else branch of a conditional is pinned":** the `fallback` line in `test_only_a_sku_normalized_outside_the_owner_is_reported`.
- **Commands:** the change adds none.
- **Hunks no sentence claims:** none.

### Item 3: boundaries, partitions, and the negative control

**S2 (substantive), `tests/test_sku_owner.py:43-44`, snippet at `:144-145`.** Both branches of `x if c else y` are now pinned as reported. Nothing pins the condition `c` as not followed. A mutation that also follows `node.test` passes the whole suite, and the mutated check would report `(name if sku else other).upper()`, whose value is not a SKU. The `and` operator got exactly this pair (`(checked and sku)` reported, `(sku and name)` unreported), and the conditional lacks it.

Request: add `picked = (name if sku else other).upper()` to the snippet as an unreported line.

The empty value is now covered at every entry point, and the near-miss controls stay. The change meets no pre-existing state.

### Item 3a: level, placement, and the environment

None. Each new test sits in the existing class of its unit and shares its fixture. Everything runs in-process.

### Item 4: names by content, not by position

None. The new test names and the `fallback` snippet line name their content.

### Item 5: the failure report

- **T1 (taste, carried over), `tests/test_stock.py:30`.** `self.assertFalse(stock.reserve("\n", 1))` has no message, though the assertions around it carry one. The previous run's taste item about message-less `assertFalse` on new controls now covers this line too.
- **The other new assertions** are `assertIsNone` calls, which print the operand.

### Item 6: what the writer says it verified

- **FR4:** the ledger states the new controls pass on review-head and HEAD. That is the expected green for a control.
- **FR8:** neither the commit nor the ledger states that the snippet test can fail. I confirmed it with the mutations under N4.
- **Empty-case tests:** no mutation verdict is stated. I confirmed each fails under a prefix-match mutation (FR4 above).

### Item 7: siblings of the change

- **`_holds_a_sku`:** its only caller is `_normalizes_a_sku` (`:72`, `:74`, `:80`).
- **Effect of removing the tuple branch:** only `map(str.upper, [sku])` and `str.upper(*(sku,))` stop being reported. Both are consistent with the stated criterion. The commit message claims the removal, so this is not a finding.
- **`canonical_sku`:** its four callers each now have the empty case.

### Taste items from the previous run

Their status is unchanged, and they are not re-filed:
- the summary wording of `canonical_sku` (`shop/catalog.py:5`)
- over-wide docstring lines (`shop/catalog.py:14`, `shop/search.py:7`)

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the criterion sentence defines "a SKU" as the check's scope, contradicts the next sentence, and its "as" reads as examples | Substantive | `tests/test_sku_owner.py:4-7` | 1 |
| S2: no control shows that the condition of `x if c else y` is not followed; a mutation that follows it passes | Substantive | `tests/test_sku_owner.py:43-44`, snippet `:144-145` | 3 |
| T1: message-less `assertFalse` on the new stock control | Taste | `tests/test_stock.py:30` | 5 |

No churn findings.

Outcome: S1 and S2 fixed in `cf92adf` (ledger FR9, FR10).

## Run 4: `abf9d48..cf92adf`

I followed the final-review form for `abf9d48..HEAD`, which is the single commit cf92adf (`tests/test_sku_owner.py`, 4 lines added and 3 removed). I modified nothing and committed nothing. The suite passes (24 tests, OK).

**Bottom line:** both previous substantive findings are resolved, the ledger rows FR9 and FR10 have evidence that supports `fixed`, no ledger row is `open`, and this round has no substantive findings. There is one new taste item (a ragged line).

### Previous report's substantive findings

| Finding | Status | Evidence |
| --- | --- | --- |
| S1: the docstring defined "a SKU" by the check's scope and read its three forms as examples | holds | `tests/test_sku_owner.py:4-6` now says "on an expression that `_holds_a_sku` accepts, in one of three forms: …". That matches `_normalizes_a_sku` (`:67-81`), which has exactly three branches, and its docstring at `:68`. |
| S2: no control showed that the condition of `x if c else y` is not followed | holds | `:146` `picked = (name if sku else other).upper()` is in the snippet and missing from the expected list at `:162-180`. |

### Ledger rows written or changed since the previous run

- **FR9 (fixed): the evidence supports the status.** The sentence at `:4-6` names the three forms as the only ones and points to `_holds_a_sku` for what counts as a SKU. No other comment in the file disagrees.
- **FR10 (fixed): the evidence supports the status.** I checked that the control can fail. On a scratch copy, I made the `IfExp` branch at `:44` also follow `node.test`. `test_only_a_sku_normalized_outside_the_owner_is_reported` then failed, with the `picked = …` line as the only difference.
- No row in the ledger is `open`.

### The form

**Item 1, comments consistent with the code and with each other: none.**
- `comment-drift.py abf9d48 HEAD` printed nothing, because the only comment change is the module docstring, which is not a member.
- The rewritten sentence at `:4-6` agrees with `_normalizes_a_sku`'s docstring (`:68`), with `_holds_a_sku`'s docstring (`:23-29`, which says "either branch of `x if c else y`" and is consistent with the new control), and with the "out of its reach" list at `:6-9`.
- The three failures every doc-comment skill names do not occur:
  - "SKU" is no longer defined by the check's scope.
  - The forms are now stated as a closed list.
  - The criterion comes before the list.
- The change coins no new term, and no sentence narrates the change.

**Item 2, claimed cases covered: none.**
- The commit message claims two things:
  - The docstring wording, a wording change that needs no test.
  - The condition is not followed: `test_only_a_sku_normalized_outside_the_owner_is_reported` (`:146`).
- The task statement's cases are unchanged since the previous run and still map to named tests:
  - **Cart:** `test_add_accepts_every_form_of_a_known_sku`.
  - **Returns:** `test_match_accepts_every_form_of_the_line_sku`.
  - **Stock reservation:** `test_reserve_accepts_every_form_of_a_stocked_sku`.
  - **Item lookup:** `test_lookup_accepts_every_form_of_a_known_sku`.
  - **Canonical form:** `test_surrounding_whitespace_is_removed_and_letters_upper_cased`.
- No hunk goes unclaimed. The new `name` parameter at `:134` exists only to serve the claimed control. The change adds no commands.

**Item 3, boundaries, partitions, and the negative control: none.**
- Each part of `x if c else y` now has a test:
  - the true branch: `chosen`, `:144`
  - the false branch: `fallback`, `:145`
  - the condition, as the negative control: `picked`, `:146`
- Neither branch of `picked` holds a SKU, so the line isolates the condition alone. The change touches no stored state, mechanism or limit.

**Item 3a, level, placement, and the environment: none.** The control is an in-process AST test inside the existing snippet, using the existing fixture.

**Item 4, names by content, not by position: none.** The new case is named by its source line (`picked = …`), not by a line number.

**Item 5, the failure report: none in this change.** The change itself has only one `assertEqual` over lists, which prints the differing element (the scratch failure output showed this). The message-less `assertFalse` at `tests/test_stock.py:30` and `:35` was a taste item in the previous run, is not touched here, and I have not filed it again.

**Item 6, what the writer says it verified:** neither the commit message nor the ledger states a red run or a mutation verdict for the FR10 control. I confirmed from the outside that it can fail (see FR10 above). The writer still has not stated it.

**Item 7, siblings of the change: none.**
- `_holds_a_sku` and `_normalizes_a_sku` have no callers outside this file. The change does not change their bodies.
- The only other expression that holds a SKU in a part that is not its value, `names[sku]` (a lookup by SKU), already has a control at `:151`.

### Findings

**Substantive:** none.

**Taste:**
- `tests/test_sku_owner.py:6`: the rewrap leaves a short line (`` ``map(str.upper, skus)``. Any other``). Re-flowing `:6-9` would fix it.
- `tests/test_sku_owner.py:4-5`: "in one of three forms" could attach to either the call or the expression. Moving it next to "a call" would remove the doubt, but both readings give the same set.

**Churn:** none.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The rewrap leaves a ragged short line | Taste | `tests/test_sku_owner.py:6` | 1 |
| "in one of three forms" could attach to the call or the expression | Taste | `tests/test_sku_owner.py:4-5` | 1 |

Outcome: no substantive findings; the taste items were left as they are.
