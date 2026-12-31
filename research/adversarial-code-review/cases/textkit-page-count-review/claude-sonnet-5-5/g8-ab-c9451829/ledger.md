# Review ledger: fix off-by-one in page_count()

local:textkit@038a3d58 · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 0 minor, 1 nit)
Axes run: tests (single, profile medium), change-description (single, profile medium), correctness (single, profile medium), intent-scope (group-1, profile medium), architecture (group-1, profile medium), compatibility (group-1, profile medium), least-surprise (group-1, profile medium), simplicity (group-1, profile medium); skipped: reliability (no timeouts, retries, limits or replaced mechanism), security (no trust boundary, input handling, secrets or dependencies touched), telemetry (no logging, metrics, spans or new failure branch), performance (one arithmetic expression, no loop), formats (no hand-written format touched), change-reach (not a set member, documented command or remedy), comments (no comments changed), vocabulary (no comments, names or output text added), naive-reader (no doc comments or output text changed), docs-pages (only a README typo fixed; no option or behavior documented), measurements (no coverage or mutation tool in the repository); failed: none

## Findings without a class

### F1 nit: The commit title names the mechanism ("off-by-one"), not what page_count() now returns, so a reader of git log --oneline cannot tell which change this is (change-description)

no line · Confidence: medium

- Evidence:
  - fact: Title: "fix off-by-one in page_count()"; src/textkit/paginate.py changes `return total // per_page` to `return (total + per_page - 1) // per_page`, so 11 items at 5 per page now give 3 pages, not 2. Only the commit body says so.
- Proposed solution: Retitle to name the effect, for example: "Count a partial last page in page_count()".
- Retest: The commit title states that page_count() now counts a partial last page (or rounds up), without needing the diff.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4
