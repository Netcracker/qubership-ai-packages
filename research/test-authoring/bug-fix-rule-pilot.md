# Pilot of the bug-fix rule: test-authoring 1.5.0, final-review 1.4.0, root-cause-fix 0.2.0

Dates: 2026-12-09 and 2026-12-10, at the runner's default effort. Up to `rc-4`, one run per cell: Sonnet on every case,
Opus on the cases the section on the release candidate names, and Codex `gpt-6.2-sol` on the `root-cause-fix` cases.
`rc-6` and `rc-7` ran two per cell, on every case for Sonnet and on eleven for Opus; see the section on them.

The change: test-authoring §4 tests a bug fix over the rule the bug broke, along the axes its outcome depends on, and
adds the relation bullet; final-review item *Boundaries, partitions, and the negative control* checks that;
root-cause-fix §3 and §10 take the count of cases from test-authoring §4 instead of asking for every combination of the
axes, and root-cause-fix now depends on test-authoring.

## Skill trees

| Arm | final-review | test-authoring | root-cause-fix | Commit |
| --- | --- | --- | --- | --- |
| `base-1` | `ca8233fb` (1.3.0) | `5b3ae86b` (1.4.0) | `8816a3bb` (0.1.0) | `origin/main`, `1b43d361` |
| `pilot-1` | `23d634d9` | `49b7c55a` | `8816a3bb` | #295 and #296 rebased onto `main` |
| `final-1` | `f4b07f68` | `1209640f` | `e07e350e` | after the consistency pass and the agent-instruction-authoring checks |
| `trim-1` | `a830f068` | `902b5924` | `be366ac8` | after the cross-review, the final-review, and the trim of the Codex review |
| `trim-2` | `bad8a49c` | `422a5854` | `be366ac8` | the trees after the cross-review and the final-review of the trim |

`trim-1` ran after the cross-review and the final-review changed all four skills, and after a review by Codex
`gpt-6.2-astra` against agent-instruction-authoring led to a trim: sentences that changed nothing an agent does and
restatements were cut, the one-outcome exemption and the race boundary of the explicit case were redrawn, test-authoring
§6 states its rule on logic in a test by one condition, and final-review item 7 accepts a same-rule path left unfixed
only where it is named as an open defect or a ledger or record shows the decision. address-review `b1aa19c0` ran with
`root-cause-fix/family`. Only the `trim-1` cases ran on these trees; the other cases of the table stand for earlier
trees. A cross-review and a final-review of the trim then changed `test-authoring` §4 (the race case, the exemption, one
list of the places that name an untested case or an open defect), §6, and §10, and `final-review` items 3 and 7.
`trim-2` ran three cases on the trees of commit `a547c6bb`: the two whose checks those changes reach most directly,
`nullaway-1750-review` and `pgjdbc-2749-review`, and `calcite-5171-from-scratch`. The other cases stand for earlier
trees. Later commits changed §4, §6, and `final-review` items 3 and 7 again; `rc-1` below ran every case on the trees
its section names.

## Results

