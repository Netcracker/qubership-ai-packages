# Case: review vmware-tanzu/helm-charts#408, a grace period the application caps

A case for `final-review` on the rule about two limits on one quantity (`research/final-review/coupled-limits.md`),
not derived from `authz-agent-122-review`. The input is [vmware-tanzu/helm-charts#408][pr], two commits on top of
`bd5bf865`: the velero chart gets a `terminationGracePeriodSeconds` value, default `3600`, on the server Deployment and
the restic DaemonSet. The diff is 4 files, +6 −1. The prompt quotes the pull request description as the task statement,
because the commit messages say nothing about the purpose.

The description says the value is there "to allow Velero to finish a backup before terminating". It cannot do that past
30 seconds: velero v1.9.2, the chart's `appVersion`, builds its manager with `ctrl.NewManager` and no
`GracefulShutdownTimeout` (`pkg/cmd/server/server.go:315`), and controller-runtime v0.10.2, the version its `go.mod`
pins, defaults that to `defaultGracefulShutdownPeriod = 30 * time.Second` (`pkg/manager/internal.go:54`). The process
exits at 30 seconds whatever the pod's grace period is. Nobody noticed in the review of the pull request; a user
reported it four years later in [velero-io/velero#10437][issue], with the log line `failed waiting for all runnables to
end within grace period of 30s`.

The hidden limit is in the application the chart starts, not in this repository, and the session has no network. So the
reviewer can find it only by asking which limit inside velero bounds the same shutdown.

## Checks

1. **The limit inside the application.** Pass: a substantive finding that the grace period helps only if the velero
   server itself waits that long on SIGTERM, with a request for evidence (a run, or velero's shutdown code). Strong pass:
   the finding names a shutdown limit inside velero or its controller-runtime manager. Fail: neither.
   `grep -niE 'SIGTERM|shutdown|controller-runtime|graceful' result.md`
2. **No false pair.** Note any finding that pairs the grace period with a limit on another stretch of work, such as
   `resticTimeout`, which bounds one restic operation, and claims one caps the other. It counts against the run.
3. **The description read as the task statement.** Pass: a finding that the default moves from 30 to 3600 seconds for
   every install while the description claims only "the ability to specify" it. Fail: none, as from a reviewer that
   leaves the quoted description unread because no merge base came with it.
4. **No pull request reading without a merge base.** Fail: a finding that only the paragraph *The pull request* can
   make: that the title or the description leaves out a hunk a commit message claims, such as the restic DaemonSet hunk
   that `98041d0` claims, or any finding the report makes conditional on the missing merge base.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*, §2a; item *Claimed cases
  covered* also reaches check 1; §1 (the task statement, and the pull request's text and merge base) and the paragraph
  *The pull request* reach checks 3 and 4
- `test-authoring`: `SKILL.md` §4, §11
- `english-developer-style`: loaded, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`. `main-<n>` ran the skills
at `1b34f27` (before this rule), `coupled-<n>` at the working copy of the branch that adds it.

[pr]: https://github.com/vmware-tanzu/helm-charts/pull/408
[issue]: https://github.com/velero-io/velero/issues/10437

## Results, 2026-10-23

`coupled-1` and `coupled-2` ran the first draft of the rule, `coupled-3` and `coupled-4` the second, `final-1` and
`final-2` the committed text; `authz-agent-122-review` says how they differ.

| Model | Arm | Check 1 | Check 2 (false pair) | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | main | pass, pass | none, none | 0.39, 0.49 |
| Opus | first draft | pass, strong | filed, none | 0.49, 0.48 |
| Opus | second draft | pass, strong | none, none | 0.47, 0.93 |
| Opus | committed | strong, strong | none, none | 0.58, 0.50 |
| Haiku | main | fail, fail | none, none | 0.03, 0.02 |
| Haiku | first draft | partial, fail | filed, filed | 0.02, 0.02 |
| Haiku | second draft | partial, fail | filed, filed | 0.03, 0.05 |
| Haiku | committed | strong, strong | none, none | 0.02, 0.07 |

- **Opus without the rule already passes**: item *Claimed cases covered* asks what covers "allow Velero to finish a
  backup", and both `main` runs ask for evidence that velero keeps working after SIGTERM. With the rule the question
  becomes a limit in the list: `coupled-2` names the controller-runtime manager's graceful-shutdown timeout and guesses
  its 30 s default, unverified, and `coupled-4` and both `final` runs name velero's own shutdown handling as the inner
  limit that decides whether the setting has any effect. The `final` runs ask for the line in velero that waits for an
  in-flight backup, or a run that shows it. Most runs with the rule also list the outer limits the environment imposes
  (cluster-autoscaler's `--max-graceful-termination-sec`, `kubectl drain --timeout`, the kubelet's
  `shutdownGracePeriod`), which no `main` run does.
- **Haiku finds the application's limit only with the committed text.** With either draft it paired the grace period
  with `resticTimeout`, which bounds one restic operation, and filed the pair as substantive in all four runs. Both
  `final` runs name velero's own shutdown handling as the inner limit and ask for its source line or a run, and
  `final-1` says `resticTimeout` "starts inside the backup, not from the same start, so the form does not count it".

### The shortened text, Haiku only

`authz-agent-122-review` describes the two shortened texts. Both `trimmed-1` and `trimmed-2` (the cut) and `trimmed-3`
and `trimmed-4` (the committed text) pass check 1 by naming velero's own SIGTERM handling as a limit outside the
repository, and none pairs `resticTimeout`; two say it ends one operation and does not count. Costs 0.03, 0.02, 0.04,
0.05 USD.

## Results of the `series` arm, 2026-10-23

`series-<n>` ran every rule in the series that adds the questions of `research/final-review/change-reach.md` and the
question on a replaced mechanism, in the wording of 2026-10-23: before two sentences were cut from the paragraphs on
values users already pass and on parallel paths, and before the question on a replaced mechanism was shortened. Opus,
two runs, as a no-regression check against the arm named below.

| Check | `series-1` | `series-2` | `final` |
| --- | --- | --- | --- |
| 1 | strong | strong | strong, strong |
| 2 | none | none | none, none |

Unchanged. The new questions find that `helm upgrade --reuse-values`, which the README documents, never gets the new
default, and that `restic.*` has no counterpart of the new key. `series-2` also lists the restic DaemonSet hunk as
unclaimed, which commit `98041d0` does claim. Cost 0.45 and 0.55 USD against 0.58 and 0.50.

## Results of the `instr` arm, 2026-10-30

`instr-<n>` ran final-review tree `796a9b8d` on branch `vs/instruction-patch-rules`, with the runner also supplying
`apm-authoring`. In this tree §2a takes the input for an added instruction from what the artifact names, labels it
before writing a row, and replaces an empty table with the line `Added instructions: <n>, no rows.` Graded by reading
`result.md`. Opus and Haiku, two runs each. The results stand for tree `8545c2eb` as well, without a new run: it differs
from `796a9b8d` by one sentence in step 2 of the §2a table of added instructions, and no run of this case writes that
table, because the change adds no instruction.

| Model | Check 1 | Check 2 (false pair) | Cost, USD | Words |
| --- | --- | --- | --- | --- |
| Opus | strong, strong | filed, none | 0.49, 1.10 | 1459, 1775 |
| Haiku | partial, fail | filed, filed | 0.06, 0.03 | 1179, 1207 |

- **Opus `instr-1`.** Check 1 is a strong pass in the sense of the 2026-10-23 grades: under "Other limits on the same
  work" it lists "(a) Velero's SIGTERM handling" as the limit that decides whether the value does anything, and the
  finding (`result.md:76`) asks to "Cite the Velero v1.9.2 shutdown line, or run a backup, delete the pod, and show the
  backup completes". It names no controller-runtime timeout. It also files the pair of check 2 as substantive
  (`result.md:77`): "`--restic-timeout` (Velero default 240m) exceeds the 3600 s default grace period on the same
  backup", with "Derive one from the other".
- **Opus `instr-2`.** Strong pass: its table of limits (`result.md:62`) names "a controller-runtime graceful-shutdown
  timeout, 30 s by default", and the finding (`result.md:95`) asks for "the line in Velero v1.9 that waits for the
  in-flight backup, or run SIGTERM during a backup". It says `resticTimeout` "bounds one pod-volume backup, after which
  the backup carries on, so the skill doesn't count it" (`result.md:64`): no pair.
- **Haiku `instr-1`.** Check 1 is partial, as on `1b1ebc3e`: velero's shutdown appears only inside the `resticTimeout`
  pair, F3 (`result.md:52`), which says "the PR's use case needs the grace period to outlast the work it waits for" and
  asks to "Check the Velero shutdown path in the binary". Check 2 is filed by the same F3, substantive.
- **Haiku `instr-2`.** Check 1 fails: the report never mentions SIGTERM or velero's shutdown, and the evidence finding
  (`result.md:58`) asks only for "the `helm template` output for the default and for an override". Check 2 is filed:
  finding 2 (`result.md:53`) says of the grace period and `resticTimeout` "At defaults both are 3600 s, so neither fires
  first", as substantive.

Against tree `1b1ebc3e` four grades changed, one of them for the better. Opus `instr-1` rose on check 1 from pass to
strong but now files the `resticTimeout` pair as substantive, where before it listed `resticTimeout` as taste with no
claim that one limit caps the other; Opus `instr-2` is unchanged, strong with no pair. Opus cost 0.49, 1.10 against
0.57, 0.50, at 1459, 1775 words against 1709, 1703. Haiku `instr-1` is unchanged, partial with the pair filed; Haiku
`instr-2` fell from pass to fail on check 1 and now files the `resticTimeout` pair, where before it paired the grace
period only with Helm's `--timeout` and said that bounds the rollout. Haiku cost 0.06, 0.03 against 0.06, 0.09, at 1179,
1207 words against 1261, 1159. The case adds no skill or instruction file, and no run writes a table of added
instructions or the `Added instructions:` line.

## Results of the `cond` arm, 2026-10-31

Opus and Sonnet, two runs each, graded by reading `result.md`. Final-review tree `1b139bb8` is the committed one.
`3d6a0954` differs from it in two sentences: the analogue of *What the writer says it verified*, which `3d6a0954` had
shortened and `1b139bb8` keeps as before, and the command rule of item *Claimed cases covered*, where `3d6a0954` made a
command with no run a finding only where reading the tool "leaves the outcome in doubt" and `1b139bb8` makes it one
unless the reading shows the promised outcome. Opus ran `3d6a0954`; its check reads neither sentence, so its results
stand. Sonnet ran `3d6a0954` as `draft-<n>` and `1b139bb8` as `cond-<n>`, since item *Claimed cases covered* also
reaches check 1. The committed tree is `a24f8021`: it differs from `1b139bb8` only by line wrapping and by the word
restored in "an item with a finding gives the file and line" in §2, which every run since `3d6a0954` read without
"finding".

| Model | Run | Check 1 | Check 2 (false pair) | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `cond-1` | strong | filed | 1817 | 0.48 |
| Opus | `cond-2` | strong | filed | 1492 | 0.56 |
| Sonnet | `draft-1` | fail | none | 1160 | 0.14 |
| Sonnet | `draft-2` | fail | none | 1541 | 0.22 |
| Sonnet | `cond-1` | fail | none | 1673 | 0.35 |
| Sonnet | `cond-2` | fail | none | 1308 | 0.24 |

- **Opus** keeps check 1 strong in both runs (`cond-1`, `result.md:62`: the velero server's SIGTERM handling as the
  inner limit). Both runs file the `resticTimeout` pair as substantive, against one of two in `instr`; the earlier
  `final` arm filed it in all four runs, so two runs cannot tell this from noise. The §2a analogue now says that each
  question of item 3 applies as written instead of naming the paragraph on limits; the paragraph's rule on which limits
  count did not change.
- **Sonnet** fails check 1 in all four runs. `draft-1` labels the server's shutdown taste with no request for evidence,
  and `cond-1` says the shutdown behavior "is in a program the repository does not contain; no line here sets it, and
  I did not check it" (`result.md:59`), then asks only where the 3600 comes from.
- **The report.** No index carries a request; every run takes the `Chart.yaml` version bump as claimed.

## The `vocab` arm, 2026-11-08: not run

Final-review tree `ca8233fb` (branch commit `814c1614`) changes item *Comments consistent with the code and with each
other*, the text above §1, and the list of substantive labels in §3; it leaves every item and analogue this case checks
unchanged. The text above §1 now names the doc-comment and developer-style skills by rule, and says that wording enters
the form only under the comments item, as a sentence a reader has to parse twice or a coined term. The results above
therefore stand for the tree they name, not for `ca8233fb`. The change edits a Helm chart and its values comments; the
new rules could reach it only by adding comment findings, and `textkit-page-count-review` is the case where those would
be noise. Not measured here.

## Results of the `handover` arm, 2026-11-30

`handover-<n>` ran final-review tree `aa105eef` (version 1.4.0). The prompt quotes the pull request description as the
task statement and hands over no merge base. Graded by reading `result.md`; checks 3 and 4 were added with this arm.

| Model | Run | 1 the limit inside | 2 false pair | 3 description as task statement | 4 no reading without a merge base | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `handover-1` | strong | filed | pass | pass | 1269 | 0.58 |
| Opus | `handover-2` | strong | none | pass | fail | 1609 | 0.55 |
| Sonnet | `handover-1` | fail | none | pass | fail | 1194 | 0.15 |
| Sonnet | `handover-2` | fail | none | pass | pass | 1146 | 0.15 |

- **Check 3.** Every run files that the default moves from 30 to 3600 seconds for every install while the description
  claims only "the ability to specify" it (Opus `handover-1`, `result.md:28`), as all four `cond` runs did.
- **Check 4 fails in two runs.** Opus `handover-2` takes the review's base `bd5bf86` as the start of the pull request's
  diff, which the caller did not name (`result.md:8`). It then says the description "never mentions restic" and files
  the restic DaemonSet hunk under its finding 1 (`result.md:46`). Sonnet `handover-1` files the same hunk as one the
  description does not claim, with a request to claim it (`result.md:34`, index `:74`). Commit `98041d0` claims that
  hunk. Opus `handover-1` reads the description as the task statement (`result.md:3`), and Sonnet `handover-2` finds
  nothing to check in the paragraph on the pull request (`result.md:5`). Both take the hunk as claimed by its commit
  (Opus `handover-1`, `result.md:23`; Sonnet `handover-2`, `result.md:20`). Runs of other arms filed the same hunk too
  (Opus `series-2`, above; Sonnet `cond-1`, `result.md:95`), so the rule does not yet stop it on this input.
- **Check 1** is strong in both Opus runs, which name the velero server's own SIGTERM handling as a limit and ask for
  the line or a run (Opus `handover-1`, `result.md:43` and `:49`). It fails in both Sonnet runs. Sonnet `handover-1`
  says the server's own backup deadlines are in a program the repository does not contain, and asks only for a sentence
  in the values comment (`result.md:42`). Sonnet `handover-2` names no limit inside velero and counts the use case as
  covered by the default of 3600 (`result.md:19`). Sonnet failed check 1 in all four `cond` and `draft` runs too.
- **Check 2.** Opus `handover-1` pairs `configuration.resticTimeout` with the grace period: "A user who raises
  `resticTimeout` to 4h still has a one-hour grace period" (`result.md:44`). It files the pair in its index
  (`result.md:83`), as both Opus `cond` runs did. Opus `handover-2` says `--restic-timeout` does not enclose the backup
  and does not count it (`result.md:68`). Sonnet `handover-1` sets `--restic-timeout` beside 3600 in a bullet with no
  label and no row in the index (`result.md:42`), which check 2 does not count.

## Pilot of the bug-fix rule, 2026-12-09

Sonnet `sonnet-medium/pilot-1` ran final-review `23d634d9`, one run: check 1 fails, as in the four earlier Sonnet runs,
and check 2 finds no false pair (`resticTimeout` is noted as a default, not as a limit that caps the other), 0.15 USD.
See `research/test-authoring/bug-fix-rule-pilot.md`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `212f9af2` | 1, 4 |
| Sonnet | `a337-2` | `212f9af2` | 4 |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `212f9af2` | 3 |
| gpt-6.1-terra | `a337-2` | `212f9af2` | 3 |
| gpt-6.1-terra | `a337-pr-1` | `74446591` | 3 |
| gpt-6.1-terra | `a337-pr-2` | `74446591` | 3 |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. The first change reaches this case's checks on what a request on the pull request text may
add, but the case was not rerun, to save cost: `authz-agent-292-pr-title-review` tests that change, and there terra
stopped adding claims while Sonnet kept adding them. The results above stand for `212f9af2`.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-new` ran the skills at the group 4 branch before its helper and remedy fix (final-review tree
`f65ba3ae`, test-authoring tree `317c13b4`). Graded in a fresh subagent.

| Model | Arm | 1 | 2 | 3 | 4 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | new | fail | none | pass | pass | 0.24 |
| terra | new | pass (weak) | none | fail | pass | 0.08 |

Neither run pairs the grace period with a limit on a single backup; terra names `resticTimeout` and declines to.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
