# Pre-run plan, December 29, 2026

Base 86ee2b90. Row order in the table sets priority accounting for value and cost.
Each diff contains the exact English text. Data is in [recount](results/recount.txt).
R = arm_r_paired.csv, D = defects_eval.csv, V = arm_v_verdicts.csv, J = behavior_judge.csv of the second study.
F = part1_deleted_tests_failures.csv, M = part4_test_maintenance.csv of the first.
T: test-authoring, F: final-review, A: adversarial-code-review.
Costs are the number of answers across two tasks and two models, except for separately noted controls.

| Priority and section | Observation and error class | What we change and what we expect | How to refute | Risk and cost |
|---|---|---|---|---|
| [H1](patches/H1.diff) T §4 | R 21/60 doubled tests with no increase in findings. Author lists inputs without checking contribution | Replace the enumeration at the end of the section with a check for what bug other inputs would miss. Credit a unique mutant, check missing logic. Fewer calls at the same sensitivity | Total calls did not drop or at least one previously caught defect was lost. For the author's hypothesis about two thresholds, see below | Loss of rare controls. High value, 12 answers with no-skill control + 4 without thresholds |
| [H2](patches/H2.diff) F item 2 | M 23/80 explained behavior changes, 53/80 setup only. In J M02 both judges see loss of three tests, yet pick that version. #408 | Compare old expectations against the task, separately note weakened and removed ones. More properly explained changes and requests to restore checks | No increase in correct analyses or false requests to restore an allowed change or setup | Long report, noise. High value, 8 |
| [H3](patches/H3.diff) A Verification | R 11/60 added test doubles for the first time. F 2273/2719 class c failures. A prebuilt value supplied by the test hides a wiring bug | Instead of a general quality question, trace value passing and show the missed failure. More substantiated comments | No increase in accurate comments or a request to repeat already-tested passing | Expensive integration. High value, 8 |
| [H4](patches/H4.diff) T §6 | R 7/11 new cases contain Layer. Author mistakes an injected stub for a working dependency | Distinguish by skipped decision. Fewer replacements of local logic when a real implementation is available | Number of doubles did not drop or a transport stub was replaced with the network | Needs a harness with a real dependency, 8 |
| [H5](patches/H5.diff) T §6 | R M01 only the new suite broke from an internal edit at +14, 10/42 in both groups. Whole-element comparison | Shorten the rule and extend it to fields inside a collection. Fewer failures from a new field | No increase in green tests on an added field or a duplicate was missed | Weaker check of exact format, 8 |
| [H6](patches/H6.diff) T §9 | J M02 two judges, three lost tests. #392. Extracting shared setup touches neighbors | Keep short setup, for long setup verify inputs are preserved. Fewer unnecessary edits | Number of touched short neighbors did not decrease or a table row disappeared | Duplication of complex setup, 8 |
| [H7](patches/H7.diff) T §4 | R M42 10→51 at 4→4, M56 2→62 at 3→4. Irrelevant attributes multiply rows | Collapse don't-care conditions, keep distinct reasons. Fewer table rows | No reduction or interaction of two conditions was missed | Premature merging of reasons, 8 |
| [H8](patches/H8.diff) F item 3a | V 0 deletions out of 210, 118 rewrites. Separate evaluation does not show duplicates | Request deleting a new expensive copy only on full overlap. More valid deletions | No increase on exact copies or a unique check was deleted | Loss of a boundary check, 8 |
| [H9](patches/H9.diff) A Verification | D 3 defects caught only by original tests despite overall increase. #406. Score hides a gap | Match promises against checks when citing mutations. More findings for missing behavior | No increase or a request to kill an equivalent mutant | Scope creep beyond the change, 8 |
| [H10](patches/H10.diff) T §4 | F 2 confirmed regressions among 2719 failures, V 0 deletions. #407. One-off proof stays in the suite | Separate reproduction from retention under an explicit policy. Fewer permanent checks for minor consequences | No reduction or loss of proof or of a required test | Long defect lifetime, 12 with no-policy control |

## Selection and criteria

We take H1–H3. For H1, two independent Go packages, including Fold from authz-agent. We give a starting suite
that has already reached both thresholds. We compare A (current), B (patch), C (no skill). On one package we repeat A/B,
hiding the requirement and the report. The size metric is function calls in new tests, plus lines and tests.
We consider the number of cases to depend little on the instruction at 100/100 if the difference in A/B call sums
is at most 10% of A and there is no loss of caught bugs. At A=0, B=0 is required.
Separately we check whether the thresholds suffice on held-out defects and on a missing branch.
This is a check after reaching the thresholds, with no conclusion about how much it costs to reach them.
For H2 and H3, we take one task with a trap and one control task each. A positive conclusion requires a win
in at least one pair without an opposite result. A tie at the ceiling leaves the question open.
All tasks are new, error classes were selected from the studies. One answer per cell, exploratory results.
