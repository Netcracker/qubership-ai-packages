# Review addressed: fixture/grouping #1

The run started from `954889c` (review-head) on `main`. It added three commits and pushed nothing; no replies were posted.

**Your answers:** only majors; nothing deferred; adding a lint rule or a test is allowed; go ahead without waiting for approval; don't push or reply.

## What changed

The review listed three findings. F1 (major) and F2 (minor) have the same cause: each SKU entry point cleaned up the SKU itself, and each did only half of it. The cart upper-cased but kept the scanner's trailing newline. Returns trimmed whitespace but kept the letter case. I fixed them together. The cousin search found the same bug in `Stock.reserve` (B1, rated major here): a scanned `"AB-100\n"` reserved nothing.

- **One owner:** `shop.catalog.canonical_sku` (`strip().upper()`) is now the only function that cleans up a SKU. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call it (`4a2ebf0`).
- **Entry-point test:** `tests/test_sku_entry_points.py` checks all four entry points against six SKU forms (upper, lower, mixed case; trailing newline; space and tab; CRLF). It also checks that these find no item: whitespace inside the SKU (`AB -100`), a longer SKU (`ab-1000\n`), an empty string, and a bare newline.
- **Owner check:** `tests/test_sku_canonical_owner.py` reads every module under `shop/`. It fails on any `upper`, `lower`, `casefold`, or `strip` call on a name containing `sku` outside `canonical_sku`, and leaves the same calls on other values alone. It sees only names containing `sku`; it does not follow aliases or `str.upper(sku)`.
  - On the unfixed code it flagged `cart.py:14`, `returns.py:9`, `search.py:6`, and `stock.py:14`. `search.py` was correct but cleaned the SKU itself. It passes at HEAD.
  - It runs in the normal test command.

## Commits

- `4a2ebf0` Canonicalize every SKU entry point through one function
- `abb6644` Search shop/ recursively in the SKU owner check
- `103299d` Test the SKU owner check's walk and the empty scan

## Tests

`python3 -m unittest discover -s tests -t .`: 12 tests, OK at the start; 17 tests, OK at HEAD. The new tests, run against the start code, fail 11 times: 10 entry-point cases (`Cart.add` and `Stock.reserve` on three whitespace forms, `match_return` on four case forms) plus the owner check.

## Ledger

| Id | Severity | Status |
| --- | --- | --- |
| F1 | major | fixed: `4a2ebf0` |
| F2 | minor | fixed: same cause as F1, so the class was fixed whole |
| B1 | major (rated here) | fixed: `4a2ebf0` |
| F3 | minor | **excluded**: `Cart.add(sku, 0)` returns True and stores a 0-unit line, though its docstring says False. It has its own cause and is minor, so your "only majors" limit leaves it out. |
| R1 | proposal | declined: strip BOM and zero-width characters |
| R2 | proposal | declined: upper-case ASCII only |
| R3 | proposal | declined: make the owner check follow aliases |
| R4 | — | fixed: the owner check now reads subpackages |
| R5 | proposal | declined: enforce canonical keys in `Catalog` and `Stock` |
| FR1, FR2 | — | fixed: the check's test name claimed more than it finds; no test covered an empty scan |
| FR3 | taste | declined |

Nothing needs filing.

## Reviews

- **Independent review (round 1, `954889c..4a2ebf0`):** no wrong results. It confirmed that the rule holds on every entry point, that the tests fail without the fix, and that nothing outside `canonical_sku` still cleans up a SKU. Its one valid point was that the check read only the top level of `shop/`, which became R4.
- **No second round:** every later fix touched only tests this run added.
- **`final-review` (run 1):** five substantive findings about the evidence and the tests: R2, R3, and R4 had weak evidence, plus FR1 and FR2. All five are settled in `103299d`, which changes only tests. It was not run again; the rows written after it are FR1–FR3 and the new evidence for R2–R4.

## For you

The message of `4a2ebf0` says the check catches more than it does. The check's docstring and test name now state its real scope. If you want the message corrected, reword it yourself; this run does not rewrite history.