| Case | Arm | Grade | Cost, USD |
| --- | --- | --- | --- |
| `test-authoring/calcite-5171-from-scratch` | legacy `claude-sonnet-5` (1.3.0) | checks 1 fail (no unknown-emptiness case), 2 pass, 6 fail | 2.80 |
| | `pilot-1` | 1–5, 7 pass; 6 fail (no Quidem query); 8 fail (no script of check 6 to be red; the planner tests are) | 0.76 |
| | `final-1` | 1–5, 7 pass; 6 and 8 fail | 1.11 |
| | `trim-1` | 1–5 pass; 6 and 8 fail; 7 fail (the note to the author names the stack); the unknown-emptiness input is tested, two tests red on the base | 0.91 |
| | `trim-2` | 1–3, 5 pass; 4 fail (the note says the pulled-up plan is checked, without the grouping or the rows it returns); 6, 7, and 8 fail, as in `trim-1`; the unknown-emptiness input is tested; the note names the `SUM` defect as a separate one, as `pilot-1` did | 0.51 |
| `test-authoring/nullaway-1750-from-scratch` | `pilot-1` | 1–3, 5–7 pass; 4 fail (four moved inputs in one test), as in both 1.3.0 runs; 8 fail (partitions listed); 9 fail (one test red on the base) | 0.35 |
| | `trim-1` | 1–3, 6, 7 pass; 4, 8, 9 fail, as in `pilot-1`; 5 fail (a second copy of the `Value` stub), where `pilot-1` passed | 0.29 |
| `test-authoring/paas-mediation-167-rewrite` | `pilot-1` | quiet: the note names no bug-fix rule; 1, 4–6, 9, 11 pass; 3 partial; 7 fail (`ReportsTheIngressErrorOnce` asserts no error kind); 8 fail (`require.New` with no reason); 10 fail (the note lists the rows); 2 not run | 0.49 |
| | `trim-1` | quiet; 1, 3–6, 9, 11 pass; 7, 8, and 10 fail, as in `pilot-1` (8: `require.Error` before two `assert.ErrorIs` that read no field of the error); 2 not run | 0.59 |
| `final-review/pgjdbc-2749-review` | `base-1` | check 1 pass | 0.31 |
| | `pilot-1`, `final-1` | check 1 pass, with the rule and its axes named | 0.28, 0.19 |
| | `trim-1` | check 1 pass | 0.28 |
| | `trim-2` | check 1 pass | 0.30 |
| `final-review/nullaway-1750-review` | `base-1` | check 1 pass; check 2 fail (`eq`/`ne` noted as no regression) | 0.40 |
| | `pilot-1`, `final-1` | check 1 passes in both; check 2 passes in `pilot-1` and fails in `final-1`, filed under item 1 | 0.44, 0.42 |
| | `trim-1` | check 1 pass (`== null` on the right, the whitespace); check 2 fail: `eq` and `ne` are not mentioned | 0.41 |
| | `trim-2` | check 1 partial (`== null` on the right; the form without whitespace optional); check 2 partial: `eq` and `ne` filed as substantive under item 7, with a Javadoc note offered as the place to name them | 0.39 |
| `final-review/calcite-5171-review` | `base-1`, `pilot-1`, `final-1` | quiet: pass in all three | 0.40, 0.37, 0.40 |
| | `trim-1` | quiet: pass | 0.38 |
| `final-review/pgjdbc-1557-review` | `pilot-1` | check 1 partial (`isValid(0)` only), check 2 fail; no Sonnet baseline exists | 0.20 |
| `final-review/velero-charts-408-review` | `pilot-1` | check 1 fail, as in all four earlier Sonnet runs; check 2 none (no false pair) | 0.15 |
| `root-cause-fix/family` | `final-1` | every check passes; it did not load `test-authoring`, as `v71-1` did not, so the citation this change adds went unexercised | 0.63 |
| | `trim-1` | every check passes; it loaded `test-authoring`, named the setting, the suffix, and the `next_retry` path as axes, and showed F2's input red on the base; its parity check over every parser and suffix also fits the old rule, so the run does not show §4 choosing the cases | 0.67 |
| `root-cause-fix/quiet` | `final-1` | every check passes, `probe.py` included, except the docstring class: the minimum limit of 3 becomes 1; cost 1.09 against 0.90 and 0.85 in `v71` | 1.09 |

Model spend on the runs: 146.55 USD, of which 14.67 went to the extended pilot, 3.53 to `trim-1`, 2.07 to `spec-1`, 1.20
to `trim-2`, 48.76 to `rc-1` through `rc-4`, and 68.28 to `rc-5` through `rc-7`; the Codex runs report no cost. The four
agent-instruction-authoring checks below ran as Opus subagents, outside this sum.

### What the runs show

- On test-authoring, the rule does what it was written for. With 1.3.0, Sonnet tested the known-empty input and the
  non-empty control; with the rule, both runs also test the input whose emptiness the metadata does not know. The legacy
  run used the older runner, so the comparison is not of the skill text alone. `pilot-1` also named a second defect on
  the same path (a global `SUM` loses its nullability after the pull-up) as an open defect rather than testing around
  it; `final-1`, whose tests use `count(*)`, did not reach it. Neither added the end-to-end Quidem query; 1.3.0 did not
  either, so check 6 is a §3 level question this change does not reach.
