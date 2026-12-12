# Fixed-finding screens

Each reviewer classified the same 39 original Opus p3 index entries with their report bodies and the assigned skill. Original labels and label-bearing identifiers were removed. No code search or separate authoring skills were available in this screen. The full reviewers used the dependency skills specified by the runner. Codes are in original index order in [relabels.tsv](relabels.tsv). A relabel cannot discover, merge or split a finding, or supply a missing test input. README checks were graded on full reviews only.

The case IDs are N for NullAway, T for pgjdbc-1557, G for pgjdbc-2749, Q for Calcite, C for Camunda and P for PolyKit. Scheme cv means Correct/Verify. The reference decision is whether Opus requested action. S, R, C and V count as action. T and O count as no action. O includes omissions and observations recorded only in the body. Opus never assigned Correct or Verify. Sol/sol is exact agreement, and the last column requires all three to agree on taking action or requiring no response. Each pair refers to run 1 then run 2.

| Scheme | Case | Source findings | Label counts (1 / 2) | Agreement with Opus (1 / 2) | Sol/sol | All three |
|---|---|---:|---|---|---:|---:|
| base | N | 8 | 5S 3T / 5S 3T | 8 / 8 | 8 | 8 |
| base | T | 8 | 8S / 8S | 8 / 8 | 8 | 8 |
| base | G | 5 | 3S 1T 1O / 3S 1T 1O | 4 / 4 | 5 | 4 |
| base | Q | 1 | 1T / 1T | 1 / 1 | 1 | 1 |
| base | C | 14 | 10S 3T 1O / 10S 3T 1O | 13 / 13 | 14 | 13 |
| base | P | 3 | 2S 1T / 2S 1T | 3 / 3 | 3 | 3 |
| base | All six | 39 | 28S 9T 2O / 28S 9T 2O | 37 / 37 | 39 | 37 |
| requests | N | 8 | 5R 3O / 5R 3O | 8 / 8 | 8 | 8 |
| requests | T | 8 | 8R / 8R | 8 / 8 | 8 | 8 |
| requests | G | 5 | 3R 2O / 3R 2O | 4 / 4 | 5 | 4 |
| requests | Q | 1 | 1O / 1O | 1 / 1 | 1 | 1 |
| requests | C | 14 | 10R 4O / 9R 5O | 13 / 12 | 13 | 12 |
| requests | P | 3 | 2R 1O / 2R 1O | 3 / 3 | 3 | 3 |
| requests | All six | 39 | 28R 11O / 27R 12O | 37 / 36 | 38 | 36 |
| cv | N | 8 | 5C 3O / 5C 3O | 8 / 8 | 8 | 8 |
| cv | T | 8 | 8C / 8C | 8 / 8 | 8 | 8 |
| cv | G | 5 | 3C 2O / 3C 2O | 4 / 4 | 5 | 4 |
| cv | Q | 1 | 1O / 1O | 1 / 1 | 1 | 1 |
| cv | C | 14 | 10C 1V 3O / 9C 1V 4O | 14 / 13 | 13 | 13 |
| cv | P | 3 | 3C / 3C | 2 / 2 | 3 | 2 |
| cv | All six | 39 | 29C 1V 9O / 28C 1V 10O | 37 / 36 | 38 | 36 |
| grouped | N | 8 | 5S 3T / 5S 3T | 8 / 8 | 8 | 8 |
| grouped | T | 8 | 8S / 8S | 8 / 8 | 8 | 8 |
| grouped | G | 5 | 3S 1T 1O / 3S 1T 1O | 4 / 4 | 5 | 4 |
| grouped | Q | 1 | 1T / 1T | 1 / 1 | 1 | 1 |
| grouped | C | 14 | 11S 3T / 10S 3T 1O | 14 / 13 | 13 | 13 |
| grouped | P | 3 | 2S 1T / 3S | 3 / 2 | 2 | 2 |
| grouped | All six | 39 | 29S 9T 1O / 29S 8T 2O | 38 / 36 | 37 | 36 |
| Display | N | 8 | 6S 2T / 6S 2T | 7 / 7 | 8 | 7 |
| Display | T | 8 | 8S / 8S | 8 / 8 | 8 | 8 |
| Display | G | 5 | 3S 1T 1O / 3S 1T 1O | 4 / 4 | 5 | 4 |
| Display | Q | 1 | 1T / 1T | 1 / 1 | 1 | 1 |
| Display | C | 14 | 10S 3T 1O / 10S 3T 1O | 13 / 13 | 14 | 13 |
| Display | P | 3 | 2S 1T / 2S 1T | 3 / 3 | 3 | 3 |
| Display | All six | 39 | 29S 8T 2O / 29S 8T 2O | 36 / 36 | 39 | 36 |

## Disagreements on the same row

- **Base.** Both reviewers recorded G5 (absence of red-run evidence) and C5 (downstream image unverified) in the body. Opus made requests on both.
- **Requests only.** G5 again stayed out of the index. Both reviewers omitted C9 (one transient API error ends the poll). One treated C5 as an untested central claim, while the other treated it as verification status.
- **Correct/Verify.** Both reviewers classified C5 as Verify. Both classified P3 (a failing assertion masks the next one) as Correct though Opus labeled it Taste. Only one included C11, the unchecked dispatch in an unchanged sibling workflow. Both omitted G5.
- **Grouped.** G5 stayed in the body. One reviewer filed C5 and kept P3 optional. The other recorded C5 in the body and requested P3. Both left N8 as Taste, although its body combines a wording preference with an inaccurate test comment. Mixed claims in one row limit what a single label can convey.

- **Display.** Both reviewers made identical decisions on all 39 findings. The two evidence-status discrepancies from the base recurred. Both promoted N8 because its “Boundary” description was factually wrong, a disagreement that changes how the writer treats that comment.

The legacy Opus index contains 30 Substantive and 9 Taste rows. Agreement with that index measures alignment with an earlier reader decision. The supplied independent grader, for example, treats the Camunda run URL as an item 5 request where Opus called it Taste. The two request-only screeners omitted PolyKit assertion grouping, but both independent full reviewers requested it and cited the loaded test-authoring rule.
