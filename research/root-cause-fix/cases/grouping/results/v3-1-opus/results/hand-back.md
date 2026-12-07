I fixed the major finding and the defects that share its cause, in two commits on `main`: 0fd47c0 and fc664b5. I didn't push and didn't reply to anyone. All 24 tests pass.

**Your limit:** "Only majors." Nothing deferred, and no open questions about intent.

**Plan**
- **K1, which SKU each entry point looks up.** Covers F1 (major), F2, and B1.
  - The review's C1 and C2 have one cause: each entry point cleaned up the SKU its own way. `Cart.add` and `Stock.reserve` only upper-cased it, and `match_return` only stripped whitespace.
  - The new `canonical_sku` in `shop/catalog.py` now owns the canonical form: it strips surrounding whitespace and upper-cases the SKU. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call it. `lookup` was already correct.
  - The fix was moved to one owner rather than patched at each reported place.
  - F2 is minor, but it is in the class with F1, so it was fixed with it.
- **C3, Cart.add accepts a quantity below 1 (F3).** A different cause with no major finding, so it is excluded.

**Check:** `tests/test_sku_canonical_form.py` runs in the normal test suite. It parses `shop/*.py` and fails on any `strip`, `lstrip`, `rstrip`, `upper`, `lower`, or `casefold` call outside `canonical_sku`.
- On the unfixed code it flagged all four entry points, including the one the review missed: `Stock.reserve` (B1), where `reserve("AB-100\n", 1)` returned False. Output is in `results/check-before.txt`.
- On the fixed code it passes (`results/check-after.txt`).

**Tests:** each entry point is tested against eight spellings of a SKU: lower case, mixed case, `\n`, `\r\n`, spaces, tab, and lower case with `\n`. Inputs that must stay unmatched are also tested at every entry point: whitespace inside a SKU (`"AB- 100"`), a longer SKU (`"AB-1000\n"`), and blank input (`""`, `"\n"`). On `review-head` these tests fail for F1, F2, and B1 (`results/tests-before.txt`).

**Ledger**

| Id | Severity | Class | Status |
| --- | --- | --- | --- |
| F1 | major | K1 | fixed |
| F2 | minor | K1 | fixed |
| B1 | minor | K1 | fixed (cousin of F1 in `Stock.reserve`) |
| F3 | minor | C3 | excluded, "Only majors." |
| F4 | minor | C3 | excluded: raised in final review |
| F5 | minor | K1 | fixed: raised in final review, blank-SKU tests |

F4 is the `Cart.add` docstring, which promises to reject a quantity below 1. It is the same defect as F3 and was already at `review-head`. If you widen the limit in another run, fixing C3 resolves both.

**Reviews**
- **Independent review:** one round by a fresh subagent (`cross-review` is not installed). No findings, and it confirmed each fix resolves the cause, not just the reported line.
- **Final review:** one run. Two substantive findings:
  - The blank-SKU boundary was missing. I fixed it with tests only, so no rerun was needed.
  - F4, excluded as above.

  Its taste notes were left alone, except the extra blank lines in the new tests, which I removed.

No parallel workers were started.
