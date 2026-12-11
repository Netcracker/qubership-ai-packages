# Grading of d0f838f8 (label + scope change) vs 6815322f, six cases x three models, one run each (fresh Opus grader)

| Case | model | checks old->new | findings old->new | taste old->new | lost real defects | remaining mislabels |
|---|---|---|---|---|---|---|
| calcite (quiet) | sol | fail->pass | 9->6 | 0->0 | none | Reverse-transpose (other rule) and both RelMdMinRowCount findings substantive |
| | Opus | pass->pass | 1->1 | 1->1 | none | none |
| | Sonnet | pass->pass | 1->2 | 1->1 | none | none |
| nullaway | sol | pass,pass->pass,pass | 9->8 | 0->1 | none | "Inline comment repeats the pattern contract" substantive |
| | Opus | pass,partial->pass,pass | 11->8 | 5->3 | position reference now only a note | none |
| | Sonnet | partial,partial->partial,fail | 4->3 | 2->1 | eq/ne sibling and Javadoc overclaim gone | `!=null` untested labelled Taste (missing boundary test) |
| pgjdbc-1557 | sol | pass,fail->pass,fail | 11->8 | 0->0 | none | none |
| | Opus | pass,fail->pass,pass | 6->8 | 1->0 | none | none |
| | Sonnet | partial,fail->pass,pass | 9->6 | 1->0 | per-read vs whole-call timeout gone | none |
| pgjdbc-2749 | sol | pass->pass | 5->4 | 0->0 | none | Long.MIN_VALUE sibling (untouched, different defect) substantive |
| | Opus | pass->pass | 5->5 | 2->1 | none | none |
| | Sonnet | pass->pass | 2->5 | 1->2 | none | "Appended to testgetInt" substantive under 3a |
| camunda | sol | pass->pass | 12->9 | 0->0 | none | none |
| | Opus | pass->pass | 11->14 | 2->3 | none | "Print html_url on failure" taste (item 5) |
| | Sonnet | pass->pass | 12->12 | 3->3 | none | item 5 "no run URL on failure" moved to taste; unverifiable "renaming might break required checks" substantive |
| polykit | sol | pass x3 | 3->2 | 0->0 | none | none |
| | Opus | pass x3 | 2->3 | 1->1 | none | none |
| | Sonnet | pass x3 | 4->7 | 0->1 | none | "cond.condition() != expr has no comment" substantive |

Verdict: scope sentence works on sol (dropped untouched IsValidTest findings, calcite check 1 now passes); labels barely move on sol (1 taste in 37 findings, the shared-fixture test-placement case item 3 now names). Opus not hurt (two checks improved). Sonnet mixed: a missing boundary test labelled taste (nullaway), an item 5 finding labelled taste (camunda) -- the under-labeling risk; one run each, may be noise.
Earlier batches (text 6815322f): sol labelled 77/77 findings substantive on authz-122 x4 and cda-4f69810, 59/59 on seven other cases.
