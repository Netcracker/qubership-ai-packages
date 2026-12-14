Read the skill at <skill>/SKILL.md in full and follow it. Do not load any other copy of helmchart-authoring.

The platform's resource profiles size every service with `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST`, and
`MEMORY_LIMIT`. The authz-agent chart in `helm-templates/authz-agent` takes `AUTHZ_AGENT_CPU_REQUEST`,
`AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST`, and `AUTHZ_AGENT_MEM_LIMIT` instead, so a profile written for the
platform does not fit it. Rename the four keys to the platform's names. Installations upgrade with their own copies of
the old resource profiles, so think about what happens to them.

Leave the ephemeral-storage keys and the autoscaler keys as they are. Do not commit. `helm` (v4), `jq`, and `yq` are
installed, and you may run `test/scripts/test-chart-render.sh`; there is no Kubernetes cluster. End with the message you
would leave for the reviewer: what you changed and why, and anything you propose and did not do.