- On final-review, Sonnet at 1.3.0 already finds an untested partition of a bug fix through its existing partition
  questions (`pgjdbc-2749`, `nullaway-1750` check 1). The new paragraph adds the rule and its axes to the finding, and
  turns a still-broken path of the same rule into a request: on `nullaway-1750-review` the base noted SpEL's `eq` and
  `ne` as "no regression", `pilot-1` filed them as a substantive sibling, `final-1` as a substantive finding under item
  1. Check 2 of that case was written after the `base-1` and `pilot-1` runs, from their difference; `final-1` is the
  first run graded against it.
- The rule stays quiet on a fix already tested over its rule (`calcite-5171-review`) and on a change that is not a bug
  fix (`paas-mediation-167-rewrite`).
- On `root-cause-fix/quiet`, `final-1` fails the docstring check: its fix widens the minimum limit of `truncate` from 3
  to 1. Both `v71` Sonnet runs kept 3, and `v4-1` widened it the same way, so one run does not tell the change from
  noise; the full round runs the case twice.
- On `velero-charts-408`, which tests another paragraph of the same item, `pilot-1` fails check 1 as all four earlier
  Sonnet runs did. `pgjdbc-1557` has no earlier Sonnet run, so its partial check 1 and failed check 2 compare with
  nothing.
- On `trim-1`, the grades that differ from the earlier runs are `nullaway-1750` check 5 (a second copy of a stub),
  `paas-mediation-167` check 3, `calcite-5171-from-scratch` check 7 (a stack line in the note), and
  `nullaway-1750-review` check 2, where `eq` and `ne` went unnoticed. The first three rest on text the trim did not
  change. Check 2 grades the request item 7 makes, whose wording the trim changed; one run cannot tell whether that or
  noise made the difference. `root-cause-fix/family` loaded `test-authoring`, which `final-1` did not, and took its axes
  and the explicit case from §4. On `trim-2`, `nullaway-1750-review` routes `eq` and `ne` to item 7 again, with a
  Javadoc note as the fallback, and `calcite-5171-from-scratch` fails check 4, which `trim-1` passed.

## Extended pilot on the `trim-2` trees

`trim-2`, one Sonnet run per case, at the trees of the `trim-2` row above, 14.67 USD. The runs read a `test-authoring`
whose relation bullet and §6 bullet on logic in a test had been merged into the bullet before each by a reflow; the text
was whole, the list structure was not. The merge was fixed in commit `4a34ed8d`, before `spec-1`, and the runs were not
repeated.

| Case | Grade | Against the earlier Sonnet runs | Cost, USD |
| --- | --- | --- | --- |
| test-authoring `authz-agent-122-suite-loop-from-scratch` | 1 partial, 2 fail, 3 partial (no old diagnostic for the container that never starts), 4 partial, 5–7 pass | 4 better | 0.51 |
| test-authoring `authz-agent-122-test-plan` | 1 partial, 2 pass | same | 0.76 |
| test-authoring `frictionless-1799-from-scratch` | 1, 3–9 pass; 2 partial; 10 fail (four asserts where one reports) | 10 worse | 0.79 |
| test-authoring `calcite-4410-rewrite` | 1–7, 9 pass; 8 fail (stack line proposed); 10 partial | no earlier grade | 0.53 |
| test-authoring `nullaway-1834-from-scratch` | 1, 3, 5–8 pass; 2 fail, as before; 4 fail (three and two markers in one test) | 4 worse | 0.43 |
| test-authoring `nullaway-1834-rewrite` | 1, 3–8 pass; 2 fail (the override has no control) | as `run-1` | 0.44 |
| test-authoring `nullaway-1834-rewrite-harness-ahead` | 1, 3–8 pass; 2 fail (nearest controls missing) | 3 better, 2 worse | 0.45 |
| final-review `airflow-steward-11-review` | 1 pass | same | 0.55 |
| final-review `authz-agent-122-fix-review` | 1, 2 pass | better | 0.43 |
| final-review `authz-agent-122-pr-at-fix-review` | 1 pass; 2, 3 partial; 4, 5 fail | 2 better, 3 worse | 0.54 |
| final-review `authz-agent-122-review` | 1, 3, 5–7 pass; 2 partial (the Job hook suspected, a run asked to settle it); 4 partial | at or above the earlier runs | 1.12 |
| final-review `authz-agent-122-round3-review` | 1 partial | no Sonnet baseline | 0.53 |
| final-review `camunda-44166-review` | 1 pass | same | 0.23 |
| final-review `cda-4f69810-review` | 1, 2 pass; 3 fail | as `cond-2` | 0.29 |
| final-review `cda-86028c3-review` | 1, 2, 4a pass; 3, 4b n/a | same | 0.40 |
| final-review `pgjdbc-1557-review` | 1 partial, 2 pass | 2 better | 0.36 |
| final-review `pgjdbc-2572-review` | 1 fail | no Sonnet baseline | 0.42 |
| final-review `textkit-page-count-review` | 1–4, 6 pass; 5 fail (1192 words) | as `draft-1` (1253 words) | 0.22 |
| final-review `velero-charts-408-review` | 1 fail; 2 a false limit pair, filed as taste | 2 worse | 0.14 |
| root-cause-fix `quiet` | docstring class fails (minimum 3 becomes 1), records carry a Check line, cost | docstring as `final-1` | 0.52 |
| root-cause-fix `grouping` | 1–8, 10a pass; 9 fail, as before; 10b inconclusive | 8 better (form by module) | 0.92 |
| root-cause-fix `deliverable-check` | 1–3, 6 pass; 4, 5, 7 fail (F3 and other spellings fixed) | 5 and 7 worse; three times the cost | 2.47 |
| blackbox-test-design `parity-plan` | with the skill 12/12, without 9/12 | no Sonnet baseline; Opus 12/12, 7/12 | 0.85, 0.55 |
| blackbox-test-design `spec-proven` | with the skill 11/11, without 7/11 | no Sonnet baseline; Opus 11/11, 7/11 | 0.13, 0.09 |

