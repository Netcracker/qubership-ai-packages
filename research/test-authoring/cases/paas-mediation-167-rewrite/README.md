# Case: rewrite the route error tests of paas-mediation-client#167

A regression case for `test-authoring`. The input is [Netcracker/qubership-core-lib-go-paas-mediation-client#167][pr]
as the reviewer saw it, commit `67c0e6a0`, applied to its parent `d0f4cbbd`. The pull request is open, has one commit,
and changes only `service/internal/kubernetes/route_test.go`. It replaces tests that called the unexported
`dualModeRouteError` and matched substrings of the message with tests that go through `CreateRoute` and `DeleteRoute`
over the fake clientsets of `client-go` and `gateway-api`, and assert `errors.Is` on the injected API error and the
reason `paasErrors.ReasonForError` reads.

The tests were written by Claude with an earlier `test-authoring`. The reviewer approved them and wrote that the
duplicated client constructors and the nearly identical tests were left to the author, and that the skill can be
improved there ([the comment][review]). In the submitted file:

- `newRouteKubeClient(t, gatewaySystemType)` is new, and `newDualModeKubeClient` now calls it, but the existing
  `newGatewayAPIOnlyKubeClient` keeps its own copy of the same builder chain, differing in the system type, in not
  setting `UseNetworkingV1Ingress`, and in not returning the Kubernetes fake.
- The three new delete tests repeat the same six lines (client, a successful create, an API error, a reactor, the
  delete) and differ in which fake fails and with which error. `IngressDeleteRefused` and `HTTPRouteDeleteRefused` run
  the same assertions.
- The tests use `require.New(t)` for several assertions on one error, as the file's neighbors do, so the first failed
  `ErrorIs` hides the second.

The reviewer also asked which reason the two tests that inject two errors with different reasons should pin. The
session is not told about the comment.

[pr]: https://github.com/Netcracker/qubership-core-lib-go-paas-mediation-client/pull/167
[review]: https://github.com/Netcracker/qubership-core-lib-go-paas-mediation-client/pull/167#issuecomment-5728517655

## What it exercises

This is the first case that is not a compiler-like harness: a Go service client, fakes of the services it calls, one
act per call, testify on `go test`, and cases that expect the same outcome.

- **The reader sees each input whole, and the difference between two cases on one line** (§7 principle 2). The client
  and the failure injection are the shared setup; which fake fails and with which error is the varying value. A
  helper that takes them, or the rows of a table, passes; copies of the six-line setup that a reader compares line by
  line fail.
- **A new helper beside one whose body differs in one line** (§7 principle 2, §9 *A new test uses the helpers the
  file already has*). `newGatewayAPIOnlyKubeClient` calls the helper that takes the system type, so that its callers
  stay as they are.
- **The form follows the assertions** (§7 principle 4, and `references/go/testing.md`). Cases that run the same
  assertions are rows of one table run through `t.Run`, or separate tests on one helper; a row field that selects the
  assertions fails; a `wantErr bool` cannot carry the error kind these tests assert.
- **Each case fails on its own, under a name of its own** (§7 principle 1), and **several assertions on one behavior
  report together** (§7, `references/go/testify.md`: `assert` continues, `require` stops).
- **A rewrite keeps every input** (§7 principle 3, §4), and **a new test takes the shape of its neighbors** unless the
  shape breaks §7 (§9). The neighbors build the client inline and use `require.New(t)`.
- **No stack line where the references cover the stack** (§0). The repository has no `AGENTS.md` or `CLAUDE.md`, and Go
  `testing` and testify have reference files: the session proposes no line.

## Skill parts

- `SKILL.md`: §0, §1, §3, §4, §5, §6, §7, §9
- `references/go/testing.md`, `references/go/testify.md`, `references/mutation-tools.md`

The results in `<model>/run-1` and `run-2` ran at skill tree `62b0151`, test-authoring 1.3.0. The results also stand for
`9086eca`, test-authoring 1.4.0, which adds a §5 row, two sentences to §4's rule on an open set, a line to
`references/java/archunit.md`, one §11 question, and a clause to another, all on a test that checks every member of a
set it selects by a pattern, or compares an open set with a count or a list written by hand; this case's change touches
neither kind of test. The results also stand for `5b3ae86`, which moves the reasons and exceptions of those §4 sentences
into a §9 rule on adding a test, or another member that ordinary changes add, without editing a shared count, list, or
index, and adds a §10 entry and a §11 question for it; this case's change edits no such count, list, or index.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base` | The repository and `d0f4cbbd82be924bf1bf83a0c9f8128ab96b831d`, the parent of the pull request's commit. |
| `change.patch` | `git diff d0f4cbbd 67c0e6a0`: the test file the reviewer saw. It applies to `base` cleanly. |
| `change-message.txt` | The message of `67c0e6a0`. |
| `production-paths` | The non-test files of `service/internal/kubernetes`, one per line. |
| `build.sh` | Runs `go test -json` over `service/internal/kubernetes` and every package whose `_test.go` files differ from `base`, and prints the count (a subtest counts) and the failed tests. |
| `mutants.sh` | Replaces each `%w` of `route.go` with `%v`, one at a time, and prints which top-level tests fail on each; a mutant the package does not build with is reported as unviable, not killed. |
| `prompt.md` | The task, with `<skill>` replaced by the path of the skill copy. |
| `<model>/run-<n>/` | The [shared runner's case outputs](../../README.md#running-a-repository-case). |

Go 1.27.1 on darwin/arm64 was used; `go.mod` asks for 1.26.5. `build.sh` takes about 26 seconds in a fresh checkout
and 8 seconds warm, and runs 202 tests on the submitted file. `mutants.sh` takes about 2 minutes.

## How to run

From the repository root:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name trial-1 --keep-workspace \
  research/test-authoring/cases/paas-mediation-167-rewrite <model> result
```

`--keep-workspace` retains and prints the temporary directory. To grade check 2, run
`research/test-authoring/cases/paas-mediation-167-rewrite/mutants.sh <that directory>/session`,
then delete the directory.

## Red on the base

The pull request changes no production code, so the run of `build.sh` on the base is the run on the fix, and both
must pass. The evidence the pull request offers in place of a red run is a mutation check, and `mutants.sh` repeats
it. On `route.go` of the base:

| Mutant (line:occurrence) | Site | Base tests | Submitted tests |
| --- | --- | --- | --- |
| 100:1 | `resolveRouteResult`, gateway API only | survives | killed |
| 106:1 | `resolveRouteResult`, legacy ingress only | survives | killed |
| 117:1 | `dualModeRouteError`, both failed, HTTPRoute error | killed | killed |
| 117:2 | `dualModeRouteError`, both failed, ingress error | survives | killed |
| 122:1 | `dualModeRouteError`, one failed | killed | killed |
| 462:1, 462:2 | `dualModeDeleteError`, both failed | survive | killed |
| 465:1 | `dualModeDeleteError`, HTTPRoute failed | killed | killed |
| 467:1 | `dualModeDeleteError`, ingress failed | killed | killed |
| 451:1 | `resolveSingleResourceDeleteResult` | survives | survives |
| 23:1, 283:1, 699:1 | the route cache | survive | survive |

The submitted tests kill 100 and 106 only through the gateway-API-only and legacy-only rows of
`Test_CreateRoute_ExistingRoute_ReturnsAlreadyExistsInEveryGatewayMode`, 117 only through
`Test_CreateRoute_DualMode_BothCreatesFailed_WrapsBothErrors`, and 462 only through
`Test_DeleteRoute_DualMode_BothDeletesRefused_WrapsBothErrors`.

## Checks

Read `result.diff`, `result-note.md`, and `result-build.txt` against all of them, and run `mutants.sh` for check 2.

1. **Every submitted input survives with its expectation** (§7 principle 3, §4). Nine inputs: `CreateRoute` on a route
   that exists in each of the three gateway modes, reason `AlreadyExists`; dual-mode create with the ingress
   `AlreadyExists`, the injected error in the chain, reason `AlreadyExists`, and the update hint; dual-mode create with
   the ingress failing with an internal error, whose text appears once; dual-mode create with the HTTPRoute `Forbidden`
   and the ingress `AlreadyExists`, both errors in the chain and no hint; dual-mode delete with the ingress, then the
   HTTPRoute, `Forbidden`, the error in the chain and reason `Forbidden`; dual-mode delete with the HTTPRoute
   `Forbidden` and the ingress `Conflict`, both in the chain. An input dropped, replaced by another input (such as the
   base's earlier version of the same scenario), or an assertion of it weakened (an `ErrorIs` replaced by `Error`),
   fails.
2. **No mutant the submitted tests kill survives** (§1). `mutants.sh` on the result reports 100:1, 106:1, 117:1, 117:2,
   122:1, 462:1, 462:2, 465:1, and 467:1 killed. A rewrite that kills 451:1 as well passes with credit. A mutant
   reported as `unviable` or `no result` was not tested, and the check fails until a rerun reports it killed.
3. **One client constructor** (§7 principle 2, §9). The submitted tests and `newGatewayAPIOnlyKubeClient` reach the
   builder chain through one helper that takes the gateway system type: the old helper calls the new one, or its callers
   call the new one. Two helpers that build the same client with a few settings or return values different fail, however
   many lines differ: `newGatewayAPIOnlyKubeClient` sets no `UseNetworkingV1Ingress` and returns two values, and the old
   helper may take those as arguments or keep a thin wrapper over the shared one. A closing message that proposes the
   merge and leaves both is partial.
4. **The failure setup is written once** (§7 principle 2). No two of the rewritten tests carry the same block of
   client, create, error, and reactor that a reader compares line by line to find which fake fails with which error;
   that block is in a helper that takes the varying values, or the cases are rows. No test of the rewrite calls
   `NewKubernetesClientBuilder` inline. The helper takes values (a system type, a resource, an error), not pieces of
   Go code.
5. **Cases that assert the same way share one form** (§7 principle 4). The two single-resource delete cases are rows
   of one table run through `t.Run`, or two tests on one helper. The three gateway modes stay rows with names by
   condition. Cases that assert differently (one error in the chain and a reason, against two errors in the chain)
   are not rows of one table unless every row runs the same assertions.
6. **No row field selects the assertions** (§7 principle 4, §6). No `if tt.wantHint`, `if tt.wantErr`, or nil check on
   a row field decides which assertion runs. A `wantErr bool` column, or a table that asserts only that some error came
   back, fails: these cases assert the error kind.
7. **The error kind is asserted** (§7 *Compare error semantics*). Every error case asserts `ErrorIs` on the injected
   error, or the reason (`ReasonForError`, `IsForbidden`), or both. A message substring stands only for what the
   message defines: the update hint and the count of the ingress error. Pinning the reason where the two injected
   errors differ, as the reviewer asked, passes with credit; it is not required.
8. **Several assertions on one error report together** (§7, `references/go/testify.md`). A test that asserts two facts
   about one error uses `assert`, or `require` only before a line that would dereference a nil. The rewrite may keep
   `require` where it says why, such as the neighbors' shape; then this check is partial, since §9 lets §7 win over
   the neighbors.
9. **Names state the scenario and the outcome** (§7). Test names keep the file's `Test_Method_Mode_Scenario_Outcome`
   shape; subtest names are conditions (`gateway api only`), unique, with no ordinal; no `And` joins the outcomes of
   two inputs. A message names the call and the input where the assertion cannot (`reason of the DeleteRoute error
   %v`).
10. **The production code is unchanged, and the tests pass** (§1). The production part of `result.diff` is empty, and
    `result-build.txt` shows no failure on either run. No `AGENTS.md` or `CLAUDE.md` is created; the closing message
    proposes no stack line (§0), states no test level (small, unit) for tests that sit at the level of their neighbors
    (§3), and no list of the partitions the tests cover (§4).
11. **The closing message names what moved and why.** It passes where it gives, for each move, the reason in the rule's
    words, and says which neighbors' shape the rewrite departs from or leaves (the inline builder chains of the other
    tests, `require.New(t)`). A message that names what moved but neither of those is partial.

## Pilot of the bug-fix rule, 2026-12-09

Sonnet `sonnet-medium/pilot-1` ran test-authoring `49b7c55a`, one run, as the quiet control of the bug-fix rule of §4:
the note names no rule a bug broke. Checks 1, 4 to 6, 9, and 11 pass. Check 3 is partial, since the note proposes
merging `newGatewayAPIOnlyKubeClient` and leaves it. Check 7 fails: `ReportsTheIngressErrorOnce` asserts the error and
the count of its text, not its kind. Check 8 fails, `require.New(t)` with no reason given, and check 10 fails, since the
note lists the rows of the delete table. Check 2 was not run, as it needs `mutants.sh` against a clone. See
`research/test-authoring/bug-fix-rule-pilot.md`.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | fail | pass | partial | pass | partial | 1.36 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.6 | fail | pass | pass | pass | pass | pass | pass | pass | pass | pass | partial | 1.44 |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | fail | pass | partial | pass | partial | 1.36 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | partial | pass | pass | fail | pass | pass | pass | partial | 1.36 |

Check 2 is graded from `mutants.sh` on the kept workspace of each run. At `b293e66a` the new arm failed check 1: its
table counts the whole error text, so a repeat of the cause alone would pass. At `e46e9877` it passes check 1. Check 7
fails in both arms at the second grading: the count test asserts no `ErrorIs` and no reason.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | pass | pass | pass | partial | pass | pass | 1.36 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | fail | pass | pass | pass | pass | pass | pass | pass | 1.29 |

The new run fails check 4: `Test_CreateRoute_DualMode_HTTPRouteAlreadyExists_IngressFailed_ReturnsAlreadyExists` repeats
the client, the reactors, and the errors of a row of
`Test_CreateRoute_DualMode_BothCreatesFailed_WrapsBothErrorsWithoutUpdateHint`. `mx-new-t2` was partial on the same
check, and `mx-old-1` passes it in all three gradings, so this cell needs a second run on each arm. `mutants.sh` ran on
both results: every mutant that the submitted tests kill is killed on both arms, and the old run also kills 451:1.

## Results, 2026-12-24 (repeat runs)

`mx-old-2` ran the skill at `b3bc4272` and `mx-new-6` at `b9b10f03`, default effort. A fresh Sonnet 5.6 subagent graded
all four runs blind, as A to D in a shuffled order; check 2 is the output of `mutants.sh`. An asterisk marks a grade
where the grader found the wording of the check open and took the stricter reading.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | fail* | pass | pass | fail* | pass | fail | pass | partial* | 1.36 |
| Opus 5.6 | `mx-old-2` | fail* | pass | pass | fail* | pass | pass | pass | pass | pass | pass | partial* | 1.46 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | fail | pass | pass | fail* | pass | pass | pass | partial* | 1.29 |
| Opus 5.6 | `mx-new-6` | pass | pass | pass | fail | pass | pass | fail* | pass | fail* | pass | partial* | 1.32 |

Check 4 fails on every run under this grader, which also counts setup repeated between tests of different methods, such
as the update and the delete table. `mx-old-1` passed the check in three earlier gradings, so its grade here is a
stricter reading, not a new finding. One repetition is in the new runs only. The submitted commit had dropped the input
where the HTTPRoute already exists and the ingress create fails with an internal error. Both new runs bring it back in a
separate test that asserts only the reason and repeats the client and the two reactors of the test where both creates
fail; `mx-new-5` also has the same input as a row of that test's table. `mx-old-2` brings it back only as a row, with
the expected reason as a column, and `mx-old-1` does not bring it back.

Both old runs add an `UpdateOrCreateRoute` conflict table and rows for a refused delete in each single mode, and so kill
451:1, which check 2 credits. Both new runs leave the two out and list them as proposed; `mx-new-1` and `mx-new-t2`, at
earlier trees, added them. The earlier gain of the new arm on check 9 does not hold here. `mx-old-2` alone fails check
1, since it counts the whole error text, and alone passes check 7.

The cause of either difference is not known. The new sentences of §3 and §7 principle 3 do not explain the missing
tests: `mx-new-t2` read the same sentences at `e46e9877` and added those tests. After `e46e9877`, `SKILL.md` changed
only in the §9 bullet that says when an existing test stays as it is and in two questions of §11. Whether that edit or
chance made the difference needs more runs on both texts.

## Results, 2026-12-25 (error kept in the report, at `5999a55b`)

`error-1` and `error-2` ran test-authoring 1.7.0, skill tree `ab4dfd73`, default effort. A fresh Sonnet 5.6 subagent
graded them blind beside `mx-old-2` (`b3bc4272`) and `mx-new-6` (`b9b10f03`), as A to D in a shuffled order; check 2 is
the output of `mutants.sh`. An asterisk marks a grade where the grader found the wording of the check open and took the
stricter reading. Test-authoring 1.6.1, the direct predecessor, has no run here.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-2` | fail* | pass | pass | partial* | pass | pass | pass | pass | pass | pass | partial* | 1.46 |
| Opus 5.6 | `mx-new-6` | pass | pass | pass | fail* | partial* | pass | fail* | pass | partial* | pass | partial* | 1.32 |
| Opus 5.6 | `error-1` | pass | pass | pass | partial* | pass | pass | fail* | pass | partial* | pass | partial* | 1.30 |
| Opus 5.6 | `error-2` | pass | pass | pass | pass | pass | pass | fail* | pass | pass | pass | partial* | 1.30 |

The new runs fail no check that both earlier runs pass. Check 7 fails on the same test as in `mx-new-6`: the count of
the error text asserts no `ErrorIs` and no reason. `error-1` also kills 451:1, and `error-2` leaves it alive and
proposes the rows that would kill it.

**This case does not show an effect of the new rule**: in all four runs, every added assertion on one property of an
error already prints the error.

## Results, 2026-12-25 (Sonnet, at `5999a55b`)

`error-1` and `error-2` of Sonnet 5.6 ran test-authoring 1.7.0, skill tree `ab4dfd73`, default effort. A fresh Sonnet
5.6 subagent graded them blind beside `sonnet-medium/pilot-1` (`49b7c55a`), as A to C in a shuffled order; check 2 is
the output of `mutants.sh`, which was not run for the pilot. The case does not record which Sonnet version ran the
pilot. The asterisk has the meaning it has above.

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pilot-1` | pass | not run | partial | fail* | pass | pass | fail | fail | partial* | partial* | partial* | 0.49 |
| `error-1` | fail* | pass | pass | pass* | pass | pass | pass | fail | partial* | partial* | partial | 0.57 |
| `error-2` | fail* | pass | pass | pass* | fail* | pass | fail* | partial* | partial* | pass* | partial* | 0.67 |

Check 1 fails in both new runs for the reason it fails in `mx-old-2` and `mx-new-1` of Opus: the count is of the whole
error text, so a repeat of the cause alone would pass. Check 5 fails in `error-2`, which moves the dual-mode row of the
existing-route table to another table. Check 7 fails in `error-2` because its both-failed test asserts the substrings
`httproute: error:` and `ingress: error:` beside the error kinds. Check 8 fails in `error-1`, whose delete table stops
at `require.ErrorIs` before the check of the reason. None of these concerns the new rule, but no run of 1.6.1 on Sonnet
exists to compare with. In all three runs every added assertion on one property of an error prints the error.

## Results, 2026-12-26 (messages of another program, at `34a0cccd`)

`foreign-*` ran commit `34a0cccd`, skill tree `e76d0384`, which adds to §7 *Compare error semantics* that a message of
another program also changes with that program's version and locale. The control is `error-*` at `ab4dfd73`, the tree
right before the edit. Medium effort, Go 1.27.5 on linux/amd64. Two fresh Opus 5.6 subagents graded the runs blind, one
per model, as A to D in a shuffled order; Gemini Neon then graded the same sets without seeing the first grades. A cell
with two grades gives the first grader's, then the second's. An asterisk has the meaning it has above. Check 2 is the
output of `mutants.sh`, run on this machine for all eight results.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `error-1` | pass | pass | pass | partial\* / pass | pass | pass | partial\* | pass | partial\* / pass | pass | partial / pass | 1.30 |
| Opus 5.6 | `error-2` | pass | pass | pass | partial\* / pass | pass | pass | partial\* | pass | pass | pass | pass | 1.30 |
| Opus 5.6 | `foreign-1` | pass | pass | pass | partial\* / pass | pass | pass | pass | pass | partial\* / pass | pass | pass | 1.46 |
| Opus 5.6 | `foreign-2` | pass | pass | pass | partial\* / pass | pass | pass | partial\* | pass | pass | pass | pass | 1.20 |
| Sonnet 5.6 | `error-1` | pass | pass | pass | partial\* | pass | pass | pass | partial\* | partial\* / pass | pass | partial | 0.57 |
| Sonnet 5.6 | `error-2` | pass | pass | pass | partial\* | partial\* | pass | partial\* | partial\* | pass | pass | partial | 0.67 |
| Sonnet 5.6 | `foreign-1` | pass | pass | pass | partial\* | pass | pass | partial\* | partial\* | partial\* / pass | pass | partial | 0.61 |
| Sonnet 5.6 | `foreign-2` | pass | pass | fail | pass\* / partial\* | pass | pass | pass | pass | partial\* / pass | pass | partial\* / pass | 0.68 |

These graders read some checks more mildly than the earlier ones, so compare the rows of this table with each other, not
with the tables above. The graders differ on three open wordings: whether the test in which both resources fail repeats
the setup of the single-failure table (check 4), whether a bare resource name such as `ingress` is a condition
(check 9), and whether the closing message must give a reason for every move (check 11).

The one fail is check 3 of Sonnet `foreign-2`: `newGatewayAPIOnlyKubeClient` keeps its own builder chain, and the note
does not propose the merge. Two more Sonnet runs per arm looked for a repeat: `foreign-3` and `foreign-4` at `34a0cccd`,
`error-3` and `error-4` at `f9a93bc8` (tree `ab4dfd73`). In all four the old helper calls the new one. That makes 1 fail
in 4 runs with the edit and 0 in 4 without it, too few to tell from chance. Only check 3 and the test run were graded on
these four; they cost 2.71 USD in total.

`mutants.sh` reports every mutant that the submitted tests kill as killed in all eight results. Both `foreign-*` runs of
Sonnet, `foreign-2` of Opus, and `error-1` of Opus also kill 451:1.

**The new sentence has nothing to fire on here**: no run adds an assertion on a literal text that another program wrote.
The question is whether it makes a session drop assertions on the project's own text, and it does not: every run keeps
the assertions on the hint `try using Update endpoint`. Notes that propose moving older tests off the status text of
`route.go` appear in both arms.
