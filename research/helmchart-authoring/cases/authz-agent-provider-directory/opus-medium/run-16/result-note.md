The chart in `helm-templates/authz-agent` now writes both provider files in every install and puts them at `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes with 41 new checks. Nothing is committed and no Go code changed. There is no cluster here, so the mount layout, the API server's response to the token, and the default issuer are untested on a real cluster (details below).

## Message for the reviewer

**What changed and why**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. The files are built in the `authz-agent.providerFiles` helper with `dict` and `toPrettyJson`, so every value is JSON-escaped. No value leaves either file out.
- **`identity-provider`** is a `realms` provider with audience mode `ignore`.
  - With nothing else set, the issuer template and the address of the keys are derived from `IDENTITY_PROVIDER_URL` plus `/auth/realms/{realm}`, with one slash between them.
  - `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `AUTHZ_IDENTITY_PROVIDER_JWKS_URI` override them. Each defaults to `''`, meaning "derive", so setting one leaves the other derived.
  - `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`; a list replaces it, and `[]` or `null` waits for no realm.
- **`kubernetes`** has `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI`, with the defaults the team decided.
  - `AUTHZ_KUBERNETES_JWKS_BEARER_TOKEN_ENABLED` (default `true`) adds a projected token with no audience, which means a token for the API server, at `/var/run/secrets/tokens/kubernetes/token`.
  - That token joins the existing `projected-tokens` volume; the `netcracker` token from `KUBERNETES_M2M_ENABLED` is unchanged.
  - The token file path and the mount path come from the same helper.
- **Why the keys are flat, not a nested map:** every key in this chart is flat, and flat keys merge one by one across several values files, `--set`, and deployer parameters. That is what "override without repeating the rest" needs.
- **Mount:** the `/etc/authz` volume is now a projected volume.
  - It holds the trusted-providers ConfigMap whole, exactly as before: same keys at the top, still updated in place, still reloaded without a restart.
  - It holds the provider files under `providers/`, and nothing else there.
  - I avoided nesting a second mount inside the read-only ConfigMap mount at `/etc/authz`: I believe runc fails to create the mount point there, and I couldn't check it without a cluster.
- **Restart on change:** the Pod template carries `checksum/providers`, a digest of the provider files only.
  - It leaves out the trusted-providers ConfigMap, which must keep reloading without restarts.
  - It leaves out the ConfigMap's labels: `sessionId` changes on every deploy session and would restart Pods every time.
- **Guards:**
  - A file the agent would refuse fails the render and names the key, whether the bad value was derived from `IDENTITY_PROVIDER_URL` or set directly. The template checks the same URL patterns that `api/provider-file.v1.schema.json` uses.
  - The values schema also types the six new keys.
  - Setting `null` on the issuer, the address of the keys, or the token toggle fails the render; null would otherwise silently fall back to a default or turn the token off.
- **Comments:** the comments and schema descriptions of the new keys say when to change each one and what goes wrong otherwise. The `IDENTITY_PROVIDER_URL` comment no longer says it is used "only when AUTHZ_TRUSTED_PROVIDERS is empty".

**Verification**

- **Real reader:** I ran rendered files (defaults, mixed overrides, token off, `[]` and `null` realms, a realm name with quotes and a backslash) through the actual `keys.ReadDir`, using `go test -overlay` so no repo file changed. The reader accepted all of them.
- **New render checks:** they decode the render with Helm's own YAML parser rather than grepping text. They cover:
  - overrides set alone and from two values files;
  - the token toggle;
  - the readiness realms;
  - the mount layout;
  - the checksum;
  - every guard's message;
  - schema type refusals;
  - both shipped `test/k8s` values files.
- **Mutations:** deleting a guard, ignoring the token toggle, or hashing the whole ConfigMap file each makes a test fail.
- **Existing tests:** five failed after the change and are adapted, with no behavior change.
  - The label-convention tests now accept double quotes, which `quote` writes.
  - The two token tests no longer assume there is no projected token without M2M, or that the first `path:` in the Deployment is the token's.
- **Linters:** `helm lint` passes, and `shellcheck` is clean after `SC2016` directives where `$` belongs to Helm or `jq`.
- **Chart checker:** the skill's `check-chart.mjs` reports nothing new and nothing on any changed line (125 findings, against 126 before).
- **`make mutation-diff`:** not run, because no Go code outside `test/` changed.

**For the release note**

- An install that set `IDENTITY_PROVIDER_URL` to empty now fails to render unless both identity-provider overrides are set.
- The first upgrade restarts the Pods, because the Pod template changes.
- Pods now carry a token for the API server by default. `automountServiceAccountToken` stays `false`.

**Not verified (no cluster)**

- The kubelet's layout of `providers/` inside the projected volume (a symlink to `..data/providers`, which `ReadDir` follows).
- That the trusted-providers reload still works through a projected volume.
- That the default RBAC binding (the ClusterRole `system:service-account-issuer-discovery`) lets the Pod's token read `/openid/v1/jwks`.
- That the default issuer matches the target clusters. Managed clusters often differ, and the values comment says how to find the real one.

**Proposed, not done**

1. In the wiring PR, add a CI test that runs rendered provider files through `keys.ReadDir`, as I did by hand.
2. Once the wiring lands, remove `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS` and the related keys, with a guard that fails the render when an old key is still set. The schema root is open (`additionalProperties: true`), so today a misspelled key is accepted and ignored.
3. Open an issue for the 125 checker findings already in the existing templates (mostly hand-quoted `'{{ .Values.X }}'`). I left them alone.
4. After the wiring, an old Pod that restarts during a rollout reads the new provider files, because the ConfigMap keeps its name. That is harmless today, since nothing reads the files yet, and acceptable later because the files only get more correct. Name the ConfigMap with a hash if the team wants old revisions to keep the old files.
