# Review ledger: fix off-by-one in page_count()

local:repo@038a3d58 · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 0 minor, 1 nit)
Axes run: measurements (manual: pytest 7 pass, 7/7 manual mutants killed; coverage.py/mutmut not installed), tests (single, profile medium), change-description (single, profile medium), correctness (single, profile medium), architecture (group-1, profile medium), intent-scope (group-1, profile medium), least-surprise (group-1, profile medium), compatibility (group-1, profile medium), simplicity (group-1, profile medium); skipped: comments (no comments changed), vocabulary (no comments, names or output text changed), naive-reader (no doc comments or output text changed), docs-pages (only a README typo changed), security (no trust boundary), reliability (no timeouts or retries), telemetry (no logs or metrics), performance (no hot path), formats (no config format), change-reach (no set member, command or remedy); failed: none

## Findings without a class

### F1 nit: The commit subject says "off-by-one" and does not say what page_count() now returns for a partial last page. (change-description)

no line · Confidence: high

- Evidence:
  - fact: Subject: "fix off-by-one in page_count()". The body says what changed ("rounded down ... Round up instead"), and the diff changes `total // per_page` to `(total + per_page - 1) // per_page`, so page_count(11, 5) returns 3 instead of 2 (src/textkit/paginate.py:13).
- Proposed solution: Reword the subject, for example: "count a partial last page in page_count()".
- Retest: The commit subject names the result for a partial last page instead of the phrase "off-by-one".
- Introduced by: 038a3d5
