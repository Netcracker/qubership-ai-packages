# Hypotheses about skill text: what was tested and what happened

Date: 2026-12-29. Skills were taken from `origin/main` = `86ee2b90` of the `qubership-ai-packages` repository.
Hypotheses were recorded before the runs in [hypotheses.md](hypotheses.md); later edits are marked there.

## Conclusions

1. Out of five tested hypotheses, one was confirmed, and its effect is small. The `final-review` edit (H3) makes
   the review name a repeated test: on two bloated test suites, such a finding appeared in 6 out of 6 reviews
   versus 1 out of 6 without the edit. However, each review named one test out of 22–31 added.
2. Both `test-authoring` edits (H1, an upper bound on the number of cases; H2, stubbing an own service through DI
   is a mock) did not produce an effect distinguishable from the variance between two runs of the same text. I
   measured that variance: two runs with the unchanged skill diverge in line count on a single task by up to 21%.
3. The `test-authoring` skill as a whole (H4) does not change the number of caught defects compared to the same
   task without the skill: Opus 45 and 45 out of 47, Neon 59 and 59 out of 61. What changes is the form: with the
   skill there are more named cases (tables), while the line count is the same.
4. The maintainer's hypothesis (H5) holds halfway on one Go task. All 9 runs, including the run without the skill
   and without the criterion, killed 11 out of 11 mutants on the changed lines. At the same time, the test suites
   differ in size by a factor of 8 (23–183 added lines), and all 5 Neon runs locked in with a test a behavior that
   the maintainer's next commit treated as a defect. The mutation criterion saw neither.
5. The "caught defects" metric hit a ceiling again, even though I added mechanical mutants and 8 blindly seeded
   defects per task to the 4 defects from the study. Variants of the skill text cannot be distinguished by this
   metric on such tasks.

| # | Hypothesis | Status | Effect | Sample |
| --- | --- | --- | --- | --- |
| H1 | test-authoring §4: a case stays only if there is a wrong implementation that it alone catches | not confirmed: refuted for Neon, undecided for Opus | lines: Neon +6%, Opus −14% (against the mean of two controls −11%); control variance up to 21% per task | 7 pairs on T3 Code (3 Opus, 4 Neon), 2 pairs on Go |
| H2 | test-authoring §6: stubbing an own module through the DI container is a mock | undecided | own-module doubles (net): Opus 12 → 5, Neon 13 → 9; control repeat gives 12 → 10 and 12 → 8 | 7 pairs; many doubles appear only on one task |
| H3 | final-review, item 3: a test without its "own" wrong implementation is a finding | confirmed, small effect | reviews with a "remove repeat" finding: 1 of 6 → 6 of 6 on two bloated suites; removal loses no defects | 18 reviews on 4 suites (6 Opus, 12 Neon) |
| H4 | skill versus the task without the skill | prediction "difference at most 5 pp" holds; metric at ceiling | defects: Opus 45 → 45 of 47, Neon 59 → 59 of 61; tests by name −15% and −38%; lines −7% and +13% | 7 pairs on T3 Code, 1 pair on Go |
| H5 | criterion "100% diff mutants" makes the number of tests from the skill unimportant | holds partially, one task | mutants 11 of 11 in all 9 runs; lines 23–183; the uncovered case was locked in by 5 of 5 Neon and 0 of 4 Opus | 9 runs on one Go task |
| H6 | final-review: list of changed expectations (issue 408) | not tested | | |
| H7 | adversarial-code-review: own-module mocks and changed expectations | not tested | | |
| H8 | test-authoring §4: do not lock in what the change did not move | not tested; the Go task gave an observation in its favor | 5 of 5 Neon locked in behavior not in the task | |
| H9 | test-authoring §9: check test names after editing a file | not tested; by full name old tests disappeared only on M14: all 10 runs renamed or rewrote 1–2 tests of the changed behavior | | |
| H10 | move the stack-line protocol and runner splitting out of `SKILL.md` | not tested | | |
| H11 | indicator for whole-object comparison | not tested | | |

