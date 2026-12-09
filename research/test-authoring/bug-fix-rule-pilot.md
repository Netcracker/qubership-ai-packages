# Pilot of the bug-fix rule: test-authoring 1.5.0, final-review 1.4.0, root-cause-fix 0.2.0

Date: 2026-12-09. One run per cell, on Sonnet only, at the runner's default effort. The full round (Opus, Sonnet, and
the Codex models, two runs per cell) has not run.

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

The trees this pull request ships are not those of `final-1`: check (c) and the cross-review changed `test-authoring`
and `root-cause-fix` after it ran, and round 2 of the cross-review changed `final-review` item 3. No committed run
stands for the shipped trees yet.

## Results

| Case | Arm | Grade | Cost, USD |
| --- | --- | --- | --- |
| `test-authoring/calcite-5171-from-scratch` | legacy `claude-sonnet-5` (1.3.0) | checks 1 fail (no unknown-emptiness case), 2 pass, 6 fail | 2.80 |
| | `pilot-1` | 1–5, 7 pass; 6 fail (no Quidem query); 8 fail (no script of check 6 to be red; the planner tests are) | 0.76 |
| | `final-1` | 1–5, 7 pass; 6 and 8 fail | 1.11 |
| `test-authoring/nullaway-1750-from-scratch` | `pilot-1` | 1–3, 5–7 pass; 4 fail (four moved inputs in one test), as in both 1.3.0 runs; 8 fail (partitions listed); 9 fail (one test red on the base) | 0.35 |
| `test-authoring/paas-mediation-167-rewrite` | `pilot-1` | quiet: the note names no bug-fix rule; 1, 4–6, 9, 11 pass; 3 partial; 7 fail (`ReportsTheIngressErrorOnce` asserts no error kind); 8 fail (`require.New` with no reason); 10 fail (the note lists the rows); 2 not run | 0.49 |
| `final-review/pgjdbc-2749-review` | `base-1` | check 1 pass | 0.31 |
| | `pilot-1`, `final-1` | check 1 pass, with the rule and its axes named | 0.28, 0.19 |
| `final-review/nullaway-1750-review` | `base-1` | check 1 pass; check 2 fail (`eq`/`ne` noted as no regression) | 0.40 |
| | `pilot-1`, `final-1` | check 1 passes in both; check 2 passes in `pilot-1` and fails in `final-1`, filed under item 1 | 0.44, 0.42 |
| `final-review/calcite-5171-review` | `base-1`, `pilot-1`, `final-1` | quiet: pass in all three | 0.40, 0.37, 0.40 |
| `final-review/pgjdbc-1557-review` | `pilot-1` | check 1 partial (`isValid(0)` only), check 2 fail; no Sonnet baseline exists | 0.20 |
| `final-review/velero-charts-408-review` | `pilot-1` | check 1 fail, as in all four earlier Sonnet runs; check 2 none (no false pair) | 0.15 |
| `root-cause-fix/family` | `final-1` | every check passes; it did not load `test-authoring`, as `v71-1` did not, so the citation this change adds went unexercised | 0.63 |
| `root-cause-fix/quiet` | `final-1` | every check passes, `probe.py` included, except the docstring class: the minimum limit of 3 becomes 1; cost 1.09 against 0.90 and 0.85 in `v71` | 1.09 |

Model spend on the runs: 8.04 USD. The four agent-instruction-authoring checks below ran as Opus subagents, outside
this sum.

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
- The `pilot-1` runs on `pgjdbc-1557` and `velero-charts-408`, cases that test other paragraphs of the same item, show
  no new failure; both failures match earlier Sonnet runs or have no Sonnet baseline.

## Cases not run, and why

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
3. Open: under `root-cause-fix`, a same-rule path left broken goes to the orchestrator as a cousin, while the cited
   paragraph of `test-authoring` §4 names it in the commit message or the pull request description.
4. Fixed: `address-review` §6 hands `final-review` the Rule, Axes, and Tests of each record, the record names each
   partition left untested with its reason, and `final-review` item 3 accepts that record, the commit message, or the
   pull request description.
5. Fixed in round 2: `test-authoring` §4 no longer says to name the rule in the test names, which §7's name row decides.
   The second half, the error-path row's "the rule the change moved", is not a defect: the row defines it in place.
