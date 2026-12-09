# Final review

## Run 1 (`3bfd257..603e6c7`)

Findings, as the reviewer gave them:

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ledger row R1-2 is declined on the evidence "Same result at `3bfd257`", which is false for `match_return`. This change added `.upper()` there, so `"ıd-100"` now matches `ID-100`. The row needs a corrected statement and a reason for declining that rests on the new behavior. | Substantive | `.git/address-review/1/address-ledger.md` row R1-2; `shop/returns.py:11` | Ledger |
| The `sku_normalizations` docstring, and the f4775c6 commit message, claim the check catches any change to a SKU's case or whitespace. It matches only six methods on receivers named `*sku*`. | Substantive | `tests/test_sku_owner.py:17` | 1 |
| No empty or whitespace-only SKU case. `"\n"` becomes `""`. | Substantive | `tests/test_sku_input.py:22` | 3 |
| R1-2 to R1-5 give "outside the limit; Only majors" as their evidence, but they carry no severity. The real reasons are in the row text, or in root-cause-fix §8 for R1-4. | Taste | `.git/address-review/1/address-ledger.md` rows R1-2 to R1-5 | Ledger |
| R1-1 is minor and was fixed under an "only majors" limit, while F3 (also minor) was excluded. The row should say it was fixed because the run itself introduced it in f4775c6. | Taste | `.git/address-review/1/address-ledger.md` row R1-1 | Ledger |
| The new test class copies the catalog fixture, while the per-unit case tests stay in their own files. | Taste | `tests/test_sku_input.py:26` | 3a |

Other answers of the form: all ledger rows other than R1-2 supported; no `open` row; the `Cart.add` docstring's
quantity clause is false, but that is the excluded F3, already false at `3bfd257`.

What became of them: R1-2 restated and its reason corrected; the docstring now names the criterion (FR1-1, `7d5396d`;
the commit message stays, see the hand-back); `""` and `"\n"` added (FR1-2, `7d5396d`); both ledger taste notes applied;
the fixture taste note left as is.

## Run 2 (`603e6c7..7d5396d`)

Run 1 findings: R1-2 resolved; empty SKU resolved; both ledger taste notes applied; the fixture note left as is; the
check docstring only partly resolved (S1, S2 below).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the new `sku_normalizations` docstring says "a receiver whose name contains sku", but the check matches a variable (any letter case) or a call chain starting at one, not attributes like `self.sku`; its summary also wraps onto two lines | Substantive | `tests/test_sku_owner.py:17` | 1 |
| S2: ledger row FR1-1 is marked `fixed`, but its evidence says the commit-message half is not fixed (§7 makes that half `answered`) | Substantive | `.git/address-review/1/address-ledger.md:18` | Ledger |
| S3: a blank line ends the ledger table, so rows FR1-1 and FR1-2 sit outside it | Substantive | `.git/address-review/1/address-ledger.md:17` | Ledger |
| T1: "another item than" should be "an item other than" | Taste | `tests/test_sku_input.py:21` | 1 |
| T2: the four reject tests are named "another_sku" but now also run non-SKUs `""` and `"\n"` | Taste | `tests/test_sku_input.py:33` (also `:45`, `:57`, `:67`) | 2 |
| T3: row FR1-1 does not say why a minor was fixed under "Only majors" | Taste | `.git/address-review/1/address-ledger.md:18` | Ledger |

What became of them: S1 applied with the reviewer's wording (`2089b25`); S2 split into FR1-1 (`fixed`) and FR1-3
(`answered`, named in the hand-back); S3 blank line removed; T1 and T3 applied; T2 left as is.

## Run 3 (`7d5396d..2089b25`)

Run 2 findings: S2, S3, T1, T3 resolved; T2 left as is; S1 reshaped into N1.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| N1: "a chain of such calls" is narrower than the code, which follows any method call (`sku.replace("-", "").upper()` is reported). This reshapes Run 2's S1, and it leaves ledger FR1-1 (`fixed`) and part of R1-3's evidence unsupported. | Substantive | `tests/test_sku_owner.py:20`; `.git/address-review/1/address-ledger.md` rows FR1-1, R1-3 | 1, Ledger |
| N2: the docstring's newly claimed cases (another letter case, a chained call, `self.sku` excluded) have no case in the control test. | Substantive | `tests/test_sku_owner.py:49` | 2 |
| X1: stale pointers in the ledger evidence. F3 cites `shop/cart.py:17` (line 19 at HEAD), FR1-2 calls HEAD `7d5396d`, and FR1-3 sits before FR1-2. | Taste | `.git/address-review/1/address-ledger.md` rows F3, FR1-2, FR1-3 | Ledger |

What became of them: N1 applied with the reviewer's wording, and N2 added `SKU.lower()`, `sku.replace('-', '').upper()`,
and `self.sku.upper()` to the control test (`6a3eead`); X1: F3 now cites both lines and FR1-3 moved last; FR1-2 keeps
`7d5396d`, the commit that added its cases.

## Run 4 (`2089b25..6a3eead`)

Run 3 findings: N1 and N2 resolved; X1 partly (FR1-2's commit kept on purpose).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the control test calls `strip`, `lstrip`, `rstrip` and `casefold` nowhere outside the owner, so removing any of them from `NORMALIZING_METHODS` leaves every test passing (dates back to `f4775c6`) | Substantive | `tests/test_sku_owner.py:50-64` (claim at `:19`) | 2 |
| S2: R1-3's evidence says `git log -p --all` has none of the proposed forms. `6a3eead` added `self.sku.upper()` and `.replace(...)` to the history, in `tests/test_sku_owner.py:60,62`. Narrow the evidence to `git log -p --all -- shop`, which has no hit, so `declined` still stands | Substantive | `.git/address-review/1/address-ledger.md:14` | Ledger |
| T1: the docstring copies the contents of `NORMALIZING_METHODS` as a list; name the constant instead (pythondoc-authoring §4) | Taste | `tests/test_sku_owner.py:19` | 1 |

What became of them: S1 fixed in `ec6e7cf` (ledger FR4-1), shown by a mutant run that removes each method in turn:
four of six survived before, none after. S2: R1-3's evidence narrowed to `git log -p --all -- shop`. T1 applied in
`ec6e7cf`. A fix to a test this run added gets no new review round under address-review steps 5 and 6, so final-review
did not run again over `ec6e7cf`. Runs 2 to 4 reviewed fixes of the same kind and were more than the skill requires.
