**Message for the reviewer**

The chart now delivers `identity-provider.json` and `kubernetes.json` to `/etc/authz/providers`, in every installation. I changed no Go code and did not commit. `test/scripts/test-chart-render.sh` passes and `helm lint` is clean. I also ran the rendered files through `keys.ReadDir`, using a throwaway test file that I deleted afterwards. The default render and two layered-override renders all parsed.

**What changed (`helm-templates/authz-agent`)**
- **New ConfigMap `<name>-providers`** (`templates/providers-configmap.yaml`) holds the two files. The helpers in `_helpers.tpl` build them from a dict and `toPrettyJson`, so a value cannot break the JSON.
- **`identity-provider`** is a `realms` provider with audience `ignore`.
  - The issuer template defaults to `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}`, and the keys address to `.../protocol/openid-connect/certs`.
  - `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` each override only their own member. The other one is still derived.
  - `IDENTITY_PROVIDER_URL` is only required if one of them is left to derive.
- **`kubernetes`** uses the issuer and keys address you gave. `KUBERNETES_ISSUER` and `KUBERNETES_JWKS_URI` override one each.
- **Layered values files:** the override keys are flat and have no default in `values.yaml`. Helm merges maps deeply, so I used flat keys; each file's overrides survive layering, and `values.yaml` only shows them commented.
- **`KUBERNETES_JWKS_TOKEN_ENABLED`** defaults to `true`.
  - On: the Pod gets a projected token at `/var/run/secrets/tokens/kubernetes/token`, with no audience so the API server applies its own. The provider's `jwksBearerTokenFile` points at it.
  - Off: both the token and `jwksBearerTokenFile` are left out.
  - The existing `projected-tokens` volume now holds the `netcracker` token only under `KUBERNETES_M2M_ENABLED`, and the Kubernetes token when it is on. The volume is dropped when neither applies.
- **`AUTHZ_READINESS_REALMS`** defaults to `[cloud-common]`. A list set in values replaces it. An empty list omits `readinessRealms`.
- **Restart on upgrade:** the Pod template carries `checksum/providers`, a hash of the two files' content. It does not hash the whole manifest, because the session-id label changes on every deploy and would restart the Pods each time. A changed provider file does change the hash.
- **Schema and tests:** I added the new keys to `values.schema.json`. In `test/scripts/test-chart-render.sh` I added checks for the default files, two-file layering, the token off, and the checksum. I adjusted three existing checks that assumed no `serviceAccountToken` by default or that the Pod template ended at its labels.

**A deviation to look at: the `/etc/authz` volume**
The `trusted-providers` volume is now a `projected` volume with two ConfigMap sources instead of a plain `configMap` volume. The `trusted-providers` ConfigMap, its mount path, `readOnly`, and the lack of `subPath` are unchanged, and the agent still reads and reloads `trusted-providers.json` as before. I did this because a second volume mounted at `/etc/authz/providers` would need its mount point created inside a read-only mount, and I could not test that without a cluster. I have not tried this on a cluster. If you prefer the nested mount, it is a small change.

**Proposed, not done**
- **Wiring:** the later wiring PR needs to read `/etc/authz/providers` and decide what happens to `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS`, and the reload settings. I left them as they are.
- **Value checks:** the values are not checked at render time beyond type, so a bad issuer template fails when the agent starts and calls `ReadDir`. A `helm` check for `{realm}` or an `https` keys address for `kubernetes` is possible; I left it to `ReadDir`.
- **Token lifetime:** I set the Kubernetes token to 3600 seconds, and the kubelet rotates it. The file is read on every request.
- **RBAC:** the Pod's ServiceAccount needs no extra role as long as the cluster's default binding for the OIDC discovery endpoint covers all service accounts. I could not verify that without a cluster.
