**Reviewer note**

**What changed**
- I renamed the four sizing keys in `helm-templates/authz-agent`:
  - `AUTHZ_AGENT_CPU_REQUEST` is now `CPU_REQUEST`.
  - `AUTHZ_AGENT_CPU_LIMIT` is now `CPU_LIMIT`.
  - `AUTHZ_AGENT_MEM_REQUEST` is now `MEM_REQUEST`.
  - `AUTHZ_AGENT_MEM_LIMIT` is now `MEM_LIMIT`.
- The rename touches `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml` and `prod.yaml`, and `templates/deployment.yaml`. The ephemeral-storage and autoscaler keys are unchanged.
- In `deployment.yaml` I also changed the four renamed lines from hand-written `'{{ … }}'` to `{{ … | quote }}`, as the skill's §1 asks. The rendered values are the same.
- The old resource profiles are the upgrade risk. The root schema has `additionalProperties: true`, so an install that still passes the old `AUTHZ_AGENT_*` names would render with the chart defaults. For example, prod would drop from a 13Gi memory limit to 700Mi, and nothing would tell the operator. To prevent that, `authz-agent.validateValues` in `_helpers.tpl` now fails the render. The message lists each old key still set, with its replacement, for example `AUTHZ_AGENT_MEM_LIMIT -> MEM_LIMIT`.
- I also updated the existing "five-container" guard message so it points at the new names.
- `test/scripts/test-chart-render.sh` has new checks:
  - `dev.yaml` and `prod.yaml` render, and their `CPU_LIMIT` and `MEM_LIMIT` reach the Pod.
  - Each of the four old keys fails the render and names its replacement.
- I ran `test/scripts/test-chart-render.sh` and it passes. I also ran the skill's `check-chart.mjs`. It still reports findings that were there before this change, such as `quoted-interpolation` in `_helpers.tpl` and on the ephemeral-storage lines. I fixed the one `printf "%s"` my change had added.

**Proposed, not done**
- The release note needs to say this is a breaking change. Operators on `--reuse-values` also need to know that the old keys stay in the stored release values, so the render fails until they use `--reset-then-reuse-values` or pass their values files again. I didn't write the note.
- The schema `description` for these four keys still says "single service container". I left it alone.
- I didn't commit.