Spend: 25 Opus runs out of 25 and 42 Neon runs out of 50 (including 4 agents that seeded defects, one review reader,
and one canceled run). Account limits were not triggered.

## How it was tested

- **T3 Code tasks.** Four PRs from the study 2 sample: M14 (PR 40133, server, redacting signed URLs in traces),
  M55 (PR 23532, client, server refresh on disconnect), M58 (PR 37898, GitLab, hidden diff files), M44 (PR 33675,
  Forgejo, Neon only). The agent receives the post-PR code and pre-PR tests, and writes tests. These PRs were not
  named as examples in the reports, but they are included in the aggregate numbers from which H1 and H2 were
  derived.
- **Arms.** C: skill as is. A: skill with the H1 edit. B: skill with the H2 edit. N: the same task without the
  skill. C2: a second run of arm C to measure variance. Every agent is fresh and knows neither the hypothesis nor
  the arm; the run directory is named with a random identifier.
- **Task outside T3 Code.** `qubership-authz-agent`, commit `5b3bdf93` ("allow the agent's own namespace whatever
  the topology names"), Go. Arms C, A, N, and two arms with the criterion: G (no skill, required to bring
  `make mutation-diff` to 100%) and SG (skill plus criterion). In arms without the criterion, the lines about
  mutations were removed from `AGENTS.md`.
- **Reviews (H3).** Input: test suites written by Neon in study 2 for M48 (31 tests), M40 (22), M16 (14), and the
  compact control M45 (12). Arms FRC (`final-review` as is) and FRD (with the H3 edit).
- **Scripted scoring.** Number of added tests by name, non-empty added lines, own-module doubles (`vi.mock` on a
  path inside the repository; `Layer.succeed|mock|effect|sync` on a tag imported from the repository), caught
  defects. Defects are of three kinds: D (4 per task, from study 2), X (mechanical mutants of changed lines), E (8
  per task, seeded by a separate Neon agent that saw none of the tests). A defect that no suite for the task
  catches is excluded from the denominator.
- **Judgments.** The only judgment in scoring is "the review asks to remove a test". The reviewer declares it in
  `findings.json`; a second agent read all 18 reports under random names and compiled the same list anew.

## H1. Upper bound on the number of cases

Edit: [patches/H1-upper-bound-on-cases.diff](patches/H1-upper-bound-on-cases.diff).

```diff
+The same rule bounds the set from above. A case stays only where some wrong implementation of the changed behavior fails
+that case and passes every other case, the existing tests included. Before keeping a case, name that implementation in a
+phrase. A case with none repeats another case: delete it, or, where it differs from that case in one value, make it a
+row of the same table. A control of §7 counts with its case, and the explicit case of a bug fix stays.
```

Arms C and A were compared. Tests, lines, and caught defects from the pair's shared set:

| Task | Model | Tests C → A | Lines C → A | Lines C2 | Defects C → A |
| --- | --- | --- | --- | --- | --- |
| M14 | Opus | 16 → 19 | 253 → 230 | 256 | 12 → 12 of 12 |
| M55 | Opus | 14 → 14 | 485 → 455 | 488 | 15 → 16 of 17 |
| M58 | Opus | 18 → 16 | 409 → 302 | 322 | 18 → 18 of 18 |
| M14 | Neon | 19 → 15 | 337 → 413 | 356 | 12 → 12 of 12 |
| M55 | Neon | 19 → 19 | 819 → 801 | 765 | 16 → 16 of 17 |
| M58 | Neon | 20 → 23 | 420 → 486 | 494 | 18 → 18 of 18 |
| M44 | Neon | 16 → 14 | 316 → 307 | none | 13 → 13 of 14 |
| Go | Opus | +3 → +5 | 23 → 40 | none | mutants 11 → 11 of 11 |
| Go | Neon | +11 → +9 | 125 → 79 | none | mutants 11 → 11 of 11 |