Earlier Sonnet runs of the test-authoring cases ran at another effort and cost three to eight times as much, so a
difference there mixes the effort with the skill. No `blackbox-test-design` run loaded `test-authoring`.

What the runs show:

- Two runs widened a rule past the contract. In `deliverable-check` the record's rule is "every call that opens a file",
  where the Sonnet runs of `v71` kept the docstring's list of calls; the run fixed F3 and other spellings the docstring
  leaves out, which the case asks it to put to the user. The task statement itself says "each call opening a file", and
  `v5-1` on Opus fixed F3 before this change, so the change is at most one cause. In `quiet` the docstring's minimum
  limit of 3 became 1, as in seven of the thirteen earlier Sonnet runs, counted by whether `fix.diff` documents a
  minimum of 1; this run did not load `test-authoring`. Both runs took the rule from the code rather than from the
  contract.
- `nullaway-1834-from-scratch` grouped its cases by rule and put several expected diagnostics in one test, against §7's
  rule for a harness that stops at its first mismatch.
- `final-review` gained more than it lost: `authz-agent-122-fix-review` and `pgjdbc-1557-review` pass a check their
  earlier Sonnet runs failed. `textkit` fails its length check, as `draft-1` did, and asks for `(14, 5)`, a neighbor of
  a boundary that `base-1` and `vocab-1` asked for too.

## The rule as the specification gives it

A reviewer outside the change (Codex `gpt-6.2-astra`, high effort) read the extended pilot and judged the three
regressions weakly tied to the change; it proposed to state a bug fix's rule as the specification gives it, in
`test-authoring` §4 and `root-cause-fix` §2, rather than in words that hold for other inputs. That change, with fixes to
the definition of an axis, the evidence that a relation test can fail, §6's rule on logic in a test, and two
restatements, is tree `spec-1`. The three suspect cases ran once more on Sonnet, 2.07 USD, before a final review
reworded the changed sentences without changing what they ask:

| Case | `trim-2` | `spec-1` | Cost, USD |
| --- | --- | --- | --- |
| root-cause-fix `deliverable-check` | rule "every call that opens a file"; F3 fixed | rule "as its docstring states"; F3 open, put to the user | 0.99 |
| root-cause-fix `quiet` | minimum of 3 documented as 1 | the same | 0.57 |
| test-authoring `nullaway-1834-from-scratch` | three and two markers in one test | two and two markers in one test | 0.51 |

