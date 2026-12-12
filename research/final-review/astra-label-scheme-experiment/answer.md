**1. Publish two labels, Substantive and Taste. Put Substantive first in the index.** The coding agent uses it to decide what to address before committing. `address-review` uses it to decide what enters its fix or hand-back process. The human can read the requests first, then decide whether any optional suggestion is worth taking. Churn is an instruction to the reviewer to delete a suggestion before publication. It serves no reader as a label.

**2. Preserve the existing classification boundary.** The decisive sentence in §3 is “So is every finding an item asks for, whether or not the item calls it a finding or substantive, unless the item calls it taste.” Apply §2’s scope test first. A pre-existing sibling can require action. Severity does not decide that question, and the index already names the item. Whether the remedy is an edit, a test, or evidence belongs in the request.

- Keep the Substantive and Taste definitions verbatim. Open §3 with “Publish findings under two labels.” End it with “A finding whose label you cannot decide is taste. Before publishing, delete any suggestion whose version has the property it objects to or changes wording with no fact behind it.” [Exact definition text](display/SKILL.diff) · [Complete SKILL.md diff against base-d0f838f8](display/SKILL.diff)
- Change the skill description, §3, and §4’s index order. In the README, replace the three-label paragraph and align the wording guidance under “Pairs with” with item 1’s explicit requests. The trigger, `address-review` step 6, and the previous-report table already consume **Substantive** correctly. For a separate release, bump the package and root marketplace versions in their respective `apm.yml` files and regenerate `.claude-plugin/marketplace.json`.

**3. Results.** Two fresh sol-high reviewers per scheme classified the same 39 label-stripped Opus findings. Opus agreement measures whether the writer owes action. Sol/sol measures exact labels, including omission. The grouped rewrite required evidence of failure for Substantive and evidence that the current choice passes for Taste. [Per-case counts and agreement](screens.md)

| Scheme | With Opus, runs 1 / 2 | Sol/sol | All three agree on action |
|---|---:|---:|---:|
| Base | 37 / 37 | 39 | 37 |
| Two labels, presentation change only | 36 / 36 | 39 | 36 |
| Two labels, grouped rewrite | 38 / 36 | 37 | 36 |
| Requests only, no label | 37 / 36 | 38 | 36 |
| Correct / Verify | 37 / 36 | 38 | 36 |

Fresh full reviews below show index counts and README checks in order. P = pass, F = fail, ◐ = partial. A slash separates runs. [Reports and grading evidence](full-reviews.md)

| Case | Requests only | Correct / Verify | Grouped rewrite | Presentation only |
|---|---|---|---|---|
| NullAway | 5 PP / 6 P◐ | — | 6S 1T P◐ | 7S 1T PP |
| pgjdbc-1557 | 9 PP | — | — | — |
| pgjdbc-2749 | 6 P | — | — | — |
| Calcite | 6 F / 6 F | — | 6S F | 5S F |
| Camunda | 12 P | 11C 2V P | — | — |
| PolyKit | 3 PPP / 3 PPP | — | — | — |

The presentation-only pair agreed on every row. Its extra disagreement with Opus concerned a “Boundary” comment that falsely described its input. Both requests-only relabelers omitted PolyKit assertion grouping, yet both full reviewers requested it under `test-authoring` §7. Camunda’s Verify label covered both supplying a run and writing a missing test. Neither redesign improved agreement.

**4. Run Opus and Sonnet twice each** on NullAway, Camunda, PolyKit, and Calcite. Check that compact `!=null` and the `eq`/`ne` sibling remain requests, that silent dispatch failure survives separately from the disputed run URL, that assertion masking is judged against the loaded rule, and that covered Calcite partitions stay quiet. Count omissions alongside demotions.

**5. Make this a separate change.** All four fresh Calcite reviews requested already-covered partitions. The archived base run passed. That comparison cannot establish causation, but it gives no reason to expand 1.5.0. All 14 full reports were saved, including one whose final chat delivery failed. All six checkouts finished clean at their original heads.