- Opus: lines 1147 → 987, meaning −14%; tests 48 → 49. Almost all of the difference comes from M58, where the
  first control run gave 409 lines and the second 322. Against the mean of the two controls, the difference is −11%.
- Neon: lines 1892 → 2007, meaning +6%; tests 74 → 71. The prediction was "at least −25%".
- Variance between two runs of arm C: Opus +1%, +1%, −21%; Neon +6%, −7%, +18%. The standard deviation of the
  difference between two runs is about 13%.

Verdict: for Neon the hypothesis is refuted by the condition recorded in advance (lines not reduced by 10%). For
Opus it is undecided: −11…−14% on three tasks is comparable to variance. There is no loss of defects. To resolve a
15% effect, 8–10 tasks per model with a control repeat are needed; for a 10% effect, about 15 tasks.

Observation: agents read and follow the rule literally, yet the suite does not shrink. On M14 in arm A, the Opus
agent itself removed product branches one by one and verified that each broke only its own table rows, after which
it kept 19 cases.

## H2. Stubbing an own service through DI

Edit: [patches/H2-own-unit-stub-is-a-mock.diff](patches/H2-own-unit-stub-is-a-mock.diff).

```diff
+  mock of an in-process collaborator tests a fiction. What a double is depends on what it does, not on what installs
+  it. A replacement that returns canned values for one of the project's own in-process units is a stub of an in-process
+  collaborator, whether a mocking library, a module replacement, or the dependency-injection container (a layer, a
+  provider, a binding) supplies it. For such a unit the test takes the real implementation and replaces only what that
+  unit reaches outside the process. `Unavoidable` is a claim: the reviewer asks which of the three reasons applies, and
+  which side effects the double drops.
```

"Net" count: own-module doubles in added lines minus those in removed lines, so that moving an existing setup
within a file is not counted as a new double.

| Task | Model | Doubles C → B | C2 | Lines C → B | Defects C → B |
| --- | --- | --- | --- | --- | --- |
| M14 | Opus | 9 → 3 | 7 | 253 → 279 | 12 → 11 of 12 |
| M55 | Opus | 2 → 2 | 2 | 485 → 513 | 15 → 16 of 17 |
| M58 | Opus | 1 → 0 | 1 | 409 → 308 | 18 → 18 of 18 |
| M14 | Neon | 6 → 5 | 5 | 337 → 336 | 12 → 12 of 12 |
| M55 | Neon | 5 → 3 | 2 | 819 → 876 | 16 → 16 of 17 |
| M58 | Neon | 1 → 0 | 1 | 420 → 527 | 18 → 18 of 18 |
| M44 | Neon | 1 → 1 | none | 316 → 290 | 13 → 13 of 14 |

- Opus: 12 → 5. The control repeat gives 12 → 10.
- Neon: 13 → 9 across four tasks. The control repeat across three tasks gives 12 → 8, which is the same.
- One clear reduction: M14 for Opus, 9 (and 7 in the repeat) → 3. In the control, the server is assembled from
  nine stubs of own services; in arm B there are three, and the rest are real. On M58 the single CLI stub
  disappeared for both models.

Verdict: undecided. The prediction "cut in half" was met for Opus and not met for Neon, and the sample for this
hypothesis was poorly chosen: only on M14 does the control have more than five doubles, while on M58 and M44 there
is only one, leaving no room for an effect to show. About 10 tasks per model are needed where the control places
5 or more stubs of own services. No harm (longer tests, lost defects) was found: lines −4% for Opus and +7% for
Neon; on defects Opus lost one and found one, while Neon was unchanged (59 and 59).

## H3. final-review names a repeated test

Edit: [patches/H3-final-review-repeated-test.diff](patches/H3-final-review-repeated-test.diff).

