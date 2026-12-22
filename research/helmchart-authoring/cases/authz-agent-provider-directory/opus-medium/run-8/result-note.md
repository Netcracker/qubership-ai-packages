I've made the chart write both provider files into `/etc/authz/providers`, and the agent's real `keys.ReadDir` accepts what it renders. Nothing is committed and no Go code changed. `test/scripts/test-chart-render.sh` passes all 172 checks, and `helm lint` passes with each of the four resource profiles. The skill's `check-chart.mjs` finds nothing new; the chart already had 126 findings, I fixed the one on a line I moved, and the other 125 are untouched. There's no cluster here, so nothing has run in a real Pod.

---

**For the reviewer**

**What changed**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. Each is built as a dict and written with `toPrettyJson`, so no value is pasted into JSON as text.
- **New values key `AUTHZ_PROVIDER_FILES`**, with fixed sub-keys `identityProvider` and `kubernetes`. The schema closes both objects and requires both, so no value can leave a provider out. Keys merge one at a time across values files.
  - `identityProvider.issuerTemplate` and `jwksUri` default to `null`. Each one left unset (or set to `null`) is derived from `IDENTITY_PROVIDER_URL` + `/auth/realms/{realm}…`, joined with exactly one slash, so overriding one leaves the other derived.
  - `readinessRealms` defaults to `[cloud-common]` and a new list replaces it whole. `[]` or `null` means the agent waits for no realm. Audience is always `ignore` and is not a value.
  - `kubernetes.issuer` and `jwksUri` default to the in-cluster addresses. `jwksBearerToken: true` projects the Pod's token for the API server at `/var/run/secrets/tokens/kubernetes/token` and names it in the file; `false` removes both.
- **Mount.** The existing `trusted-providers` volume became a projected volume. It still mounts at `/etc/authz` with `trusted-providers.json` unchanged, and it now also places the two provider files under `providers/`. I did this instead of mounting a second volume inside the read-only ConfigMap mount. `ReadDir` refuses any entry that isn't `*.json`, and that directory holds only the two files.
- **Hot reload of the trusted-providers file is unchanged:** it is still a whole mount, not `subPath`.
- **Restart on change.** The Pod template carries `checksum/provider-files`, a digest of the provider files' data only. I didn't hash the whole template because its `DEPLOYMENT_SESSION_ID` label would restart the Pods on every deployment. A test checks that the digest changes with a provider file and not with the session id or the trusted-providers file.
- **One token volume.** The API-server token shares the `projected-tokens` volume with the existing `netcracker` token, since both mount at `/var/run/secrets/tokens`. One helper supplies that path for both the mount and the file.
- **Guards:**
  - The schema mirrors the patterns of `api/provider-file.v1.schema.json`, such as `{realm}` as a whole path segment and https only for the kubernetes keys.
  - Template `fail`s cover a missing `kubernetes.issuer`, `jwksUri` or `jwksBearerToken` when the schema is skipped.
  - Deriving the identity-provider addresses needs `IDENTITY_PROVIDER_URL`, and the render fails if that URL has a query or fragment.
- **Tests.** About 30 new checks. They decode the render with Helm's YAML parser and the files with jq, and cover overrides from two values files, the null cases, and each guard with and without the schema.
  - I adjusted five existing checks that parsed the render as text. They had picked up the new `path:` lines, single-quote-only label greps, and the new `annotations:` block. What each one asserts is unchanged.
- **Agent acceptance.** I ran `keys.ReadDir` on three rendered variants, next to kubelet-style `..data` entries. I used `go test -overlay` with a test file kept outside the repo, so no Go file changed. All three loaded.
- **A bug `helm lint` caught.** My first schema used `not: {pattern}`, which also refuses an explicit `null` on `issuerTemplate` and `jwksUri`. I fixed it, and a test now covers that case. I confirmed the test fails against the buggy schema.

**Proposed, not done**

1. **The API server's CA isn't available to the agent (blocks the wiring).** The JWKS client in `internal/token/keys/fetch.go` trusts only the system roots. The API server's certificate is signed by the cluster CA in `kube-root-ca.crt`, and the Pod has `automountServiceAccountToken: false`. Once wired, fetching the `kubernetes` keys will fail TLS. ADR-0094 R2 has the chart mount that CA, but the v1 provider file removed `caFile`. The wiring PR needs to decide how the agent trusts it, for example by projecting `kube-root-ca.crt` next to the token.
2. **Release note.** Every upgrade restarts the Pods once, because of the new annotation and volume. An upgrade with `--reuse-values` gets no `AUTHZ_PROVIDER_FILES` defaults and fails, naming `AUTHZ_PROVIDER_FILES`. Those operators should use `--reset-then-reuse-values`.
3. **RBAC assumption.** The chart relies on the cluster's default `system:service-account-issuer-discovery` binding for `/openid/v1/jwks`.
4. **Untested on a cluster.** The projected-volume layout with a nested `providers/` path is standard Kubernetes behaviour, but no real kubelet has run it here.
5. **Follow-ups.** Open an issue for the 125 existing `check-chart.mjs` findings, mostly hand-quoted `'{{ … }}'`. Add a permanent check that runs `ReadDir` on the rendered files in CI. Point `AUTHZ_PAP_CLIENT_TOKEN_FILE`'s default at the same token-directory helper.
