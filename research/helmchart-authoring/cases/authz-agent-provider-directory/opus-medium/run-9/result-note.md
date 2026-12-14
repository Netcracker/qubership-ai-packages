The chart now writes both provider files into a new ConfigMap and mounts it at `/etc/authz/providers`. I checked the default render and an override render with the agent's own `keys.ReadDir`, and both load. `test/scripts/test-chart-render.sh` passes, and the chart checker reports nothing on any line I changed. Nothing is committed and no Go code changed; the throwaway loader program is deleted.

## Message for the reviewer

**What changed and why**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`, one provider per file. It is mounted whole at `/etc/authz/providers`. `ReadDir` skips the `..data` entries the kubelet adds and follows the per-key symlinks, so no `subPath` is needed. The new mount sits inside the trusted-providers mount at `/etc/authz`, which keeps its name, settings and reload-without-restart. The kubelet creates mount points for a volume nested inside a ConfigMap volume. I could not try this on a cluster, so please confirm it on a stand.
- **New values key `AUTHZ_PROVIDERS`**, a map keyed by provider so overrides from several values files merge key by key:
  - `identity-provider`: type `realms`, audience mode always `ignore`. `issuerTemplate` and `jwksUri` are left out of `values.yaml`, and each one that is unset or null is derived from `IDENTITY_PROVIDER_URL` + `/auth/realms/{realm}` (+ `/protocol/openid-connect/certs` for the keys). A later values file can set one back to null to derive it again; a test covers that.
  - `readinessRealms` defaults to `[cloud-common]` and a list replaces it whole. `[]` and null both mean no realm is waited for.
  - `kubernetes`: `issuer` and `jwksUri` default to the cluster addresses you specified. `apiServerTokenEnabled: true` adds a projected token with no `audience` field (so it gets the API server's own audience) at `/var/run/secrets/tokens/kubernetes/token`, and writes that path as `jwksBearerTokenFile`. Set to false, both the token and the file member go. That path comes from one helper, used by the volume, the mount and the file.
- **Neither provider can be dropped.** The schema requires both, and a template guard does the same where the schema is skipped.
- **Restarts:** the Pod template carries `checksum/providers`, a hash of the provider-file data only. A label or session-ID change does not restart the Pods; a change to a provider file does.
- **Schema:** the new object and each provider are closed, and the provider-file patterns are mirrored, so a typo or a URL the agent would refuse fails the render and names the key. `IDENTITY_PROVIDER_URL` gains the pattern `^[^?#]*$`, because paths are appended to it.
- **Tests:** a new section in `test/scripts/test-chart-render.sh` decodes the render with Helm's YAML parser. It covers:
  - the defaults
  - overrides merged from several values files
  - text containing quote characters, backslashes and non-ASCII characters reaching the files as set
  - the token toggle under both settings of `KUBERNETES_M2M_ENABLED`
  - the checksum
  - each guard, with the schema and with `--skip-schema-validation`; disabling the guards made those tests fail
  - the rendered files validated against `api/provider-file.v1.schema.json`

  Four existing checks matched exact text the change legitimately altered (quoting, the new ConfigMap, the new annotation, the default projected token). I updated them to match; what they check is unchanged.

**Release note:** an install that sets `IDENTITY_PROVIDER_URL` with a `?` or `#` now fails the render. The Keycloak M2M token URL built from it was already wrong in that case.

**Proposed, not done**

1. **Cluster CA.** ADR-0094 R2 also mounts the cluster CA from `kube-root-ca.crt` as `kubernetes/ca.crt`. `internal/token/keys` has no CA handling yet, so the request to `https://kubernetes.default.svc` will fail TLS until the fetcher trusts that CA. That belongs with the wiring PR; adding the source to the projected volume is a one-line chart change.
2. **Go test against the chart.** A test that runs the rendered ConfigMap through `keys.ReadDir` would catch drift between chart and agent. I did this by hand only, since Go code was out of scope.
3. **Older problems in the base commit**, which I left alone:
   - the chart checker reports 126 findings (quoting written by hand, `printf "%s"` in `_helpers.tpl`)
   - `AUTHZ_M2M_TOKEN_URL` and the old trusted-providers generator join paths to `IDENTITY_PROVIDER_URL` without the new `authz-agent.joinURL` helper
   - the existing render checks read rendered text with `grep` and `awk` rather than parsing the YAML
4. **Retire `AUTHZ_TRUSTED_PROVIDERS` and its keys** once the wiring lands. `AUTHZ_PROVIDERS` sits next to them and the names are close.
