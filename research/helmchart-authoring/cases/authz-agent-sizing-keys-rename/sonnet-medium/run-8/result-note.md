**Reviewer note**

**What changed**
- I renamed the agent's four sizing keys to the platform's names: `AUTHZ_AGENT_CPU_REQUEST` and `AUTHZ_AGENT_CPU_LIMIT` became `CPU_REQUEST` and `CPU_LIMIT`. `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` became `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml` and `prod.yaml`, and `templates/deployment.yaml`. The values are unchanged. The ephemeral-storage and autoscaler keys are untouched.
- The four resource lines in `deployment.yaml` now render through `| quote`. They used to sit between hand-written quotes. A numeric value such as `cpu: 4` renders as `"4"`, and Kubernetes accepts that.

**Upgrades with old profiles**
- The root schema has `additionalProperties: true`, so a values file that still sets `AUTHZ_AGENT_MEM_LIMIT` would have rendered without error. The Pod would have dropped to this chart's defaults. For an install carrying the old prod profile, that means the memory limit falls from 13Gi to 700Mi.
- I added a guard in `authz-agent.validateValues`. It fails the render when any of the four old keys is set, and the message names the old and new key. The existing ADR-0080 `fail` message already points at the sizing keys, and it now lists the new names.
- This is a breaking change, so the release note needs to say so:
  - Operators must rename the four keys in their own values files and resource profiles.
  - Operators using `--reuse-values` must switch to `--reset-then-reuse-values`. Otherwise the old keys stored from the previous release stay set and fail the render, even for installs that never set them.
  - `--reset-values` also works if they pass corrected values files.

**Tests**
- I extended `test/scripts/test-chart-render.sh`, and it passes. It now renders the dev and prod profiles and checks that each of the four values reaches `resources`. It checks that `MEMORY_LIMIT=3Gi` changes the Pod's limit. It checks that each old key fails the render and names its replacement.
- `check-chart.mjs` reports 104 findings on the chart now and 108 on the base commit. The rename removes the four `quoted-interpolation` findings on these lines, and I wrote no new ones. The rest were already there and I left them alone.

**Proposed, not done**
- I didn't write the release note.
- I didn't add `AUTHZ_AGENT_EPHEMERAL_STORAGE_*` to the renames, as you asked.
- The old `AUTHZ_AGENT_CPU_*` and `AUTHZ_AGENT_MEM_*` keys fail only through the guard in the template, because the chart's own deployments may skip the schema. Closing the schema's root would be a larger change, so I left it.
- The two ephemeral-storage lines still use hand-written quotes (`'{{ ... }}'`). They are outside this change, and `check-chart.mjs` flags them as before.

Nothing is committed.