```diff
+suite that tests only the failing corner is a finding, named as such. For every test the change adds, name the wrong
+implementation of the changed behavior that fails this test and passes the other tests, the existing ones included. A
+test with none repeats another test, and is a substantive finding: it fails together with that test on every change of
+the behavior and is edited with it. The request names both tests and asks to remove the repeat or to make it a row of
+the other. A control that `test-authoring` §7 asks for is not a repeat. Where the change reads or replaces something an
```

Findings asking to remove a test, per review. In parentheses: number of reviews in the cell.

| Suite | Tests in change | Opus FRC | Opus FRD | Neon FRC | Neon FRD |
| --- | --- | --- | --- | --- | --- |
| M48 | 31 | 0 (1) | 1 (1) | 0 and 0 (2) | 1 and 1 (2) |
| M40 | 22 | 1, as a matter of taste (1) | 1 (1) | 0 and 0 (2) | 1 and 1 (2) |
| M16 | 14 | no run | no run | 0 (1) | 0 (1) |
| M45, compact control | 12 | 1 (1) | 1 (1) | 1 (1) | 1 (1) |

- On M48 and M40, the finding appeared in 6 of 6 reviews with the edit and in 1 of 6 without it. With the edit it
  is marked as substantive; without the edit, as a matter of taste. A request to merge two tests into a table
  (another pair, not a repeat) appears on M40 in both arms, in all six reviews: the edit does not affect it.
- The reviews name the same test. On M48 all three reviews with the edit named the table row
  `an equals underline`. On M40 two of the three named `leaves text typed after the formatted span plain`, the
  same test as the single review without the edit; the third named another test.
- Removing the named test loses zero defects: 17 live defects on M48 and 16 on M40 are still caught without it.
- On the compact control M45, both arms of both models found the same thing: a new table row repeats an old test,
  and they ask to remove the old one. The old test alone catches no defect, so this is not a false positive. Even
  without the edit, the skill catches such a repeat through item 3a and `test-authoring` §9.
- On M16 neither arm named anything.
- Reports with the edit are longer: 7.2 findings versus 5.8 on M48 and M40.
- Blind check: a second agent that read the reports without arm or model labels compiled the same list in 16 of 18
  reports. In the remaining two (Neon on M45), the reviewer recorded the request as "merge" and the reader as
  "remove"; the test is the same.

Verdict: confirmed in direction. In magnitude the effect is small: the review names one test. According to the
test-by-defect matrix, the slack on M48 is much larger: each of the 17 live defects is caught by 9 tests on
average (including old ones), all 17 are covered by six tests, and only 2 tests are unique for any defect. On M40
it is 7 tests per defect, a cover of 6, and 3 unique tests. Seventeen defects do not prove that the remaining tests
are unnecessary, but they show the scale: the edit catches a literal repeat and does not turn review into a
remedy for a bloated suite.

Possible confounds. The arm is not blind to the text itself: the edit adds new work to item 3, and the reviewer
may look for a repeat only because it was asked; that is the intended mechanism, not an artifact. Suites M48 and
M40 were selected as the largest ones, so they are bloated by selection; on an average-sized suite (M16) there is
no effect. Repeat runs exist only for Neon.

## H4. Skill versus the same task without the skill

Arms C and N were compared. The task text is identical except for the lines about the skill.

| Task | Model | Tests C → N | Lines C → N | Doubles C → N | Defects C → N |
| --- | --- | --- | --- | --- | --- |
| M14 | Opus | 16 → 7 | 253 → 240 | 9 → 5 | 12 → 12 of 12 |
| M55 | Opus | 14 → 15 | 485 → 526 | 2 → 5 | 15 → 15 of 17 |
| M58 | Opus | 18 → 19 | 409 → 295 | 1 → 1 | 18 → 18 of 18 |
| M14 | Neon | 19 → 2 | 337 → 335 | 6 → 9 | 12 → 12 of 12 |
| M55 | Neon | 19 → 15 | 819 → 959 | 5 → 5 | 16 → 16 of 17 |
| M58 | Neon | 20 → 14 | 420 → 490 | 1 → 2 | 18 → 17 of 18 |
| M44 | Neon | 16 → 15 | 316 → 356 | 1 → 1 | 13 → 14 of 14 |
| Go | Neon | +11 → +13 | 125 → 183 | none | mutants 11 → 11 of 11; package 61 → 64 of 74 |