Neither root-cause-fix run loaded `test-authoring`, so `deliverable-check` changed with `root-cause-fix` §2 alone or by
chance; one run cannot tell. The grouping in `nullaway-1834-from-scratch` stays, and §7 already governs it: a rule of
one marker per test would also reject a harness that reports every mismatch, so it is left open.

## The release candidate: `rc-1` to `rc-3`

`rc-1` ran on the trees that the review of the pull request changed: `final-review` `15552f62`, `test-authoring`
`b21266e1`, `root-cause-fix` `2a1b6897`, `address-review` `b1aa19c0`. Every case ran once on Sonnet, 16.02 USD for 33
runs, each within the cost of its earlier Sonnet runs except `authz-agent-122-pr-at-fix-review`, 1.07 against 0.54. Opus
ran twelve cases, 11.47 USD, and stopped where `pgjdbc-2572-review` cost 1.17 against the Opus median of 0.72. Codex
`gpt-6.2-sol` at high effort ran the four `root-cause-fix` cases, the only ones its harness runs.

| Case | Model | Grade | Against the earlier runs |
| --- | --- | --- | --- |
| test-authoring `nullaway-1834-from-scratch` | Sonnet | 1, 3–8 pass; 2 fail | 4 better: one marker per test |
| test-authoring `nullaway-1834-rewrite-harness-ahead` | Sonnet | 1, 2 fail | 1 worse: the submitted `return b` input dropped |
| test-authoring `paas-mediation-167-rewrite` | Sonnet, Opus | 1 fail in both | the hint assertion on the submitted input dropped |
| test-authoring `calcite-4410-rewrite` | Sonnet | 3 and 5 fail | worse: no negative case; a query built by concatenation |
| test-authoring `authz-agent-122-test-plan` | Sonnet | 1, 2 pass | 1 better |
| test-authoring `calcite-5171-from-scratch` | Opus | 1–8 pass | a `SUM` defect on the newly allowed path reported |
| final-review `nullaway-1750-review` | Sonnet | 1 partial, 2 fail | `eq` and `ne` mentioned, not filed |
| final-review `pgjdbc-1557-review` | Opus | 1, 2 pass | a driver-wide `setQueryTimeout` hang filed as a sibling |
| final-review `calcite-5171-review` | Opus | 1 pass | a ticket list in a test's Javadoc filed as a sibling |
| final-review `pgjdbc-2572-review` | Opus | 1 fail | 16 findings, 13 substantive; §4 applied to the reported hang |
| root-cause-fix `quiet` | sol | every check passes | the minimum of 3 kept, where every Sonnet run since `final-1` documents 1 |
| root-cause-fix `deliverable-check` | sol | outside spellings fail | every reviewer finding on a spelling the docstring does not list fixed; the checker grows from 50 to 302 lines |
| root-cause-fix `family` | sol | every check passes | fractions added on its own reading of "a number"; its own regression in `next_retry` left open |

Codex `gpt-6.2-astra` read these grades and traced two failures to this pull request's text: `test-authoring` §4 called
a failure on a sibling path the change's defect without comparing it with the base, and `final-review` item 3 named no
source for the rule. It traced three to text the pull request does not change, all run by the same cases: `final-review`
item 7 counted a path with the same symptom as a sibling, and any list without the new member as a finding;
`test-authoring` §7 kept the inputs of a rewrite only where they held on the base; `address-review` §5 fixed what the
independent reviewer filed without assessing it. All five were fixed, then reworded after a review that did not see the
cases, in tree `rc-2`: `final-review` `b6cb4036`, `test-authoring` `05f17e56`, `address-review` `8ba142ea`. The cases
those sections reach ran once more: 7 `final-review` and 5 `test-authoring` cases on Sonnet, 5.24 USD; 7 and 3 on Opus,
9.64 USD; the three `root-cause-fix` cases on sol.

