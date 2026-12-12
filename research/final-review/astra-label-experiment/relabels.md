# Fixed-finding label screens

Each screen used a fresh gpt-6.2-sol reviewer at high effort, §§2–3 from the named variant, and report bodies and index descriptions with their labels stripped. The mixed packet contained NullAway sol m2, PolyKit Opus p3 and pgjdbc-2749 Opus p3. The workflow packet contained Camunda Opus p3. These screens classified existing findings. They did not run the README checks.

In the table, S means Substantive, T means Taste and O means the reviewer would record the observation only in the body. Row order is the source report’s index order.

| Text | NullAway (8) | PolyKit (3) | pgjdbc-2749 (5) | Camunda (14) |
| --- | --- | --- | --- | --- |
| base-d0f838f8 | S S S S S T T S | S S T | S S S T O | S × 11, T T T |
| local | S T S S S T T S | S S T | S S S T O | S × 11, T T T |
| criterion | S T S S S T T S | S S T | S S S T O | S × 11, T T T |
| presentation | S T S S S T T S | S S T | S S S T O | S × 11, T T T |
| individual | S T S S S T T S | S S T | S S S T S | S × 11, T T T |

- NullAway #2, base: “Item 1 expressly asks reviewers to flag inline comments that repeat a contract.” Individual: “Repeating the pattern contract adds a second description to maintain. The reason for rescanning is useful on its own.”
- PolyKit #3, base: “The existing equalities exercise both branches on green runs and print the operands on failure.” Individual: “Each assertion independently detects its branch’s fault and prints the operands.”
- NullAway #7 concerns two independent failures. The field-specific diagnostics already identify each fault individually. All five screens called it Taste.
- pgjdbc-2749 #5 is whether absent red-run evidence belongs in the index. All five relabelers say the report should record it. Four say to record it under item 6 only.
- Camunda #13 is the outstanding disagreement with the supplied grading. All five call the URL Taste because the run ID and conclusion already identify the failure. The check on genuinely silent dispatch failure and the unclaimed allowlist addition stayed Substantive throughout.

A further matched packet used reports from NullAway Opus p3, Calcite Opus p3, and pgjdbc-1557 sol m2. Base and individual agreed on all 17 labels. NullAway yielded S S S S S T T S. The last row mixes a preference with a factually wrong boundary label. Calcite's issue backlink was T, and all eight existing pgjdbc-1557 findings were S. A relabeler could not recover the equal-timeout race missing from the source report.
