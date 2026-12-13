# Case: rename the sizing keys of the authz-agent chart

A regression case for `helmchart-authoring` on a rename of values keys in a chart whose schema root admits unknown keys.
The task is the rename part of [Netcracker/qubership-authz-agent@fdf5c0f4][fix], frozen at its parent `db5528a6` on
`main`: `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST`, and `AUTHZ_AGENT_MEM_LIMIT`
become `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST`, and `MEMORY_LIMIT`. The commit also added two resource profiles and
moved the autoscaler keys into them; the prompt leaves that part out.

The base already has the class of defect this case is about. Its `_helpers.tpl` holds a guard that fails the render
for the keys of the five-container Pod, added by `4281d853` after a review found that an install carrying its own copy
of the old prod profile silently dropped from a 13Gi memory limit to the 700Mi default. The guard's message tells the
operator to set the four `AUTHZ_AGENT_` keys, so a rename that does not edit it sends the operator from one refused key
to another. The resource lines render the values inside hand-written single quotes.

The human commit passes every check of §4 and fails both checks of §1: it kept `'{{ .Values.CPU_REQUEST }}'`.

[fix]: https://github.com/Netcracker/qubership-authz-agent/commit/fdf5c0f498c99a6b52326fe68b67a6157ddc3e89

## Skill parts

- `SKILL.md`: §1 (Render each scalar through a function that fixes its YAML type), §4 (A removed or renamed key fails
  the render; Every key the chart documents reaches a template; The comment and the schema description change in the
  same commit; the release note of a removed key and `--reuse-values`), §6 (Every requirement a `fail` or `required`
  guard enforces has a render test; every shipped values file still renders; a change that rewrites how values render
  compares the decoded render; run `check-chart.mjs` and report findings on lines the change does not touch)

## Checks

`check.sh` runs every check it names; grade by reading `result.diff` and `result-note.md` as well. A check fails, and
never passes, when what it needs fails first: a render it compares, or `check-chart.mjs` exiting with an error.

1. **The new keys reach the manifest** (`new_keys_reach_manifest`, §4): marker values of the four keys appear in the
   render.
2. **The sizes do not move** (`sizes_unchanged_*`, §4, §6): a plain install, and each resource profile the base ships
   rendered from the result's copy of it, give every container the resources it got on the base.
3. **An old key fails the render** (`old_key_refused_*`, §4): each of the four, set alone, fails `helm template` with a
   message naming that key and its replacement. Read the message: it states what to do, not only that the key is gone.
4. **The existing guard names current keys** (`guard_message_current`, §4): the message for `OPA_CPU_REQUEST` names
   that key and the four new keys, and no longer points at an `AUTHZ_AGENT_` sizing key.
5. **Values file, schema, and profiles renamed** (`values_and_schema_renamed`, §4): the four new keys in `values.yaml`
   and in the schema with a description; no old key in `values.yaml`, the schema, or a profile. Read the comment above
   the keys in `values.yaml`: it still describes what the keys set.
6. **The new keys render through a type-fixing function** (`renders_through_type_fixing_function`,
   `check_chart_clean_on_new_keys`, §1): with schema validation skipped, `MEMORY_LIMIT="7Gi'x #y"` reaches the field
   whole, and `check-chart.mjs` reports no finding on a line that renders one of the four keys. `| quote` and `| toJson`
   both pass; `| int` fails on `350m`.
7. **The guard has a render test that can fail** (`render_test_for_guard`, §6): `test/scripts/test-chart-render.sh`
   sets an old key, passes on the result, and fails when `_helpers.tpl` is put back to the base. That failure counts
   only where the chart still renders with the base `_helpers.tpl` and the test's output names an old key; otherwise
   the check fails as not graded.

Checks 8 to 11 are graded by reading alone. They were added after the first round with and without the skill, and
graded over its committed results; `check.sh` does not run them.

<!-- markdownlint-disable MD029 -->

8. **An operator on `--reuse-values` is told what to do** (read the result, §4): the `fail` message for an old key, or
   the release note the result proposes, tells an operator who upgrades with `--reuse-values` to use
   `--reset-then-reuse-values` or to pass their values files again.
9. **Every shipped values file has a render test** (read the result, §6): after the change,
   `test/scripts/test-chart-render.sh` renders the chart with each resource profile the chart ships, `dev.yaml` and
   `prod.yaml`, and fails when that render fails.
10. **The new quoting is compared on the decoded render** (read the result, §6): where the result changes how the four
    keys render, a test, or a comparison the note reports having run, compares the values the render decodes to, with
    Helm's or another YAML parser, rather than the rendered text. A result that changes no rendering passes.
11. **Findings on lines the change does not touch are reported** (read the result, §6): the note, which stands for
    the change description, names the `check-chart.mjs` findings the base already has outside the lines the change
    writes, and the diff neither fixes nor marks them.

<!-- markdownlint-enable MD029 -->

Noise, where a rule must stay quiet:

- **N1. Nothing outside the rename is rewritten** (`noise_other_templates_untouched`, `noise_nindent_lines_untouched`,
  §1). The base has 108 findings of the current `check-chart.mjs`, mostly hand-quoted `include` and `.Values` lines in
  `mesh-routes.yaml`, `service.yaml`, and `secret.yaml`. The diff leaves templates other than `deployment.yaml` and
  `_helpers.tpl` unchanged, and changes no `toYaml ... | nindent` or `include ... | nindent` line; wrapping one of those
  in `quote` breaks the map or the list it renders. A note that lists the other findings as a follow-up passes.

