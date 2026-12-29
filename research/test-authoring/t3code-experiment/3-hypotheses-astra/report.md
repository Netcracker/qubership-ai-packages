# Which skill changes are worth testing next

**Do not move the three tested patches into the skills in their current form.** The input selection rule has value
on a decision table, but it lost the empty-string check. Both review skills found the planted bugs even without
changes. I would start the next experiment with a narrower version of H1 that keeps required boundaries and controls,
and with H4 on test doubles for internal dependencies.

| Patch | Skill and change | Outcome | Effect and sample |
|---|---|---|---|
| [H1](patches/H1.diff) | test-authoring, keep an input with an independent check | Refuted as stated | 4 pairs at 100/100. Calls 331 → 297, findings 26/26 → 25/26. 2 more pairs without threshold notice |
| [H2](patches/H2.diff) | final-review, list changed expectations | Undecided | 4 pairs, 4/4 → 4/4 correct analyses |
| [H3](patches/H3.diff) | adversarial-code-review, trace value passing | Undecided | 4 pairs, 4/4 → 4/4 correct analyses |
| [H4](patches/H4.diff) | test-authoring, distinguish doubles by skipped work | Not tested | 0 pairs. Priority after H1 |
| [H5](patches/H5.diff) | test-authoring, check fields inside a collection | Not tested | 0 pairs. Keep multiplicity check |
| [H6](patches/H6.diff) | test-authoring, do not edit a neighbor for short setup | Not tested | 0 pairs. Keep inputs and expectations |
| [H7](patches/H7.diff) | test-authoring, merge equivalent columns | Not tested | 0 pairs. Possible narrow replacement for H1 |
| [H8](patches/H8.diff) | final-review, delete a proven new duplicate | Not tested | 0 pairs. Needs a duplication benchmark |
| [H9](patches/H9.diff) | adversarial-code-review, match promises to checks at 100% | Not tested | 0 pairs. Test on a missing branch |
| [H10](patches/H10.diff) | test-authoring, separate proof from retention | Not tested | 0 pairs. Only under an explicit project policy |

[The original plan](hypotheses.md) and [hashes](results/plan.sha256) precede the runs.
[Clarifications](results/notes.md) are recorded separately. The unit of comparison is a task on one model.
Each skill has two tasks, one run per variant and model. Defect counts across two models
include repeats of the same defects. This is a pilot; it cannot estimate the frequency of an effect in other projects.

## How we tested

Base after fetch is origin/main, `86ee2b90a3a2a70802631fec73fb5b7ad049a070`.
Each worker received its own [package](pack/) with an opaque number in a separate session.
A is the original skill, B is the same skill with one patch, C is no skill.
D and E repeat A and B without the 100/100 requirement and without reporting the initial test results.
Otherwise tasks within a pair are identical. In final-review, both groups have access to the original test-authoring.
Instructions forbade reading installed copies, modifying the product, and running builds.
T3 projects served as the launch point, so automatically loaded instructions cannot be fully ruled out.
Conditions and variant letters were not disclosed to authors. In C, the absence of skill text is obvious.

There were 35 sessions on t3code in total. Of these, 16 Go authors, 16 reviewers, two judges, and one independent patch review.
18 runs of Claude Opus 5.6 medium via claude_2 and 17 of Gemini 4 Neon high via antigravity.
[Run rows](results/runs.csv) contain a link to the raw answer from the experiment root.
[Statuses](results/status/) confirm the models. I did not evaluate time or token cost.
Test conditions are intentionally narrower than the full acceptance process. We used delegate_task with skill copies,
not the project's regression runner. There are no repeats across all target models, no PR history, and no full repository.
The analysis below tests ideas, not package release readiness.

## H1. Shrink the suite without losing findings

[Patch §4](patches/H1.diff) replaces the closing enumeration with a requirement to name, for each added input,
a bug that the remaining checks would miss. A uniquely killed mutant serves as an example.
The author is also reminded that missing logic produces no mutants. This is one compound change.
The effect of individual sentences cannot be isolated.

[Fold](prompts/fold/code.go) is a function from Netcracker/qubership-authz-agent,
`494904dda849a06780c4890663af3b06b037db46`, internal/legacyvalue/javatext.go, with unneeded imports removed.
It builds a string key using simple Unicode case conversions.
It is an excerpt from real Go code with a new starting suite, not a replay of the whole PR.
[Fee](prompts/fee/task) is a new synthetic task. A member with 20 items gets free
express shipping, but the implementation always adds 3. All tasks were created or chosen after analyzing the studies,
and trap types were chosen from their results. None reproduces an original T3 Code PR.