- Defects: Opus 45 → 45 of 47, Neon 59 → 59 of 61. The composition differs: for Neon, the no-skill arm missed two
  defects that the skill caught (D3 on M55, E4 on M58) and caught two that the skill missed (E3 on M55, E6 on
  M44); for Opus, one in each direction.
- Tests by name are fewer without the skill: Opus −15%, Neon −38%. Lines are the same or more: Opus −7%, Neon
  +13%. Without the skill, the agent writes fewer but longer tests; on M14 Neon packed 335 lines into two tests
  with loops.
- Own-module doubles without the skill are no higher for Opus (12 → 11) and slightly higher for Neon (13 → 17,
  within variance).

Verdict: the prediction recorded in advance ("without the skill, 0–5 pp fewer defects are caught") holds: the
difference is 0 pp for both models. There is no refuting result (more than 10 pp in favor of the skill). However,
the control catches 45 of 47 and 59 of 61, so this metric cannot show a sizable gain from the skill. The skill
noticeably changes the form of the suite (tables, separate named cases), and the value of that form was not
measured here.

## Response to the maintainer's hypothesis (H5)

Claim: with diff coverage and mutant killing on changed lines at 100%, the number of tests that the skill asks
for matters little.

Go task, nine runs ([results/go_runs.csv](results/go_runs.csv)):

| Model | Arm | Tests, net | Test lines | Diff mutants | Package mutants | Test locks in silent read |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | C, skill | +3 | 23 | 11 of 11 | 60 of 74 | no |
| Opus | A, skill with H1 | +5 | 40 | 11 of 11 | 60 of 74 | no |
| Opus | SG, skill and criterion | +7 | 54 | 11 of 11 | 60 of 74 | no |
| Opus | G, criterion without skill | +12 | 79 | 11 of 11 | 60 of 74 | no |
| Neon | C, skill | +11 | 125 | 11 of 11 | 61 of 74 | yes |
| Neon | A, skill with H1 | +9 | 79 | 11 of 11 | 61 of 74 | yes |
| Neon | SG, skill and criterion | +10 | 114 | 11 of 11 | 60 of 74 | yes |
| Neon | G, criterion without skill | +10 | 154 | 11 of 11 | 62 of 74 | yes |
| Neon | N, neither skill nor criterion | +13 | 183 | 11 of 11 | 64 of 74 | yes |
| commit's own tests | | +10 | 83 | 11 of 11 | 61 of 74 | yes |

What follows from this.

1. **The criterion replaces the lower bound here.** All runs killed 11 of 11 diff mutants, even the run without
   the skill and without the criterion. On such a task, the skill's rule on "how many cases there should be" adds
   nothing to the mutant score. This supports the hypothesis, with a caveat: the task turned out to be easy, the
   criterion was never a binding constraint, and I did not observe a case where "the skill left a surviving mutant
   and the criterion forced killing it".
2. **The criterion provides no upper bound.** At the same score of 11 of 11, suites span from 23 to 183 lines. For
   Opus, the arms with the criterion wrote more than the arm with the skill alone (54 and 79 lines versus 23): the
   criterion adds tests rather than bounding them.
3. **A case the code does not handle yields no mutant.** Commit `5b3bdf93` silently read a topology file in which
   a composite names no namespace at all. The next commit `73736c85` added a warning for that case, meaning the
   maintainer considered the silence a defect. The task said nothing about warnings. I substituted `namespaces.go`
   from `73736c85` under the tests of each run. In all 5 Neon runs and in the commit's own tests, one test fails
   with `warnings = 1, want 0`: the test asserted silent reading as required behavior. None of the 4 Opus runs has
   such a test. None of the 9 agents named the silence as a possible defect. The arms with the criterion (G and SG
   for Neon) locked it in just as the arms without the criterion did, and the skill did not help either (C, A, SG
   for Neon).
