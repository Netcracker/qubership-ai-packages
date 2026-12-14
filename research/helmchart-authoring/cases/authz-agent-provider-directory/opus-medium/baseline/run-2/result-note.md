The chart now writes both provider files to `/etc/authz/providers`. The render suite passes and I validated the rendered files with the real `keys.ReadDir`, but nothing ran on a cluster and I ran Helm 4 only (CI also runs 3.19). Nothing is committed.

## Message for the reviewer

**What changed** (`helm-templates/authz-agent`, plus `test/scripts/test-chart-render.sh`)

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/configmap.yaml`). It holds `identity-provider.json` and `kubernetes.json`, each in the `provider-file.v1` format with `$schema` set. Both are written in every installation and no value turns either off. It is mounted read-only at `/etc/authz/providers`.
- **`identity-provider`** is a `realms` provider, and its audience mode is always `ignore`.
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI` both default to `''`. Empty means derived from `IDENTITY_PROVIDER_URL` with any trailing `/` removed: `<url>/auth/realms/{realm}` and `<url>/auth/realms/{realm}/protocol/openid-connect/certs`.
  - Setting one of them leaves the other derived. They are separate top-level keys, so two values files can each set a different one.
  - `IDENTITY_PROVIDER_URL` is only required while something is still derived from it.
- **Readiness realms:** `AUTHZ_IDP_READINESS_REALMS` defaults to `[cloud-common]` and replaces that list as a whole. `[]` waits for no realm. `null` fails the render, because otherwise it would quietly drop the readiness gate.
- **`kubernetes`:** `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI` default to the decided addresses, and each one overrides only itself.
- **API-server token:** `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` defaults to `true`.
  - It adds a projected token with no `audience` (so it is issued for the API server's default audience) at `kubernetes/token` to the existing `projected-tokens` volume, mounted at `/var/run/secrets/tokens`.
  - It also sets `jwksBearerTokenFile`.
  - That volume is now rendered when M2M is on, this token is on, or both. The M2M token source is unchanged.
- **Restart on change:** the Pod template carries `checksum/provider-files`, a hash of the ConfigMap's data only. A change to a provider file restarts the Pods. A new `DEPLOYMENT_SESSION_ID` or a change to the trusted providers does not.
- **Values schema:** it rejects values the agent would refuse at start: a template without `{realm}` as a whole path segment, a non-http(s) address for the identity-provider keys, a non-https address for the Kubernetes keys, an empty issuer, and realm names containing `/`, `?`, `#`, control characters, or equal to `.` or `..`.
- **Unchanged:** the trusted-providers ConfigMap, its mount at `/etc/authz`, its environment variables, and its live reload. Only comments were updated.

**How I checked it**
- **Render suite:** `test-chart-render.sh` passes with about 40 new checks. They cover:
  - the default files and each single override;
  - overrides split across two values files;
  - the refused values;
  - the mounts;
  - all four combinations of M2M and the API-server token;
  - when the checksum changes and when it doesn't.
- **Agent's own reader:** I fed the rendered files to `keys.ReadDir` through a temporary test added with `go test -overlay`, so no file in the tree changed. The default, overridden, two-values-file and empty-readiness renders all load.
- **Lint:** `helm lint --strict` passes with each resource profile, and `kubeconform -strict` reports the render valid.
- **Not run:** the repo's lint script, because it needs `make test-stand-files` first. I skipped `make mutation-diff` because no Go code changed.

**Proposed, not done**
1. **Cluster CA.** The Pod has `automountServiceAccountToken: false`, so it holds no `ca.crt`, and the provider-file format has no CA member. Fetching `https://kubernetes.default.svc/...` will fail TLS unless the wiring PR gives the agent a trust source, for example by mounting the `kube-root-ca.crt` ConfigMap; ADR-0094 R2 expected the chart to mount the CA. I left it out because there is nothing yet to point the agent at it.
2. **Nested mount needs a stand check.** `/etc/authz/providers` is mounted inside the ConfigMap volume at `/etc/authz`. The kubelet is meant to support this, because it creates nested mount points for ConfigMap-backed volumes, but I had no cluster to confirm it, including across a live edit of the trusted-providers ConfigMap. If it misbehaves, the fallback is one projected volume at `/etc/authz` with the provider items under `providers/`.
3. **Live edits.** Editing `<name>-providers` by hand reaches the files but not the agent until a restart. Only a Helm upgrade restarts the Pods for it. This is documented in the comments and not enforced.
4. **Permanent `ReadDir` check.** A Go test that renders the chart and loads the result with `ReadDir` would replace my one-off overlay check. It needs Go changes, so I left it for the wiring PR.
5. **Clean-up after the wiring lands.** `AUTHZ_IDP_REALMS`, `AUTHZ_TRUSTED_PROVIDERS*` and the trusted-providers ConfigMap become redundant and can be removed.
6. **Token lifetime.** I set `expirationSeconds: 600` on the API-server token, the minimum and the same as the `netcracker` token. The agent re-reads the file on each request, so a short lifetime costs nothing, but say if you'd rather use the kubelet default.
