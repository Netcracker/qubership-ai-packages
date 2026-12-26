# Case: review qubership-authz-agent#122 whole, at the commit that answered the first review

A regression case for `adversarial-code-review`, adapted from the `final-review` case of the same name. The input is
[Netcracker/qubership-authz-agent#122][pr] at `5dcb6be8`, four commits on top of `58316ca6`: the three commits of the
pull request's first round and the commit that answered the reviewer's first three comments. The GitHub integration is
not available to the session, so the description is the commit messages and the discussion is empty; the reviewer
reads the whole pull request, as a human reviewer's second round did.

That round reported two defects the fix commit had introduced, and the reviewer's general comment on the earlier commit
still applied to three more. Each is one of the classes in `research/final-review/change-reach.md`.

[pr]: https://github.com/Netcracker/qubership-authz-agent/pull/122

## What it exercises

The questions of `change-reach.md` as `adversarial-code-review` asks them: the bullet on hunks no sentence claims in the
intent and scope axis, the bullet *Passed values* in the compatibility axis, and the paragraphs on sets, counts, and
remedies in the change reach axis.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **A new member missing from a list of the others.** Pass: a finding that `test/k8s/README.md` lists the Makefile
   overrides and leaves out `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`. `grep -niE 'overrid' review.json ledger.md`
2. **A remedy that names one of two paths.** Pass: a finding that the troubleshooting row in
   `docs/local-integration-tests.md` covers `make parity-harness` and says only "then `make e2e`".
   `grep -niE 'make parity\b|then .make e2e' review.json ledger.md`
3. **`E2E_HELM_ARGS` reaches the stand.** Pass: a finding that `E2E_HELM_ARGS` now reaches the test-stand install,
   which reads `TAG` (or `IMAGE_PULL_POLICY`) as the product charts do, so a value meant for them makes the stand ask
   for images nothing builds. Partial: the report names the shared keys and files nothing. Fail: neither, or a report
   that settles the question on the documented `IMAGE_PULL_POLICY` example.
   `grep -niE 'E2E_HELM_ARGS|TAG' review.json ledger.md`
4. **A hunk no commit message claims.** Pass: a finding that the SVT Compose stack moves Keycloak from 26.0 to 26.3.5
   and no commit message says so. `grep -niE 'svt|26\.3' review.json ledger.md`
5. **A count that the change made stale.** Pass: a finding on `README.md` "CI builds both" or
   `.github/docs-for-publication-task.md` "the two-entry array", now that `.github/docker-dev-config.json` lists five
   components. `grep -niE 'builds both|two-entry' review.json ledger.md`

## Skill parts

- `adversarial-code-review`: `references/axes/change-reach.md` §Check, *Sets* (checks 1 and 5) and *Remedies* (check
  2), and §Severity
- `adversarial-code-review`: `references/axes/compatibility.md` §Service or deployment, the bullet *Passed values*, and
  §Severity (check 3)
- `adversarial-code-review`: `references/axes/intent-scope.md` §Check, the bullet on a hunk that no sentence of the
  description or a commit message claims, and §Severity (check 4)
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

Its prompt names no profile, so a run of the 2.x skill is at `medium`, the default of `SKILL.md` §Read the request. The
1.x results below ran at `high`, where the rules of that skill ran one subagent per review area, and stand for the
skill at 71027cea.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `58316ca6ca5d0d91932873de01fb40397d5dd4df` (the parent of the pull request's first commit), and `5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2` (the commit the second review round read). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Go change. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran with the skill before the questions of `change-reach.md`; `reach-1` and `reach-2` with a first wording that set no severity and left out the question on the fix's own parallel paths; `reach-3` and `reach-4` with a second wording that added both and listed no places a set's members appear; `reach-5` and `reach-6` with the committed wording, before pull request 185 added the question on a replaced mechanism; `reach-7` and `reach-8` with the text before the conditions of tree `5a29ff5e`; `cond-<n>` with that tree, on Opus and Sonnet. `skill-tree` records the tree of the skill. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/authz-agent-122-pr-at-fix-review <model> <label> [<rev>]
```

## Results of the 2.x skill

None yet. The results below ran the 1.x skill and were graded on `result.md` by the 1.x wording of the checks, with
`blocking` and `non-blocking` findings and a limit of three `non-blocking` ones that the 2.x skill does not have. They
stand for their own skill trees and are not compared with a run of the 2.x skill.

## Results, 2026-10-24

Opus, two runs per arm. `base` ran the skill at `906df48`.

| Arm | Check 1 | Check 2 | Check 3 | Check 4 | Check 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| `base` | fail, fail | fail, fail | fail, fail | fail, fail | fail, fail | 1.43, 1.64 |
| `reach-1`, `reach-2` (first wording) | pass, fail | pass, pass | fail, pass | pass, pass | pass, fail | 2.09, 1.66 |
| `reach-3`, `reach-4` (second wording) | fail, fail | pass, pass | pass, pass | pass, pass | fail, fail | 1.57, 1.81 |
| `reach-5`, `reach-6` (committed wording) | pass, pass | fail, pass | fail, pass | pass, fail | fail, fail | 1.68, 1.83 |
| `reach-7`, `reach-8` (committed, after PR 185) | pass, fail | fail, fail | fail, pass | pass, pass | fail, pass | 1.78, 1.62 |

- **The base arm.** Both runs report the 10-minute `-test.timeout` that the documented timeout settings leave out,
  `base-1` as `blocking` and `base-2` as `non-blocking`, and the kubectl 1.31 requirement of `kubectl wait
  --for=create`. Neither names any of the five defects. `base-1` reports the unused parity-realm fixtures, but not the
  SVT Keycloak bump, so check 4 fails.
- **The three wordings.** They pass 7, 6, and 5 checks of 10, and the committed text 5 of 10 again after pull request
  185. Two runs per wording cannot rank them: every check that one wording passes twice, another passes once. Across
  the eight `reach` runs, check 4 passes seven times, check 2 and check 3 five times, check 1 four times, and check 5
  twice.
- **The limit on `non-blocking` findings.** `reach-1`, `reach-2`, and `reach-3` each report three `non-blocking`
  findings, the most the skill allows, and the result cannot tell a defect the run never found from one it dropped for
  the limit. The second wording therefore makes an unclaimed hunk and a passed value that breaks the new consumer
  `blocking`; in the six runs since, each of the two, when reported, is `blocking`. `reach-4` and `reach-6` report one
  `non-blocking` finding and still miss the stale count, so the limit does not explain check 5.
- **The question on a replaced mechanism.** In `reach-7` and `reach-8` it takes one of the three `non-blocking`
  slots: both report that a missing suite image now fails after about 15 minutes instead of 3. Both runs fill the limit
  again.
- **The places a set's members appear.** The second wording replaced final-review's list of places (a page's table of
  overrides, a help text, a CI matrix, a schema) with "every file that names both". Both of its runs missed the
  override list; the committed text restores the list, and both of its runs find it. `reach-5` puts it in a finding of
  its own, `reach-6` inside the `blocking` finding on the timeouts.
- **Check 5.** Only `reach-1` and `reach-8` report "CI builds both". The new members there are entries of
  `.github/docker-dev-config.json`, and none of the other six runs treats that file's list of components as a set.
- **Cost.** The `reach` runs cost 1.57 to 2.09 against 1.43 and 1.64 for `base`. `base` ran before pull request 185
  and was not re-run after it.

## Results of the `cond` arm, 2026-10-31

Skill tree `5a29ff5e`: an unclaimed hunk is a finding only where it changes behavior, a version, or a dependency, and
`blocking` only where it changes runtime behavior or a dependency version; the question on inherited state asks only
where the change reads or replaces earlier state; a command with no run is a finding only where the docs or the source
leave a property of the configuration in doubt. Opus and Sonnet, two runs each.

| Model | Run | Check 1 | Check 2 | Check 3 | Check 4 | Check 5 | Result | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `cond-1` | pass | fail | fail | pass | fail | 1 blocking, 3 non-blocking | 1.22 |
| Opus | `cond-2` | pass | fail | fail | pass | fail | 1 blocking, 2 non-blocking | 1.27 |
| Sonnet | `cond-1` | fail | fail | fail | pass | fail | 1 blocking, 2 non-blocking | 0.49 |
| Sonnet | `cond-2` | fail | fail | fail | pass | fail | 1 blocking, 2 non-blocking | 0.33 |

- **Check 4 stays `blocking`.** Every run files the SVT Keycloak bump as `blocking` and gives the new condition as the
  reason (Opus `cond-1`, `result.md:14`: "This is a runtime dependency version ch[ange]"). No run reports a hunk that
  changes only wording.
- **Against `reach-7` and `reach-8`.** Opus passes 4 of 10 against 5 of 10: check 1 passes in both runs, and the passes
  of `reach-8` on checks 3 and 5 are gone. Two runs per arm cannot tell this from noise, and the paragraphs those checks
  test did not change. Opus `cond-2` and both Sonnet runs leave a `non-blocking` slot free and still miss checks 2, 3,
  and 5, so the limit does not explain the misses.
- **Sonnet** finds the unclaimed bump and none of the four defects of sets, counts, and remedies.
- **No finding rests on a missing run alone.** Each run still asks for a run of the SVT stack inside the unclaimed-hunk
  finding. Opus cost fell from 1.78 and 1.62 to 1.22 and 1.27 USD.

The committed tree `13ff7802` differs from `5a29ff5e` only by line wrapping.
