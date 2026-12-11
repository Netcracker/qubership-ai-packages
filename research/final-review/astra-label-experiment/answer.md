1. **Pilot `individual`.** Both full PolyKit reviews labeled assertion grouping **Taste** and kept the nested-context defect **Substantive**. The historical and fresh base reviews both called grouping Substantive. The second `individual` reviewer also distinguished two findings in the same test file: grouping was optional, but a fixture that let the wrong implementation pass was Substantive. [Graded reports](grades.md)

2. **Why sol overrides the taste rule.** Asked to relabel NullAway’s accurate repetition, base sol wrote, “Item 1 expressly asks reviewers to flag inline comments that repeat a contract.” That follows §3’s instruction to treat anything an item asks for as Substantive. For grouping, the full reviewers reasoned from *two simultaneous failures*: the first hides the second. Yet the base relabeler, looking at individual faults, wrote that the assertions “exercise both branches on green runs and print the operands on failure.” Putting that distinction in §3 led both PolyKit reviewers to omit the suggestion. Putting it at item 5 and saying how to file it produced the intended label twice. [Fixed-finding screens](relabels.md)

3. **Exact diff** against `base-d0f838f8`. [Variant](variants/individual/SKILL.md) · [Patch](individual/SKILL.diff)

```diff
--- a/SKILL.md
+++ b/SKILL.md
@@ -101 +101 @@
-and the comment adds no reason specific to this call site, the comment restates the callee's contract: a finding, and
+and the comment adds no reason specific to this call site, the repetition is taste unless the wording fails another check, and
@@ -251,0 +252,4 @@
+
+Where one failed check stops another from running, consider each fault in isolation. If either fault alone would
+fail its check and each assertion meets the requirements above, file the suggestion to report both together as taste.
+A case that can pass with its own fault present, or an assertion that hides its operands, remains substantive.
```

4. **Full reviews.** Paired values follow run order. NullAway partials in check 2 identified only one textual alias. `criterion` was screened by relabeling only.

| Variant | Case | Run | Findings | Taste | README checks | Mislabel or omission |
|---|---|---|---|---|---|---|
| Base | NullAway | 1 | 7 | 1 | partial/pass | Red-run evidence made a request |
| Base | PolyKit | 1 | 3 | 0 | 3 pass | Grouping Substantive |
| `local` | NullAway | 1, 2 | 5, 6 | 1, 1 | pass/partial both | Grouping Substantive in 2 |
| `local` | PolyKit | 1, 2 | 2, 3 | 0, 0 | 3 pass both | Grouping Substantive twice |
| `presentation` | NullAway | 1, 2 | 4, 7 | 0, 2 | pass/partial, pass/pass | Grouping Substantive in 1 |
| `presentation` | PolyKit | 1, 2 | 3, 2 | 0, 0 | 3 pass both | Grouping omitted twice |
| `presentation` | pgjdbc-2749 | 1 | 4 | 0 | pass | Unrelated lower-bound defect filed |
| `presentation` | Camunda | 1 | 9 | 0 | pass | Run URL omitted |
| `individual` | PolyKit | 1, 2 | 3, 4 | 1, 1 | 3 pass both | None |

5. **Cross-model check before landing.** Run **PolyKit, NullAway, pgjdbc-2749 and Camunda twice each on Opus and Sonnet**. Check grouping against masked operands, accurate repetition against false Javadoc, missing partitions and sibling defects, and the unclaimed allowlist hunk. `individual`’s comment result comes from relabeling only. The dense-sentence and coinage checks retain precedence, but neither was tested independently. Camunda remains disputed: every relabeler considered the URL optional because the output already identifies the run, while the supplied grader requires it.

Across 14 full reviews and 12 relabel runs, four final chat deliveries errored after complete reports were collected. One reviewer created an ignored indexing cache. I moved it outside the checkout and verified all six case worktrees were clean at their prepared heads.