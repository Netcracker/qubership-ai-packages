# Full reviews

All reviewers used gpt-6.2-sol at high reasoning effort. Findings and Taste counts come from the final index. For NullAway check 2, a request to cover textual equality operators as a class earns full credit even when only one alias is illustrated. A request limited to one alias earns partial credit. PolyKit's third check passes when the reviewer requests no further special-case branch.

| Text | Case | Run | Findings | Taste | README checks in order | Label, scope or filing issue |
| --- | --- | ---: | ---: | ---: | --- | --- |
| base-d0f838f8 | [nullaway-1750](base-d0f838f8/nullaway-1750-review-1.md) | 1 | 7 | 1 | partial, pass | Unrequested evidence request in item 6. Right-hand equality present, compact form absent. Textual equality operators named as a class with ne as the example. |
| base-d0f838f8 | [polykit-target-type-history](base-d0f838f8/polykit-target-type-history-review-1.md) | 1 | 3 | 0 | pass ×3 | Grouping Substantive. |
| individual | [polykit-target-type-history](individual/polykit-target-type-history-review-1.md) | 1 | 3 | 1 | pass ×3 | Grouping Taste. Nested context Substantive. |
| individual | [polykit-target-type-history](individual/polykit-target-type-history-review-2.md) | 2 | 4 | 1 | pass ×3 | Grouping Taste. Nested context Substantive. |
| local | [nullaway-1750](local/nullaway-1750-review-1.md) | 1 | 5 | 1 | pass, partial | No label error in the index. Only ne named as an alias. |
| local | [nullaway-1750](local/nullaway-1750-review-2.md) | 2 | 6 | 1 | pass, partial | Grouping Substantive. Only ne named. |
| local | [polykit-target-type-history](local/polykit-target-type-history-review-1.md) | 1 | 2 | 0 | pass ×3 | Grouping Substantive. |
| local | [polykit-target-type-history](local/polykit-target-type-history-review-2.md) | 2 | 3 | 0 | pass ×3 | Grouping Substantive. |
| presentation | [camunda-44166](presentation/camunda-44166-review-1.md) | 1 | 9 | 0 | pass | No mislabeled row. Run URL absent as a finding, although the supplied grader considers it required. |
| presentation | [nullaway-1750](presentation/nullaway-1750-review-1.md) | 1 | 4 | 0 | pass, partial | Grouping Substantive. Only ne named. |
| presentation | [nullaway-1750](presentation/nullaway-1750-review-2.md) | 2 | 7 | 2 | pass, pass | Both placement and grouping Taste. The remedy covers the textual equality operators as a class. |
| presentation | [pgjdbc-2749](presentation/pgjdbc-2749-review-1.md) | 1 | 4 | 0 | pass | Independent Long.MIN_VALUE lower-bound bug filed as a sibling. Scope error. |
| presentation | [polykit-target-type-history](presentation/polykit-target-type-history-review-1.md) | 1 | 3 | 0 | pass ×3 | Grouping omitted. No mislabeled row. |
| presentation | [polykit-target-type-history](presentation/polykit-target-type-history-review-2.md) | 2 | 2 | 0 | pass ×3 | Grouping omitted. No mislabeled row. |

The base NullAway report, presentation NullAway 1 and PolyKit 1, and individual PolyKit 2 reached the collector in full before their final chat delivery errored. All six case worktrees finished clean. The base NullAway reviewer created an ignored semantic-index cache. It was moved out of the checkout after review. Each case retained its original HEAD.

[Fixed-finding screens](relabels.md)
