**Message for the reviewer**

The chart now delivers the two provider files to `/etc/authz/providers`. Nothing is committed and I changed no Go code. `test/scripts/test-chart-render.sh` passes. I also rendered the files with the default values and with the token off, and loaded each set through `keys.ReadDir` using a throwaway program, which I deleted. Both sets loaded (2 providers, no error).

**What changed** (all under `helm-templates/authz-agent` except the test script)
- **New ConfigMap `<SERVICE_NAME>-providers`** in `templates/configmap.yaml`. It is rendered in every installation and holds `identity-provider.json` and `kubernetes.json`, built by two helpers in `_helpers.tpl`. No value leaves either provider out.
- **`identity-provider`** is a `realms` provider with audience `ignore`.
  - The issuer template defaults to `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}`.
  - The keys address defaults to `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}/protocol/openid-connect/certs`.
  - Overrides are two separate empty-by-default scalars, `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI`. Each is derived when empty, so setting one leaves the other derived, also across several values files.
  - `IDENTITY_PROVIDER_URL` is required only when one of the two is still derived.
- **`kubernetes`** trusts `https://kubernetes.default.svc.cluster.local` and loads keys from `https://kubernetes.default.svc/openid/v1/jwks`. It has `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI`, with the same behaviour. `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` is true by default and adds `jwksBearerTokenFile`. When it is false, the member is omitted.
- **Readiness realms** come from `AUTHZ_IDP_READINESS_REALMS`, default `[cloud-common]`. A list in the values replaces it.
- **Deployment** (`templates/deployment.yaml`):
  - The `providers` ConfigMap is mounted read-only at `/etc/authz/providers`.
  - The `projected-tokens` volume now holds `netcracker/token` when `KUBERNETES_M2M_ENABLED` is true and `kubernetes/token` when the new value is true. It uses the API server's own audience, and both share the mount at `/var/run/secrets/tokens`.
  - A `checksum/providers` annotation on the Pod template restarts the Pods when an upgrade changes a provider file.
- **`values.yaml` and `values.schema.json`** document and describe the new values.
- **Test script:** I added checks for the derivation, each override, the readiness list, the Kubernetes defaults and token switch, and the checksum. I also changed one existing assertion. It required that a default render had no `serviceAccountToken`, which the default Kubernetes token now makes false. It now checks that the `netcracker/token` path is absent.

**Left as it was:** the trusted-providers ConfigMap, its mount at `/etc/authz`, its values, and `AUTHZ_IDP_REALMS`. The agent still reads that file and reloads it without a restart.

**Not tested:** I could not test mounting on a cluster. I nested the `/etc/authz/providers` mount inside the `/etc/authz` ConfigMap mount, so the directory holds only provider files, as `ReadDir` requires. Nested mounts under a ConfigMap volume normally work, but please confirm on a real cluster.

**Proposals I did not carry out**
- When the wiring pull request lands, remove `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, the `trusted-providers` ConfigMap, and the old `trusted-providers.json` mount, along with the checks that cover them.
- Decide whether `jwksBearerTokenFile` should be configurable. It is fixed at `/var/run/secrets/tokens/kubernetes/token` because the chart mounts the token there.