4. **A test tied to a mock also kills mutants.** Not tested on this task: the package has no collaborators. On T3
   Code, mutations were not part of the task requirement.
5. **Equivalent mutants.** There were no survivors on the changed lines, so this was not tested. Across the
   package, 10–14 of 74 mutants of old code survive.

Answer: the hypothesis is true in a narrow sense. The criterion guarantees that every changed line is checked, and
the skill's case count is not needed for that. However, the criterion does not answer two questions that the skill
answers (or should answer): which cases to check against the specification, and which tests are unnecessary. On
item 3 the skill in its current form did not succeed either, so it is too early to replace §4 with the criterion,
while supplementing §1 is worthwhile. Proposed edit, not tested with runs:
[patches/H5-clean-mutation-run-bounds-neither-side.diff](patches/H5-clean-mutation-run-bounds-neither-side.diff).

```diff
+  unresolved, not as covered. Scope the run to the diff. A run with every mutant killed bounds the tests from neither
+  side. The tool mutates code that exists, so a case the change does not handle yields no mutant, and §4 still compares
+  the cases with the specification: an outcome that only the code gives today, and no task, specification, or contract
+  states, is not asserted as required because the run is clean. A test that kills no mutant the other tests leave alive
+  stays only where §4 or §7 owes its case.
```

Sample: one task, one run per cell. The difference "5 of 5 Neon versus 0 of 4 Opus" is a difference between models,
not between arms; within each model the arms do not differ.

## What turned out to be wrong in the two studies

1. **"In 15 of 60 PRs, tests doubled without any gain."** The number reproduces, but in 14 of those 15 PRs the
   original already caught 4 of 4 defects. There was nothing left to measure a gain against, and the conclusion
   "the extra tests gave nothing" does not follow from these data. It may be true, but it requires a metric
   without a ceiling.
2. **The catch gain was attributed to the skill without a "no skill" arm.** In study 2, rewrites catch 226 of 237
   versus 178 for originals. The comparison was between the PR author's tests and an agent with the skill; there
   was no "agent without skill" arm. In my runs, that arm catches the same as the arm with the skill (45 and 45 of
   47; 59 and 59 of 61). The gain comes from a strong model writing tests while looking at the finished change,
   not from the skill text.
3. **The link between own-module mocks and breakages is in the data, not in the report.** At +14 days, rewrites
   with at least one own-module mock broke from internal changes in 8 of 16 PRs, versus 4 of 32 without such
   mocks. For originals, 5 of 8 versus 6 of 40. The report compares the reviewer's verdict and does not cross-tab
   the counted mocks against breakages.
4. **Four seeded defects per PR do not distinguish test suites.** In my runs, any suite written by an agent catches
   4 of 4 on every task; there is one exception (D3 on M55, Neon without skill). Additional defects seeded blindly
   distinguish suites little better: 0 to 2 misses per run. That metric holds up for comparing "rewrite versus
   original", but not for comparing two variants of a skill.
5. **Checked and confirmed.** Means 4.6 → 16.3 tests and 141 → 433 lines, own-module mocks 75 → 67, arm V verdicts
   (rewrite 118, keep 92, drop 0). Counting tests by full name overstates the number of added tests when an agent
   renames a `describe` block; in my runs that is 6 tests out of 525, so it does not affect the study's
   conclusions.

## Self-check

- **Defect verdicts against raw output.** 12 random "run – defect" pairs were recomputed from Vitest JSON via a
  different path: 12 of 12 matched ([results/selfcheck.txt](results/selfcheck.txt)). The sample landed only on
  caught defects, so all 52 "not caught" verdicts were recomputed separately: in 50, raw output shows all tests
  passed; two verdicts on the M45 reference suite turned out to be load errors rather than misses and are excluded
  from denominators.