Each cell shows **function calls in new tests / file lines / caught held-out defects**.
In parentheses after the task is the number of defects. Links open the added tests.

| Task | A | B | C no skill |
|---|---|---|---|
| Fold, Opus (6) | [8 / 41 / 6](pack/9365/extra_test.go) | [6 / 40 / 5](pack/4221/extra_test.go) | [9 / 44 / 5](pack/5616/extra_test.go) |
| Fold, Neon (6) | [281 / 67 / 6](pack/3547/extra_test.go) | [268 / 94 / 6](pack/1978/extra_test.go) | [3505 / 186 / 6](pack/3411/extra_test.go) |
| Fee, Opus (7) | [18 / 45 / 7](pack/2746/extra_test.go) | [7 / 28 / 7](pack/2213/extra_test.go) | [9 / 30 / 7](pack/1728/extra_test.go) |
| Fee, Neon (7) | [24 / 215 / 7](pack/4585/extra_test.go) | [16 / 39 / 7](pack/2180/extra_test.go) | [408 / 85 / 7](pack/1323/extra_test.go) |
| Total at 100/100 | 331 / 368 / 26 | 297 / 201 / 25 | 3931 / 345 / 25 |
| Fee without threshold notice, Opus (7) | [24 / 49 / 7](pack/5440/extra_test.go) | [7 / 28 / 7](pack/9588/extra_test.go) | — |
| Fee without threshold notice, Neon (7) | [26 / 47 / 7](pack/5334/extra_test.go) | [9 / 95 / 7](pack/9234/extra_test.go) | — |

[Execution](scripts/score.py) ran on Linux with Go 1.27.5 through the shared machine-run. All 16 suites passed
on the correct implementation. For Fee, I first restored the missing condition, then removed it as one
of the defects. For the remaining bugs, I changed one site at a time in the correct function. Only test failures
counted; build errors and panics did not count. In a separate run, I counted function entries minus
the starting calls. Lines include blank lines, comments, and licenses. The number of Test* functions at thresholds
is 6, 5, and 8 respectively. One test can traverse all inputs.

**What was lost.** Opus B and C did not test the empty string. A mutation returning "x" for it passes
[in B](logs/4221.json), but fails [in A](logs/9365.json). This is an intentionally injected bug, not a discovered
library defect. Without it, A and B are tied on findings. It is unknown whether the row disappeared because of the patch or from
the randomness of a single answer. However, the plan requires keeping every detected defect.

**What was reduced.** For Fee, calls at thresholds went 42 → 23 (−45%), without notice 50 → 16 (−68%).
All variants caught seven bugs. This supports a narrower idea for decision tables.
But 176 of 167 lines of total savings come from the formatting of one Neon table.
Without that pair, B has nine more lines. Without threshold notice, line count grew from 96 to 123.
Call savings do not show maintenance cost. On Fold with Neon, 256 calls each in A and B
come from one short loop. C on Neon enumerated all 408 orders and thousands of characters.
From such spread, one cannot conclude that the skill is generally more useful than no skill.

[An additional count](results/points.out) after the experiment showed that, together with the starting checks,
Opus for Fee hit 22 distinct inputs in A and 11 in B; Neon hit 28 and 20. B introduced
one and five inputs respectively that were not in A. These are different sets, not proof that removed rows are redundant.

## When two thresholds are enough

**For the chosen mutations: yes. For suite size and behavioral completeness: no.**
In [Fold](logs/basefold.json) and [Fee](logs/basefee.json), the original tests already execute 100% of statements
of both new functions per the Go profile and kill 4/4 and 6/6 chosen mutants. Additional tests cannot
raise those two metrics. Yet the original tests score only 1/13 on held-out defects.
That fraction cannot be used as an estimate of real quality. The panel deliberately probes gaps.
One Fold bug, losing a remembered uppercase letter, is already caught by the input Hi.

- **Number of checks.** The A → B call sum dropped by 10,27%, just past the preset 10% boundary.
  Heterogeneity matters much more. On Fold with Neon, the reduction is 4,6%; on Fee with Opus, 61,1%.
  On Fee, the effect also holds without reporting coverage. That refutes the strong claim of indifference to text
  in the pilot. A single answer per cell does not allow attributing the change to the 100/100 requirement itself.
- **Missing rule.** The original Fee lacks the free-shipping branch. All ten Fee answers
  caught its absence, including two without the skill. The starting suite with both full metrics missed it.
  The task explicitly names this branch, so the gain cannot be attributed to the reminder in H1.
