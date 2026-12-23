I've changed the chart to write both provider files into `/etc/authz/providers`. The render tests pass, and the agent's own `keys.ReadDir` accepts the files the chart renders. Nothing has been run on a cluster, and nothing is committed.

**Message for the reviewer**

**What changed** (`helm-templates/authz-agent`, `test/scripts/test-chart-render.sh`)

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`): it holds `identity-provider.json` and `kubernetes.json`, one provider per file, each with `$schema`. Every install writes both, and no value can leave either out.
- **identity-provider** is a `realms` provider whose audience mode is always `ignore`. The issuer template defaults to `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and the address of the keys to `…/auth/realms/{realm}/protocol/openid-connect/certs`. `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `AUTHZ_IDENTITY_PROVIDER_JWKS_URI` override them one at a time; the one left unset is still derived from the URL, not from the other override. `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`; `[]` or null waits for no realm.
- **kubernetes**: `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI` default to the two in-cluster addresses. `AUTHZ_KUBERNETES_JWKS_BEARER_TOKEN_ENABLED` (true by default) controls the Pod's token for the API server. That token is projected at `/var/run/secrets/tokens/kubernetes/token` with the API server's own audience. When `KUBERNETES_M2M_ENABLED` is on, it shares one projected volume with the netcracker token. The mount path, the projected path and `jwksBearerTokenFile` all come from one helper.
- **Why the keys are flat and default to null**: they follow the chart's existing UPPER_SNAKE style, so they merge key by key across several values files. A null in an operator's file restores the default rather than dropping a member.
- **How the files reach `/etc/authz/providers`**: the `trusted-providers` volume at `/etc/authz` is now a **projected** volume. It holds the trusted-providers ConfigMap whole, plus the provider files under `providers/`. I did this instead of a second volume mounted at `/etc/authz/providers`, because the container runtime would have to create that mount point inside a read-only mount. The trusted-providers ConfigMap keeps its name, content, path and reload without restart.
- **Restart on change**: the Pod template carries `checksum/providers`, a hash of the new ConfigMap only. A provider change rolls the Pods; an edit to trusted-providers still does not.
- **Schema**: the new keys get the URL and realm rules of `api/provider-file.v1.schema.json`, and admit null.
- **Guard**: `IDENTITY_PROVIDER_URL` is required unless both identity-provider overrides are set.
- **Tests**: I added 45 render checks. They decode each render with Helm's parser and cover:
  - the default files exactly
  - each override on its own, and overrides merged from two values files
  - null and wrong-type values, and the schema refusals
  - an issuer template with quotes, a backslash and a colon, which reaches the file as set
  - all four token-mode combinations and the `/etc/authz` volume
  - the checksum, and the guard's message

  I also fixed four existing checks that matched the old layout or single-quoted labels.
- **Checks run**:
  - `test-chart-render.sh`: all 182 checks pass.
  - `helm lint`: clean. It caught a schema clause that refused the nulls in `values.yaml`, which is now fixed.
  - `check-chart.mjs`: no new findings. The 130 lines already on the base are not touched.
  - `keys.ReadDir` on rendered files: accepted for the default, the two-values-file merge and the null cases. I injected a throwaway test with `go test -overlay`, so no Go file in the tree changed.
  - `lint-images-and-charts.sh --lint-only` stopped early because `authz-test-stand/files` is missing, so I ran `helm lint` on this chart directly.

**For the release note**
- Every Pod now holds a token for the API server by default. The default `system:service-account-issuer-discovery` binding should let it read `/openid/v1/jwks`, but I have not checked this on a cluster, and in particular not on OpenShift.
- An upgrade restarts the Pods, because the volume at `/etc/authz` and the Pod template change.
- `IDENTITY_PROVIDER_URL` must now be an http(s) URL with no query, fragment or `{}`, and it is required even when `AUTHZ_TRUSTED_PROVIDERS` is set, unless both identity-provider overrides are set.

**Proposed, not done**
- Check on a real cluster that `/etc/authz/providers` lists only the two files, and that the API server accepts the projected token.
- Once the wiring lands: remove the trusted-providers ConfigMap with its `AUTHZ_IDP_REALMS`/`AUTHZ_TRUSTED_PROVIDERS*`/bootstrap keys, using a guard that fails on the removed keys. Then drop the note in `values.yaml` that the new keys have no effect yet.
- Build `AUTHZ_M2M_TOKEN_URL` with the new `authz-agent.joinURL` helper; today a trailing slash on `IDENTITY_PROVIDER_URL` doubles the slash there.
- Add a CI step that runs `keys.ReadDir` on the rendered files, as I did by hand.
- Close the schema root or add a guard for misspelled keys; that is an existing gap.
- Fix or record the existing `check-chart.mjs` findings.