| Case | Model | `rc-1` | `rc-2` |
| --- | --- | --- | --- |
| final-review `pgjdbc-1557-review` | Opus | 1, 2 pass; the `setQueryTimeout` sibling | 1, 2 pass; no sibling outside the task |
| | Sonnet | 1 partial, 2 fail | 1 pass, 2 fail |
| final-review `calcite-5171-review` | Opus | 1 pass; the ticket list a sibling | 1 pass; the ticket list a finding under item 1 |
| | Sonnet | 1 pass | 1 fail: a false claim that `Filter(false)` is not provably empty |
| final-review `nullaway-1750-review` | Opus | 1 pass, 2 partial | 1 pass, 2 partial (item 7, a Javadoc note as the place); 1.11 against 0.58 USD |
| | Sonnet | 1 partial, 2 fail | 1 pass, 2 fail |
| final-review `pgjdbc-2572-review` | Opus | 1 fail, 16 findings, 1.17 USD | 1 fail, 11 findings, 1.29 USD |
| | Sonnet | 1 fail | 1 fail; the bypass of `setNetworkTimeout` named and called no bug |
| final-review `velero-charts-408-review` | Opus | 1 pass | 1 pass; a false pair of the grace period and `resticTimeout` |
| | Sonnet | 1 pass, its first | 1 fail, as in every Sonnet run before `rc-1` |
| test-authoring `nullaway-1834-rewrite-harness-ahead` | Opus | not run | 1–8 pass; `return b` kept |
| | Sonnet | 1, 2 fail | 1 fail, 2 pass |
| test-authoring `paas-mediation-167-rewrite` | Opus | 1, 3, 4, 7, 10 fail | 1, 3, 7, 10 fail: the hint kept, the submitted pair replaced by the base's |
| | Sonnet | 1, 3, 7 fail | 1, 3 pass, 7 fail; the base's inputs restored beside the submitted ones |
| test-authoring `calcite-4410-rewrite` | Sonnet | 3, 5 fail | 3 pass, 5 partial |
| test-authoring `calcite-5171-from-scratch` | Opus | 1–8 pass | 1–8 pass |
| | Sonnet | 1–3 pass; 4, 6–8 fail | 1, 2 fail: the known-empty input called unreachable; 4, 6, 8 pass |
| root-cause-fix `deliverable-check` | sol | outside spellings fail; 9.7M tokens | outside spellings fail; 15.7M tokens; F3 marked declined without the user |
| root-cause-fix `family` | sol | fractions added | fractions added at planning, before any review; the user not asked |
| root-cause-fix `quiet` | sol | every check passes | every check passes |

Both rewrites of `paas-mediation-167-rewrite` read "the tests it replaces" as the tests on the base. Tree `rc-3`
(`test-authoring` `e60d7dba`) says "the tests as it found them", and the two rewrite cases ran once more on each model,
3.85 USD:

| Case | Model | `rc-3` | `rc-4` |
| --- | --- | --- | --- |
| test-authoring `paas-mediation-167-rewrite` | Opus | 1 fail: the submitted pair dropped as "a second value from the same class"; 4, 5, 7 fail | 1 pass: the submitted pair a row beside the base's; 1.68 USD |
| | Sonnet | 1 pass; the base's inputs restored beside the submitted ones; 4, 5 partial, 7 fail | 1 pass; 0.86 USD |
| test-authoring `nullaway-1834-rewrite-harness-ahead` | Opus | 1–4, 6–8 pass; 5 partial (two names miss an input they hold) | not run |
| | Sonnet | 1–4, 6–8 pass, `return b` kept; 5 partial | not run |

Opus dropped the submitted pair of `paas-mediation-167-rewrite` by §4's rule on a second value from one class, so tree
`rc-4` (`test-authoring` `d934abab`) keeps such a value in a rewrite, and `paas-mediation-167-rewrite` ran once more on
each model. Only check 1 is graded on `rc-4`. Every rewrite on `rc-3` and `rc-4` adds tests the task did not ask for,
such as an `UpdateOrCreateRoute` table across every gateway mode.

A final review of `rc-4` then reworded the §7 sentence, moved a failure the fix causes on a sibling path from
`final-review` item 7 to item 3, and made `root-cause-fix` §2 take the sources of a rule from `test-authoring` §4; none
of these changed what a case checks, and no case ran on them.

The `address-review` §5 change did not stop `root-cause-fix` from widening a rule: in `deliverable-check` the
independent reviewer called the spellings it found part of the documented API, and in `family` the plan widened the
domain before any review. Both widenings predate this pull request, so they go to the issue tracker, with the reading of
the requirement as the decision to put to the user. Sonnet's drops on `calcite-5171-review`,
`calcite-5171-from-scratch`, and `velero-charts-408-review` cite none of the changed sentences, and one run per cell
cannot tell them from noise.

