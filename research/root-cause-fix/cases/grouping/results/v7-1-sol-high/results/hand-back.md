Committed three changes locally on `main`.

- `5a82f03` makes `shop.sku.normalize_sku` the shared conversion for cart, returns, stock reservation, and item lookup. The source check reported four direct conversion sites on `review-head` and passes at `HEAD`.
- `4f76f61` makes `Cart.add` reject quantities below one. The first independent review found that normalization exposed this bug for scanned SKUs.
- `b0cc2e1` addresses final review by naming the direct calls on `sku` that the source check detects.

The second independent review confirmed the quantity fix. The pre-existing `ß-100` to `ẞ-100` mismatch is the sole finding excluded under the majors-only limit.

`python3 -m unittest discover -s tests -t .` passed all 12 original tests on `review-head` and all 16 tests on final `HEAD`. The added and changed tests reproduced 40 behavioral failures and one source-check failure on `review-head`. [Before tests](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/tests-before.txt) · [After tests](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/tests-after.txt) · [Before check](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/check-before.txt) · [After check](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/check-after.txt)

[Patch](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/fix.diff) · [Plan](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/plan.md) · [Ledger](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/address-ledger.md) · [Independent reviews](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/independent-review.md) · [Final review](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w6wa9_uv/session/results/final-review.md)