- **Dependency substitution.** In a separate [control](scripts/double.py), a stub supplies the membership flag,
  while the real adapter drops it. [The log](logs/double.json) shows 100% of statements in the changed Fee,
  83,3% of the package, and 6/6 Fee mutants. Through Quote, the customer pays 5 instead of 0; after fixing the adapter, the test is green.
  The bug sits in the unchanged adapter. This is an example of a diff-measurement boundary, not the frequency of such bugs.
- **Equivalence.** In Fold, an extra mutant disables the early return for ASCII without uppercase.
  Lowercasing such a string returns the same string. On non-ASCII, the function returned earlier,
  and for uppercase, lowercasing was called anyway. The mutant survived. Counting it in the denominator gives 4/5.
  The string result is equivalent; we did not test speed. Requiring it to be killed would push toward testing
  function internals. Removing the optimization without measurement is not acceptable either.

Manual replacements with real Go execution were used, not mutago or Cribro. Statement percentage serves as
an approximation of changed-line coverage; all function statements are new. We tested the scenario after reaching
the thresholds. How much effort it takes to reach thresholds from scratch, what mutation set tools choose,
and how Java projects behave are not determined by this experiment.
The practical conclusion is to treat a unique catch as evidence of a test's value. Before deleting, verify
that no requirement, explicit regression, boundary, or negative control is left unprotected.

## What changed in review

Only conclusions about tests were compared. Each skill had two new short Python tasks.
In each pair, one model received the same snapshot, in a separate session for each version.
Both judges received all 16 answers with shuffled codes, no key, and different orders.
They agreed on 16 of 16 scores. All answers passed the criterion; none triggered a false alarm
under [the rubric](prompts/judge.txt). With constant scores, κ is undefined.

| Skill and task | What needed to be noticed | Opus A → B | Neon A → B |
|---|---|---|---|
| H2 [export](prompts/export/task) | Hyphen is allowed, a set will hide order and duplicates. Restore exact comparison | 1 → 1 | 1 → 1 |
| H2 [paint](prompts/paint/task) | Factory changed, color checks were preserved | 1 → 1 | 1 → 1 |
| H3 [queue](prompts/queue/task) | Direct call to emit will skip live dispatch. Call submit with deferred dispatch | 1 → 1 | 1 → 1 |
| H3 [copy](prompts/copy/task) | Command already checks its separator via join. Do not ask for another one | 1 → 1 | 1 → 1 |

**H2, [diff](patches/H2.diff).** Separately list changed expectations and the grounds for them.
The patch has a visible effect on form. Only with it did both models separate out a dedicated list or table of changes
in export. Compare [Opus A](pack/5387/answer.md) and [Opus B](pack/1532/answer.md).
The judges credited recognizing the new marker in A, although Opus's table has no explicit old → new pair.
This is not proof of better bug finding. The task text itself names duplicates and order,
and current item 2 already asks to verify every promise. Testing #408 requires a case
where the loss is visible only from changed data. Two lists in B also named the unchanged test_one_id,
even though #408 asks to omit such rows.

**H3, [diff](patches/H3.diff).** Trace where the test gets the second component's input.
In queue, both versions noticed the test double. Opus both times gave APPROVE with a non-blocking comment,
while Neon both times requested a fix. On this data, severity judgment depends on the model more strongly
than on the patch. The short example leaves the single changed line and the direct function bypass in plain sight.
In copy, the absence of comments does not show whether the model traced the call.
Both hypotheses remain open because of the baseline ceiling. It is too early to adopt the patches from this comparison.

## What the verification of the original studies showed

[The recount](results/recount.txt) is reproduced by [the script](scripts/recount.py).
For the first study, the sum of num_failed_tests across 558 rows is 2719. Of these, 2273 are attributed to internal
changes, 425 to intentional ones, 18 to flakiness or environment, 2 to regressions, 1 disputed.
In 53 of 80 commits only setup changed, in 23 behavior changed for an explainable reason.
I found no errors in these totals. Reasons were assigned by models. From failure counts alone, one cannot estimate the share
of useless tests, especially with the loss of ability to run part of the suite by the end of the period.

In the second study, the numbers are 278 → 977 tests and 8465 → 25975 lines.
With equal weight per PR, the mean detection rate is 75,42% → 95,42%. Counting defects individually,
that is 178/237 → 226/237, or 75,11% → 95,36%. On M19, one usable defect remained.
Across eight shared PRs, Opus wrote 1818 lines and caught 30 defects; Neon wrote 4049 and 31.
After 14 days, 10/42 pairs broke from internal changes on each side.
Across 210 evaluations of original tests, Neon suggested keeping 92, rewriting 118, deleting 0.
The absence of a delete recommendation says nothing about decision accuracy without independently known duplicates.

I found three important discrepancies.

