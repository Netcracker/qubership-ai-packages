**Reviewer note**

**What changed**
- I renamed the four sizing keys to the platform's names. `AUTHZ_AGENT_CPU_REQUEST` is now `CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT` is `CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` is `MEMORY_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` is `MEMORY_LIMIT`.
- The rename is applied in `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml` and `prod.yaml`, and in the resources block of `templates/deployment.yaml`. The default values are unchanged.
- On the four lines I touched in `deployment.yaml` I replaced the hand-written quotes (`'{{ … }}'`) with `| quote`. A value containing a quote character no longer breaks the YAML.
- The ephemeral-storage and autoscaler keys are untouched.

**Upgrades with old profiles**
- The root schema has `additionalProperties: true`, so it can't reject the old keys. A copy of the old `prod.yaml` would have rendered with no error and dropped the agent from 13Gi to the 700Mi default.
- I added a guard to `authz-agent.validateValues`. If any old key is set, the render fails and lists each one as "`AUTHZ_AGENT_… (now …)`".
- Its message also covers `--reuse-values`. That flag keeps the old chart's defaults, which still contain the old keys, so it would make every install fail. The message says to use `--reset-then-reuse-values` or pass the values files again.
- I updated the existing removed-keys message in `_helpers.tpl` so it names the new keys.

**Checks run**
- I added assertions to `test/scripts/test-chart-render.sh`:
  - Each old key fails the render with `--skip-schema-validation` and names its replacement.
  - The dev and prod profiles render.
  - The four new keys reach `requests` and `limits`.
- `test/scripts/test-chart-render.sh` passes.
- Rendering with the old `prod.yaml` from `HEAD` fails as intended.
- `check-chart.mjs` reports nothing on the lines I wrote. It still reports findings on lines I didn't touch (106 in the chart), including the hand-quoted ephemeral-storage lines next to mine.
- I did not commit.

**Proposed, not done**
- **Release note:** this is a breaking change to the values. The note should list the four renames and say to use `--reset-then-reuse-values` or pass the files again.
- **Ephemeral storage:** `AUTHZ_AGENT_EPHEMERAL_STORAGE_*` keeps the old prefix, so it is now out of step with the four renamed keys. Renaming it later would need the same kind of guard.
- **Float rendering:** a bare number such as `1073741824` for memory renders as `1.073741824e+09`, because Helm reads values-file numbers as floats. This predates my change. The schema's `integerOrString` allows it, so a pattern or `int64` would be needed.
- **Old-key guard:** it can be deleted once no install still carries the old profiles.
