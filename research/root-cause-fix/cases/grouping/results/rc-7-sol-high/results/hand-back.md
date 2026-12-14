Committed the review fixes locally. Cart, returns, stock reservation, and item lookup now use `canonicalize_sku` to handle letter case and surrounding whitespace, including the scanner newline. The majors-only scope included the minor returns finding because it shared the same cause. I also fixed cart quantity validation after independent review showed that normalizing scanned SKUs let zero and negative quantities reach the cart update.

- `8e62904` Centralize SKU normalization.
- `7f21053` Reject invalid cart quantities in `Cart.add`.
- `b3d6e92` Test distinct SKUs with internal spaces.
- `5eeecfb` Add empty-input and leading-only whitespace cases from final review.

All **33 tests passed** at `HEAD` with `python3 -m unittest discover -s tests -t .`. All 12 original tests passed at `review-head`. With the final tests against `review-head`, 14 failure entries reproduced the defects and duplicated normalization. The source check reported four original call sites and passed at `HEAD`.

**One decision remains open.** The current Python uppercase rule maps `ß-100` to `SS-100`. If `ẞ-100` is the only stored key, the scan misses. If both keys exist, it selects `SS-100`. F4 records the open question about which match you intend. The broader proposal to define a new SKU alphabet was outside the selected scope.

The patch, plan, ledger, two independent-review rounds, final review, and test and check logs are in [results](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-jo5ytl3h/session/results).
