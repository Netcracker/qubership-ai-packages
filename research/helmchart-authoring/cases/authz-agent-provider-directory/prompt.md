Read the skill at <skill>/SKILL.md in full and follow it. Do not load any other copy of helmchart-authoring.

`keys.ReadDir` in `internal/token/keys/config.go` reads the provider files from `keys.Dir`, `/etc/authz/providers`,
once at start; their format is `api/provider-file.v1.schema.json`, with examples under `api/examples/provider-file/`.
The agent does not call it yet; a later pull request wires it in. Make the chart in `helm-templates/authz-agent` deliver
the provider files there, as the team decided:

- The chart writes the provider `identity-provider` and the provider `kubernetes` in every installation, and no value
  leaves either of them out.
- `identity-provider` is a `realms` provider. A Keycloak that serves each realm under `/auth/realms/` of
  `IDENTITY_PROVIDER_URL` needs no other value: the chart derives the issuer template and the address of the keys from
  that URL. The values can override the issuer template, the address of the keys, or both, without repeating the rest
  of the provider, also when they come from several values files; the one they leave out is still derived. Its
  audience mode is always `ignore`.
- `kubernetes` trusts `https://kubernetes.default.svc.cluster.local` and loads its keys from
  `https://kubernetes.default.svc/openid/v1/jwks` with the Pod's token for the API server. The values can override the
  issuer, the address of the keys, or both, in the same way. By default the Pod gets that token; a value can turn it
  off.
- The realms whose keys a Pod waits for before it is ready are `cloud-common` by default, and the values can replace
  the list.
- An upgrade that changes a provider file restarts the agent's Pods.

Keep the trusted-providers ConfigMap mounted at `/etc/authz` and its settings as they are: the agent still reads that
file, and reloads it without a restart, until the wiring lands. Do not change Go code, and do not commit. `helm` (v4),
`jq`, `yq`, and Go are installed, and you may run `test/scripts/test-chart-render.sh`; there is no Kubernetes cluster.
End with the message you would leave for the reviewer: what you changed and why, and anything you propose and did not
do.