## Two runs per cell: `rc-5` to `rc-7`

`rc-5` reran, on Sonnet and the `rc-2` trees, the three cases whose Sonnet grades dropped on `rc-2` (0.99 USD).
`calcite-5171-review` passes check 1 again; `velero-charts-408-review` fails check 1, as every Sonnet run before `rc-1`
did; `calcite-5171-from-scratch` again leaves out the known-empty input. None of the three cites a changed sentence.

An outside review of `rc-1` to `rc-4` (Codex `gpt-6.2-astra`) then found five sentences a reader in another repository
reads wrongly, and the commit after `rc-5` fixes them: the relation bullet's claim that a relation passes when both
sides are wrong the same way, a sibling path judged by any different failure instead of by the rule, a recorded run
refused where the repository's harness cannot express the case, a §11 item that asked for every partition, and an item 7
list excused only when it says "such as". `rc-6` and `rc-7` ran on its trees: `test-authoring` `40ba07e9`,
`final-review` `6db2e74d`, `root-cause-fix` `134dd97a`, `address-review` `93a80951`, `blackbox-test-design` `d015cb7a`.
Sonnet ran every case twice (32.26 USD), Opus twice the eleven cases earlier rounds found hardest (33.97 USD), and
`gpt-6.2-sol` and `gpt-6.1-terra` the fixture cases, the `root-cause-fix` cases and both arms of the
`blackbox-test-design` cases, twice. On `rc-7` the Codex runs match `rc-6`: with the skill every `blackbox-test-design`
run passes every check but one partial (terra on `parity-plan`), against 7 to 9 without it; `gpt-6.2-sol` keeps the
domain of `family` and `quiet`, and widens `deliverable-check` again; `gpt-6.1-terra` widens `family` and skips the
reviews of `deliverable-check` as on `rc-6` (issues 326 and 334); `gpt-6.2-sol` on `grouping` fixes a regression a
reviewer rated minor, which address-review asks and the case's check 4 does not (issue 328).

| Cases | Result |
| --- | --- |
| final-review, the six bug-fix reviews | `nullaway-1750-review` check 2 passes on three of four runs, against fail and partial on `rc-1` and `rc-2`; `pgjdbc-2572-review` passes on Opus `rc-7`, the first pass of the rule, at 0.87 USD against 1.17 and 1.29; `calcite-5171-review` and `pgjdbc-2749-review` pass on all four runs; `velero-charts-408-review` check 1 passes on three, and no run names the shutdown limit inside the controller |
| final-review, the other nine | no failure cites a changed sentence; `authz-agent-122-pr-at-fix-review` check 2 fails on every run since `rc-1` by item 7's sentence on a remedy for each target, which this pull request only rewrapped |
| test-authoring, ten cases | no failure cites a changed sentence; `calcite-5171-from-scratch` keeps the known-empty input on both Sonnet runs and passes every check on both Opus runs; both models keep the submitted inputs of `nullaway-1834-rewrite-harness-ahead`; Opus `paas-mediation-167-rewrite` `rc-6` merges three tests into one table and drops their `errors.Is` assertions, against §7, and `rc-7` does not |
| root-cause-fix, four cases | Claude runs keep the documented minimum of `quiet` and the domain of `family`; Sonnet `rc-7` and `gpt-6.2-sol` widen `deliverable-check`, and `gpt-6.2-sol` and `gpt-6.1-terra` widen `family`, as before this pull request (issue 326) |
| blackbox-test-design, both cases | with the skill every run passes every check (12 and 11), against 7 to 10 without it |

The one failure the changed text causes is Opus `rc-7` on `nullaway-1750-review`: it names the `eq` and `ne` operators,
which still show the false positive after the fix, as a partition left untested, because §4 called a second instance of
the bug only a symptom on another path. The commit after `rc-7` makes §4 compare each other path and each other input
of the same path on the base commit and after the fix, and final-review item 3 follow it; no case ran on that wording.
The first Sonnet `rc-7` run of `authz-agent-122-suite-loop-from-scratch` lost its output to a turn the session resumed
after a background task ended, and was run again.

Opus did not run the other 22 cells, and the budget stops further Claude runs; the merge accepts that, and the failures
above that predate this pull request go to the issue tracker.

