I fixed the major finding, F1. A scanned SKU still carried its trailing newline, so the cart rejected it. Two other bugs had the same cause and are fixed with it: F2 in returns, and a stock-reservation bug the review didn't report. F3 is excluded under your majors-only limit. The full suite passes: 32 tests at `bc40f9b`, against 12 passing at the start (`4760bdb`). Nothing was pushed and no one was replied to.

## Your limit and answers

Majors only. Adding a lint rule or a test was allowed. Nothing deferred, go on without approval, no push, no replies.

## What was fixed

The review put F1 (cart, major) and F2 (returns, minor) in separate classes. They are one bug: each entry point turned a typed or scanned SKU into canonical form on its own, and each did only part of the job.

| Entry point | What it did |
| --- | --- |
| `Cart.add` | upper-cased, kept the newline (F1) |
| `Stock.reserve` | upper-cased, kept the newline (B1, not in the review, major) |
| `match_return` | stripped whitespace, kept the case (F2) |
| `lookup` | both; it was right |

I merged them into one class, C1. Because F1 is major, the whole class was in scope, so F2 and B1 were fixed with it.

- **Where the rule now lives:** one function, `shop.catalog.canonical_sku(sku)`, which returns `sku.strip().upper()`. All four entry points call it.
- **Tests:** for each entry point, a table of input forms that must find `AB-100` (canonical, lower case, mixed case, trailing newline, surrounding space and tab). Control inputs must find nothing: whitespace inside the SKU, an empty SKU, and a newline only. A version of `canonical_sku` that removed all whitespace fails 9 of these (`results/mutation-remove-all-whitespace.txt`).
- **The check I added:** `tests/test_sku_normalization_guard.py` runs in the normal test command. It fails on any `strip`/`upper`/`lower`/`casefold`-style call on a SKU-named value outside `canonical_sku`.
  - On the code before the fix, it reports all four places: `cart.py:14`, `returns.py:9`, `search.py:6` (twice) and `stock.py:14` (`results/check-before.txt`).
  - After the fix it reports nothing (`results/check-after.txt`).
  - Its docstring lists what it cannot see. Example: a SKU copied to another variable before it is stripped.

## Commits (on `main`, after `review-head`)

- `a539df0` Normalize every typed or scanned SKU in one place (the fix)
- `5f21afe` Test SKUs that name no item, and state what the SKU guard sees
- `c7aff8c` Report a SKU normalized through an index in the SKU guard
- `1b15925` Wrap a long docstring line in the SKU guard
- `6c05791` List two more blind spots of the SKU guard
- `9a7205a` Pin that the SKU guard looks only at the receiver's root name
- `af343df` State that the SKU guard walks through calls, and pin letter case
- `bc40f9b` Pin that the SKU guard walks through a function call

Only `a539df0` changes `shop/`. The rest change tests and docstrings in answer to the reviews.

## Tests

Command: `python3 -m unittest discover -s tests -t .`

- **At the start (`4760bdb`):** 12 tests, all pass.
- **At `bc40f9b`:** 32 tests, all pass (`results/tests-after.txt`).
- **The new and changed tests run against `review-head`'s code:** 10 failures and 1 error, all from the defects (`results/tests-before.txt`).
  - The cart and stock tests fail on the whitespace inputs.
  - The returns test fails on the lower- and mixed-case inputs.
  - The guard fails on `shop/`.
  - The catalog test module can't be imported, because `canonical_sku` doesn't exist there yet.

## Ledger

The full ledger is `results/address-ledger.md`; the plan is `results/plan.md`.

- **Fixed:** F1, F2, B1. Also fixed are R1, R2, R4–R7, R9–R13, R16–R18, R21, R22 and R24. These came from this run's reviews and concern the tests, the guard, its docstrings and the ledger.
- **Excluded:** F3 (minor). `Cart.add(sku, 0)` returns True and stores a line of quantity 0, although its docstring promises False. It is left unfixed under "only majors". Text for a follow-up if you want one: "`Cart.add` accepts a quantity below 1: `add("AB-100", 0)` returns True and stores `{"AB-100": 0}`; its docstring says a quantity below 1 adds nothing and returns False."
- **Declined proposals, none of which is a wrong result:**
  - R3: drop the single-input tests the tables now cover.
  - R8: share the SKU input lists across the test files.
  - R19: a test pinning the `(sku or "").strip()` blind spot.
  - R23: restate the rule in the `sku_normalizations` summary.
- **Answered (yours to act on if you want):** R14, R15 and R20. Three commit messages overstate or misdescribe their change. Each is corrected by a later commit's message, and I did not rewrite history:
  - `a539df0` says the guard catches any other SKU normalization;
  - `5f21afe` says the empty and newline-only controls catch a whitespace-removing fix;
  - `1b15925`'s subject says "wrap" but it also adds a definition.

  Reword them before merging if you like.

No source was unreadable: the only one was `review/review.json`.

## Reviews

- **Independent review:** two rounds, each a new reviewer (`results/independent-review.md`).
  - Round 1 confirmed the fix holds at all four entry points, for every input form, and that each named test fails without it. It also found a missing control for stock and lookup, and a guard docstring that claimed too much.
  - Round 2 found nothing broken and two blind spots missing from the guard's docstring.
- **Final review:** five runs (`results/final-review.md`).
  - None found a defect in `shop/`. Every substantive finding was about the tests, the guard's docstrings, or the ledger, and each was fixed, as rows R4–R24 record.
  - Run 5's single finding, an untested docstring example, is fixed in `bc40f9b`. Its new test fails on the variant the reviewer described.
  - I did not run final-review a sixth time: that commit adds one passing test and changes no code.

Other results are in `results/`: `fix.diff` (`git diff review-head HEAD`), `check-before.txt` and `check-after.txt`.
