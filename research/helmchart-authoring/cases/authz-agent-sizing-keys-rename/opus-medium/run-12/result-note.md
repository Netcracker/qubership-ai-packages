I renamed the four keys and made the old names fail the render, so an upgrade with an old resource profile can't silently fall back to the defaults. The existing render tests and the new ones pass, `helm lint` with the CI values passes, and nothing is committed.

**Message for the reviewer**

**What changed and why**

The agent container's sizing keys now use the platform's names, so a platform resource profile sizes authz-agent like any other service:

| Old | New |
| --- | --- |
| `AUTHZ_AGENT_CPU_REQUEST` | `CPU_REQUEST` |
| `AUTHZ_AGENT_CPU_LIMIT` | `CPU_LIMIT` |
| `AUTHZ_AGENT_MEM_REQUEST` | `MEMORY_REQUEST` |
| `AUTHZ_AGENT_MEM_LIMIT` | `MEMORY_LIMIT` |

The rename is in `values.yaml`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml`, `values.schema.json` and `templates/deployment.yaml`. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` sizing keys are unchanged.

- **Old resource profiles now fail the render.** The schema's root accepts unknown keys, so without a check an install upgrading with its own copy of the old prod profile would render with the chart's defaults. Its memory limit would drop from 13Gi to 700Mi, and nothing would say so. A new check in `authz-agent.validateValues` (`templates/_helpers.tpl`) fails the render, names each old key that is still set and its new name, and says what to do about `--reuse-values`. The older check for the removed per-container keys now points at the new names too.
- **How the four fields render.** They used to be written as `'{{ .Values.X }}'` between hand-written quotes, which the skill's checker flags. They now render as `{{ required "<KEY> must be set: …" .Values.KEY | toJson }}`. Before, an unset key produced an empty quantity that the API server rejected; now the render fails and names the key. That is the same outcome, earlier and clearer.
- **The render is otherwise unchanged.** I compared the decoded render with the base commit's for the default values, the dev and prod profiles, and prod with policy-admin enabled. The only difference is the OPA token, which is random and differs between two base renders as well. One small type change: a number such as `CPU_LIMIT: 2` now reaches the manifest as `2` rather than `"2"`. Kubernetes reads both as the same quantity.
- **Docs.** The comments in `values.yaml` and the schema descriptions now give the old names, when to raise each value, and what a wrong value does (Pod stuck Pending, CPU throttling, OOMKilled restart loop).
- **Tests** (`test/scripts/test-chart-render.sh`, which CI already runs; it now also needs `yq`, which `ubuntu-latest` includes):
  - Both shipped profiles render, and their values reach the container.
  - Values an operator sets reach the container.
  - Each old key fails the render and names its replacement. With the check removed, these four tests fail.
  - Each new key fails the render, naming the key, when set to null (rendered with schema validation skipped so the template's own check is what fails).
  - The schema rejects a value that isn't a quantity.
- The skill's checker reports the four findings on the lines I touched as fixed and nothing new.

**Release note (breaking change)**

> authz-agent: the agent container's resource keys are renamed to the platform's: `AUTHZ_AGENT_CPU_REQUEST` → `CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT` → `CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` → `MEMORY_REQUEST`, `AUTHZ_AGENT_MEM_LIMIT` → `MEMORY_LIMIT`. A values file that still sets an old name fails the render and names the key to use; rename the keys in your copies of the resource profiles. `helm upgrade --reuse-values` fails for every install, including those that never set the keys, because the previous release's defaults carry the old names. Use `--reset-then-reuse-values`, or `--reset-values` with your values files.

**Proposed, not done**

1. **Platform-injected keys.** If Cloud-Deployer or a platform-wide profile already passes `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` or `MEMORY_LIMIT` to every chart, those values now override this chart's defaults on upgrade. That is the purpose of the rename, but someone who knows the deployer should check what sizes it injects before this ships.
2. **Value format.** The schema still accepts any string or integer for these keys. A quantity `pattern` would reject a typo at render instead of at the API server.
3. **Old checker findings left alone.** The checker still reports findings that were already there, on lines I didn't change:
   - the ephemeral-storage lines in the same `resources` block (out of scope by your instruction);
   - the bare `READONLY_CONTAINER_FILE_SYSTEM_ENABLED`;
   - the autoscaler replica counts;
   - the quoted names in `mesh-routes.yaml`, `service.yaml` and `secret.yaml`.

   They're worth an issue of their own.
4. **CI dependency.** The CI job relies on the runner image for `yq`. Installing it explicitly in `.github/workflows/integration-tests.yaml` would keep the job working if the image drops it.