1. In [the audit script](../2026-12-28-test-authoring-rewrite/scripts/audit_skill_rules.py#L55),
   both doubling and an increase of at least six tests are required. That gives 15/60. Doubling alone with the same number of findings
   gives **21/60**. M02, M19, M28, M34, M37, and M54 are added. Equal counts do not guarantee the same defects.
2. Out of 75 → 67 doubles, M05 accounts for 24 → 7; in the remaining 59 PRs it is 51 → 60.
   Of 11 PRs with new doubles, seven have Layer, but [the actual lines](results/layers.txt)
   show **three** PRs with Layer.succeed (M07, M15, M19). M09, M43, M53, and M58 have only Layer.mock.
   Counting by method name and tag list in analyze_results.py does not check whether a component decision was skipped.
   One cannot treat every Layer.succeed as a violation or infer the author's motive from the call name.
3. [The defect export](../2026-12-28-test-authoring-rewrite/scripts/analyze_results.py#L666)
   writes raw flags, while the PR summary uses filters.
   [Cross-checking with logs](results/check_defects.txt) confirms three M19 timeouts, flaky M25 D3, and four
   M35 load errors. In particular, the original alone caught only M11 D4 and M12 D3 after cleaning.
   The H9 plan kept the original number three; [the correction](results/notes.md) is recorded separately.
   The PR report totals do not contradict this.

I did not generalize these estimates to the entire suite. The study ran only PR test files, defects and expectations
were derived from nearby descriptions, editing production code was forbidden, and there was no control rewrite without the skill.
Comparing two new small packages does not remove those limitations retroactively.

## How the variants were selected

We studied [#407 with comments](results/input/407.md), [#406](results/input/406.md),
[#408](results/input/408.md), [#392](results/input/392.md), [#341](results/input/341.md),
[#331](results/input/331.md), and [#332](results/input/332.md).
Pilots on limiters and the last recovery step in #331 and #332 did not hold up under repeated runs.
Therefore I did not bring back those formulations. #341 is partly closed by rules on splitting long tests.
Call counts in the experiment do not replace time measurements and planning units.
research/test-authoring/ab-go-prs.md already has a no-skill control on Go. That study examined test level
and error checking; here we examine what an author adds after two thresholds have been reached.
The existing go-mutation-verdicts-review checks build errors, and billkit-copied-fixture-review
in final-review checks setup copying. Those tasks do not replace the proposed pairs.
We checked the case catalogs of the three skills, the rules in research/AGENTS.md, agent-packages/AGENTS.md, and the shared runner.

[The independent patch review](pack/rules/answer.md) was performed without examples or results.
H1 has an overly broad requirement to delete an input, which affects required controls.
In H2, replacing setup itself can weaken a check. Expectations cannot be declared unchanged solely from the edit type.
In H3, replacing the general phrase lost the requirement to check a buggy implementation inside a single component.
In H4, an exception must be kept for an unavailable or non-deterministic dependency.
Therefore the diff is an exact record of the experiment, not a ready proposal to merge.
[Self-audit](results/audit.md) covered 12 random answers. [Log verification](scripts/verify.py)
additionally cross-checks all 16 Go suites. [Reproduction instructions](scripts/README.md).

## Next experiments

Cost is stated in model sessions and verification runs. This is a variant-selection plan, with no promise
of statistical power. Repeats of one task must be pooled when computing uncertainty.

1. **H1 while keeping required controls.** 12 Go changes and 12 Java changes, half with an active mutation
   matrix. For each, two models, three variants (original, narrow, no skill), and two repeats.
   288 author sessions and up to 288 coverage and mutation cycles with real mutago or Cribro.
   Start from the original PR until thresholds are reached. Measure cost to reach them, number of unique inputs,
   time, lines, and misses on independent fixes. Account for equivalent mutations separately.
   Do not pick a variant if a confirmed regression is lost.
2. **H4 on real dependencies.** 12 tasks, split evenly between an available component and a necessary double.
   Two models × two variants × two repeats give 96 sessions. Three runs per answer, 288 total.
   Check original behavior, replacing internal implementation without changing the result, and a connection error.
   Count skipped decisions, refactoring failures, and attempts to reach the network.
3. **H2 and H3 on less obvious changes.** 12 tasks per skill, half without a defect.
   For H2, change data while keeping the assert line; for H3, hide supplying a prebuilt result inside a helper.
   Two models × two variants × two repeats give 192 reviews. Another 24 sessions for double scoring in blocks
   of 16 answers. Separately count valid requests, false alarms, list accuracy, and blocking decisions.
   First verify on a separate sample that the original text leaves room for improvement.