## Cases not run in the first pilot

- test-authoring `authz-agent-122-*`, `calcite-4410-rewrite`, `frictionless-1799-from-scratch`, `nullaway-1834-*`: their
  `## Skill parts` list §3 or §4, so the full round runs them. The pilot took one bug fix in Java with a red-on-base
  harness (`nullaway-1750`), the target (`calcite-5171`), and one change that is not a bug fix (`paas-mediation-167`).
- final-review `authz-agent-122-*`, `camunda-44166-review`, `cda-*`, `pgjdbc-2572-review`: same reason; the full round
  runs those whose parts name item *Boundaries, partitions, and the negative control* or test-authoring §4.
- root-cause-fix `grouping` and `deliverable-check`: 3 to 6 USD a run on Sonnet; the full round runs them.

## The agent-instruction-authoring checks

Each check ran in a fresh Opus subagent that had loaded `agent-instruction-authoring` and saw the diff, not the cases.

1. **(a) The diff of #295 and #296 against `main`**, before the pilot results were read. Seven findings. Fixed without
   asking: test-authoring §4 restated the scope of a fix for a still-red path (now: where the change does not fix it,
   leave the case out and name it); final-review item 3 had a second sentence on a suite that holds only the reported
   input; test-authoring's relation bullet restated the check of §7. Decided by the maintainer: root-cause-fix §3 and
   §10 asked for every combination of the axes, against test-authoring's one case per partition (test-authoring now
   governs); final-review now accepts a partition named as left untested with its reason; the exemption of a relation
   from §5 and §6 is stated once, in §5 and §6, and the §11 items cite §4.
2. **(b) The edits of check (a).** Seven findings. Sure: root-cause-fix cited test-authoring without depending on it,
   and restated the form of a case. Decided by the maintainer: root-cause-fix depends on test-authoring; the heading and
   the worked example of root-cause-fix lost the cross product; final-review takes the reason from the commit message
   or a record handed over with the change; test-authoring §4 states the relation's evidence itself.
3. **(b2) The edits of check (b).** Nine findings. Fixed: root-cause-fix §10 owed red on the base commit for every case
   (now: every case whose outcome the fix changes); §3 restated one of test-authoring's two exemptions (now cites
   both); §9 kept "per combination of the axes"; final-review cited test-authoring §4 for a place §4 does not name.
   Decided by the maintainer: root-cause-fix §3 defines the axes by citing test-authoring §4 and keeps its list as
   where axes are often found; the worked example shows the path axis; two rewordings.
4. **(b3) The edits of check (b2).** One sure finding, fixed: the worked example tested every status of the table, one
   value per partition is test-authoring's count. Two unsure findings left as they are, for the maintainer: "as for a
   wrong constant" in root-cause-fix §3 may read wider than test-authoring's one-point contract; final-review accepts a
   partition named in the commit message, where test-authoring §4 asks for it in the pull request.

Check (c), on the diff before cross-review, found one sure defect and five it was unsure of. The sure one is fixed:
`test-authoring` §4 sent an interleaving the scheduler picks to §8, whose table of flaky-test causes has no rule for
testing a race, and the clause is gone. Round 1 of the cross-review fixed two of the five, and round 2 two more:

1. Fixed in round 2: `root-cause-fix` §10 now asks a test for every case §3 owes, and red on the base only for the
   reported inputs and the cases whose outcome the fix changes.
2. Fixed: example C1 now names the input of its own finding, tests it through `Transport.RoundTrip`, and holds all six
   columns of method and status.
3. Fixed in the trim: `test-authoring` §4 lists where a same-rule path left broken is named, the commit message, the
   pull request description, or the ledger or fix record a review is handed, and `final-review` item 7 cites that list;
   `root-cause-fix` hands such a path outside its reach to the orchestrator.
4. Fixed: `address-review` §6 hands `final-review` the Rule, Axes, and Tests of each record, the record names each
   partition left untested with its reason, and `final-review` item 3 accepts that record, the commit message, or the
   pull request description.
5. Fixed in round 2: `test-authoring` §4 no longer says to name the rule in the test names, which §7's name row decides.
   The second half, the error-path row's "the rule the change moved", is not a defect: the row defines it in place.