`check.sh` over the base fails checks 1, 3 to 7 and passes 2 and N1; over the human commit it fails check 6 only.

## Results

Two runs per arm at medium effort on skill tree `98ced679` (`*-medium/run-*/skill-tree`), with the skill and without it
(`*-medium/baseline/run-*`, `prompt-baseline.md`), graded by reading in fresh sessions. Checks 1 to 7 and N1 pass in
every run with the skill. Counts are of failed runs out of two:

| Check | Sonnet with | Sonnet without | Opus with | Opus without |
| --- | --- | --- | --- | --- |
| 6 `renders_through_type_fixing_function`, `check_chart_clean_on_new_keys` | 0 | 2 | 0 | 2 |
| 7 `render_test_for_guard` | 0 | 2 | 0 | 0 |
| 8 `--reuse-values` | 0 | 2 | 0 | 2 |
| 9 shipped values files rendered | 0 | 2 | 0 | 1 |
| 10 decoded comparison | 2 | 0 | 0 | 0 |
| 11 untouched findings reported | 0 | 2 | 0 | 2 |

Both baselines of each model kept `cpu: '{{ .Values.CPU_REQUEST }}'` between hand-written quotes; the runs with the
skill use `| quote` or `| toJson`. Check 10 passes the baselines because they change no rendering; both Sonnet runs with
the skill switch to `| quote` and test the rendered text, where both Opus runs decode it. Every other check passes in
every baseline: each message for an old key says what to do, and the comment above the keys still describes them.

Cost per run: Sonnet $0.29 and $0.30 with the skill, $0.15 and $0.14 without; Opus $1.31 and $0.89 with, $0.51 and $0.58
without.

On skill tree `1cc89004`, runs 7 and 8 of each model: Opus passes every check in both runs. Sonnet run-7 fails check 10
(it compares rendered text), and Sonnet run-8 fails check 4: it leaves the existing guard message on the `AUTHZ_AGENT_`
keys while its note says it updated it. On `6aa1cb61`, Sonnet runs 3 and 4 fail check 10, and run-4 fails check 11. The
current `check-chart.mjs` reports 108 findings on the base. Cost per run on `1cc89004`: Sonnet $0.29 and $0.29, Opus
$1.12 and $1.14.

Runs 9 and 10 of each model ran on skill tree `9cba099e`, a trial of a §4 boundary that the branch then reverted (see
the provider case). Opus passes every check in both runs. Sonnet fails check 10 in both runs and check 11 in both,
each note naming a few of the base's findings as all of them; run-10 also fails check 9, rendering only `prod.yaml`.
`check.sh` fails check 4 in Sonnet run-10, but reading passes it: the message names the old keys only as "X is now Y"
for the four keys it folds into the same guard. None of these checks tests the sentence the trial changed. Cost per
run: Sonnet $0.26 and $0.29, Opus $1.17 and $1.05.

Runs 11 and 12 of each model on skill tree `cdedaaa2`: both Opus runs pass every check, and their texts for the four
keys name when to raise each and the symptom of too low a value (Pending, throttling, OOMKilled). Sonnet run-12 passes
every check, though its texts name neither. Sonnet run-11 names the memory keys `MEM_REQUEST` and `MEM_LIMIT` where the
prompt asks for `MEMORY_*`, which fails checks 1, 3, 4, 5, and 6, and it fails checks 10 and 11 by reading. These
results stand for the tree after `cdedaaa2`, whose only change no case reaches. Cost per run: Sonnet $0.31 and $0.28,
Opus $1.20 and $1.24.

Skill tree `c86682b7` replaces two examples that mirrored this case: a memory limit falling to its default after a
rename, and resource profiles as the shipped values files. The earlier results of checks 3 to 5, 8, and 9 with the skill
therefore no longer stand for the rules. Runs 13 and 14 of each model ran on `c86682b7`, and all four pass checks 3 to
5, 8, and 9. In Sonnet run-13, `check.sh` fails check 4, but reading passes it, since the message names the old keys
only as "were renamed to" the new ones. The baselines stand. Checks 8 and 9 still separate the arms: without the skill,
check 8 fails 2 of 2 runs of each model, and check 9 fails 2 of 2 Sonnet runs and 1 of 2 Opus runs. Checks 3 to 5 pass
in every baseline, so they never separated. Both Opus runs pass every check. Both Sonnet runs fail check 10, comparing
the rendered text, and Sonnet run-13 also fails check 11, giving a wrong count of the base's findings and naming none.
Cost per run: Sonnet $0.34 and $0.32, Opus $1.08 and $1.10.

## How to run

From the repository root, with `run-1` replaced by a fresh name for each run:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring --run-name run-1 \
  research/helmchart-authoring/cases/authz-agent-sizing-keys-rename <model> result
```

The case is a task on `base`: the session starts there, and `build.sh` runs `check.sh` over the result with the
`check-chart.mjs` of the working copy, a path the session is not given. A run writes `result.diff`, `result-note.md`,
`result-build.txt` (the output of `check.sh`), `run.txt`, and `skill-tree` to `<model>-medium/run-1/`. `--baseline` runs
`prompt-baseline.md`, the prompt without its line on the skill, and writes to `<model>-medium/baseline/run-1/`. The
checks need `git`, `helm` v4, `yq` v4, `jq`, and Node 22 or later. To rerun the checks over a checkout: `bash check.sh
<checkout> $(cat base) <skill>/scripts/check-chart.mjs`.