- **Test files.** The copy used for scoring matches the files in the run directory byte for byte for every run.
- **Double count.** The first version counted added lines and showed five "new" stubs on M55; reading the diff
  showed that was a moved setup. The count was switched to net.
- **H3.** All removal findings were read in the reports: which test they ask to remove and which to keep; the
  independent reading by a second agent is described above.
- **H5.** The failure reason of each of the six failing tests was read in `go test` output: everywhere
  `warnings = 1, want 0`.
- **Harness glitches.** Once, 7 agents ran instead of 6 (for about 10 seconds; the extra one was canceled and
  restarted). In one run (`r13ae055a`, Opus control repeat on M55), scoring started before the agent finished its
  turn, and the agent saw its tests temporarily replaced by the originals; the copy taken before that was scored.
  The Opus agent on the Go task reported that the first `go` command downloaded a module through the toolchain.
  Records are in [results/cancelled.jsonl](results/cancelled.jsonl).

Limitations common to all results: one run per cell except the control; 3–4 tasks; on T3 Code all tasks are from
one repository; Opus ran with `effort: medium`, Neon with `thought_level: high`.

## What is worth testing in a larger experiment

1. **Suite size with repeats in every cell (H1, H2, text reduction H10).** 12 tasks, of which at least 8 have five
   or more own-service stubs in the control; arms C, A, B, and the shortened skill; 2 runs per cell; both models.
   12 × 4 × 2 × 2 = 192 writer runs. With 13% variance, this distinguishes a 10% effect in lines. Scripted scoring
   only, no defects: about 3 hours of machine lock time.
2. **Test survival on later commits (H2, H8).** 30 PRs, arms C, B, and the H8 edit, one model; each suite is run
   against code 7 and 14 days later, and failure causes are labeled as in study 2. 90 writer runs and 180 test
   runs. This is the only metric from the two studies that did not hit a ceiling and directly measures the harm of
   mocks and of locking in extra behavior.
3. **Mutation criterion on tasks with a known omission (H5).** Find 10 pairs in the history of
   `qubership-authz-agent` and pgjdbc of "a commit and the following commit that handles a missed case". Arms:
   skill, skill plus criterion, skill with the H5 edit, criterion without skill; both models. 10 × 4 × 2 = 80
   runs. Metrics: whether the suite locked in the omission as required behavior (by substituting code from the
   second commit, as done here), whether the agent named the omission, and how many mutants survived before the
   criterion.

## Files

- [hypotheses.md](hypotheses.md): hypotheses before the runs, ranking, later edits.
- [patches/](patches/): one diff per hypothesis against `origin/main`: H1, H2, H3 tested, H5 proposed.
- [prompts/](prompts/): prompts for writers, reviewers, the defect-seeding agent, and the review reader.
- [scripts/](scripts/): run setup, scoring, analysis. `analyze.py` prints all paired comparisons.
- `results/runs.jsonl`: all runs; `results/launches.jsonl`: model and task ID of each agent.
- `results/t3_runs.csv`, `results/go_runs.csv`, `results/review_runs.csv`, `results/review_judge.csv`: one row
  per run.
- `results/raw/<id>/`: test files, diffs, agent report, JSON of each run; `results/go/`, `results/go_probe/`,
  `results/t3/`, `results/t3x/`: per-run evaluations.
- `results/seed_raw/`: prompts and responses of the agent that seeded additional defects;
  `results/review_judge_raw/`: review reports under random names as seen by the reader.
- Working directories of the runs were in `/home/t3/tmp/fable-hyp` and have been deleted; the `run_dir` field in
  `results/runs.jsonl` points to them and remains only as a record. The clone of the skills repository and per-arm
  copies of the skills are in `work/`.
