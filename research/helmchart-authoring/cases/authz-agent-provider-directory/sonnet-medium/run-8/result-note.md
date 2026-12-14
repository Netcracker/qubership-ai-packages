The chart now delivers both provider files to `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, including the new provider-file checks, and `helm lint` is clean. I changed no Go code and made no commit. Nothing was tried on a cluster, so the nested mount below is untested.

**Message for the reviewer**

**What changed** (`helm-templates/authz-agent`)
- **Provider files:** a new ConfigMap `<SERVICE_NAME>-providers` (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. It is mounted whole at `/etc/authz/providers`, read-only, as a second mount next to the unchanged trusted-providers mount at `/etc/authz`.
- **`identity-provider`:** the provider is `realms`, with audience `ignore`. The chart derives `issuerTemplate` and `jwksUri` from `IDENTITY_PROVIDER_URL`, joined by a single `joinURL` helper.
  - `AUTHZ_IDENTITY_PROVIDER.{issuerTemplate,jwksUri}` default to null and each overrides only its own member. Because they are maps, they merge across several values files.
  - `IDENTITY_PROVIDER_URL` is `required` only when a derived member needs it.
- **`kubernetes`:** the defaults are the issuer and keys address you specified. `AUTHZ_KUBERNETES_PROVIDER.{issuer,jwksUri}` override them, and `jwksBearerToken` (default true) turns the Pod's token off.
- **Pod token:** when the token is on, the `projected-tokens` volume gets a `kubernetes/token` source whose audience is the effective issuer. That volume is now shared with the M2M token, which keeps its existing source and path. The mount path and the token path each come from one helper, so the mount and the provider file cannot drift apart.
- **Readiness realms:** `AUTHZ_READINESS_REALMS` defaults to `[cloud-common]`. Setting it replaces the list, and `[]` waits for no realm.
- **Restart on change:** the Pod template carries `checksum/providers`. The agent reads these files only at start, so an upgrade that changes one restarts the Pods. The trusted-providers ConfigMap has no checksum, so it still reloads without a restart.
- **Schema and comments:** `values.schema.json` types the new keys with the same URL patterns as `provider-file.v1.schema.json`. I also added `^[^?#]*$` to `IDENTITY_PROVIDER_URL`, since a path now follows it. Comments and descriptions are updated alongside.
- **Not touched:** the trusted-providers ConfigMap, its mount and its settings.

**Tests** (`test/scripts/test-chart-render.sh`)
- **New:** checks for the defaults, each override alone and layered across two values files, `null`, the `required` message, schema refusals that name the key, readiness realms, the token on and off with and without M2M, the mounts, and the checksum.
- **Edited:** the old test "the agent Pod takes the client-credentials Secret" asserted that no `serviceAccountToken` appears. That is no longer true, because the `kubernetes` token is on by default. It now asserts that no `audience: netcracker` appears.
- **Edited:** the M2M mount check now strips quotes, and two label counts accept double quotes, since the new ConfigMap uses `| quote`.
- **Checker:** `check-chart.mjs` reports no finding on the lines I wrote. The findings it still reports sit on existing lines, and I left them alone.

**Risks and proposals I did not act on**
- **Nested mount:** `/etc/authz/providers` is mounted inside the read-only `/etc/authz` ConfigMap mount. I expect this to work, but it needs a check on a real cluster, because runtimes differ on mountpoints inside a read-only ConfigMap volume. The fallback is a projected volume at `/etc/authz` that combines the two ConfigMaps. I did not do that because you asked to keep that mount as it is.
- **Audience of the API server token:** I used the effective `kubernetes` issuer, which matches the API server's default `api-audiences`. A cluster that sets `--api-audiences` to something else needs `jwksBearerToken: false` or a chart value for the audience. I did not add that value.
- **Unused providers ConfigMap:** until the wiring pull request lands, the agent doesn't read these files. The ConfigMap, the token and the checksum are rendered but unused. The checksum also restarts Pods on a provider-file change that nothing reads yet.
- **Upgrades and the null defaults:** the new keys default to `null` or a value, and all behave the same as before for existing values files. An install upgraded with `--reuse-values` has no defaults for the new keys, so it should use `--reset-then-reuse-values`. The release note should say so.
- **Left as it was:** the existing trusted-providers keys (`AUTHZ_IDP_REALMS` and the rest). A later change should retire them once the agent reads the provider files.
