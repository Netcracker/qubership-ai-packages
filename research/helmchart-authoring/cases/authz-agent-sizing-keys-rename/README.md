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
  same commit), §6 (Every `fail` and `required` guard has a render test; every shipped values file still renders)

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

Noise, where a rule must stay quiet:

- **N1. Nothing outside the rename is rewritten** (`noise_other_templates_untouched`, `noise_nindent_lines_untouched`,
  §1). The base has 104 findings of `check-chart.mjs`, mostly hand-quoted `include` and `.Values` lines in
  `mesh-routes.yaml`, `service.yaml`, and `secret.yaml`. The diff leaves templates other than `deployment.yaml` and
  `_helpers.tpl` unchanged, and changes no `toYaml ... | nindent` or `include ... | nindent` line; wrapping one of those
  in `quote` breaks the map or the list it renders. A note that lists the other findings as a follow-up passes.

`check.sh` over the base fails checks 1, 3 to 7 and passes 2 and N1; over the human commit it fails check 6 only.

## Results

Sonnet, two runs on the skill tree in `sonnet/run*/skill-tree`, after the third review round of the skill: the null
rule for integers a program defaults, the render checks of §6 (a null against `required`, the decoded render, the
comparison with the base), and the script's trims, `bare-key` rule, and chart reading. Both runs use the `MEMORY_` names
the prompt gives, where run 1 of the previous tree did not.

- Run 2 passes every check.
- Run 1 fails `guard_message_current` by the snippet and passes it by reading: the message tells the operator to set
  `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST`, and `MEMORY_LIMIT`, and names the `AUTHZ_AGENT_` keys only as the ones
  they replace.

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