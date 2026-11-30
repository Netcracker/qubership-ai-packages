The chart now writes `identity-provider.json` and `kubernetes.json` into `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and all four resource profiles render. I did not touch Go code, commit anything, or run a cluster.

**What changed**
- **Provider files:** a new ConfigMap, `<service>-providers`, holds both provider files. Both are written in every installation, whether or not `AUTHZ_TRUSTED_PROVIDERS` is set. The rendered JSON matches the shape of `api/examples/provider-file/valid/`, but I did not validate it against the schema.
- **identity-provider:**
  - It is a `realms` provider with audience `ignore`.
  - The issuer template and the keys address are each derived from `IDENTITY_PROVIDER_URL` (`/auth/realms/{realm}` and `.../protocol/openid-connect/certs`), joined through one `joinURL` helper.
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI` override one or both; the one left out stays derived, also across several values files.
  - `AUTHZ_IDP_READINESS_REALMS` defaults to `[cloud-common]`, and a list replaces it whole.
- **kubernetes:** it uses the default issuer and keys address you specified. `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI` override them independently. `AUTHZ_KUBERNETES_TOKEN_ENABLED` (default `true`) controls the Pod's token for the API server. When it is `false`, the token volume and `jwksBearerTokenFile` are both left out.
- **Token mount:** the token path comes from one helper, shared by the provider file and the projected volume. It is projected at `/var/run/secrets/tokens/kubernetes/token` with no audience of its own, so it gets the API server's. When `KUBERNETES_M2M_ENABLED=true`, the `netcracker` token sits in the same projected volume.
- **Restart on change:** the Pod template carries `checksum/provider-files`, a hash of only the provider data. A changed session-id label does not roll the Pods, and a changed provider file does.
- **Schema:** added the new keys, with patterns that require `{realm}` as a whole segment and https for the Kubernetes keys address. `IDENTITY_PROVIDER_URL` now refuses `?` and `#`.
- **Tests:** about 30 new render checks cover the defaults, each override alone, overrides across two values files, the `required` failure message, the token on and off, the mounts and the checksum.

**What a reviewer should look at**
- **The `trusted-providers` volume is now `projected`.** It was a plain `configMap` volume. It has two sources, the existing ConfigMap and the new one, which `items` map to `providers/*.json`. The mount is unchanged: `/etc/authz`, whole, read-only, no `subPath`, so the reload of `trusted-providers.json` works as before. I chose this over a second mount at `/etc/authz/providers`, because a mount nested in a read-only mount usually fails on the runtime's mkdir. I could not test that without a cluster.
- **Empty `IDENTITY_PROVIDER_URL` now always fails.** The chart fails naming the key unless both overrides are set. Before, an install with `AUTHZ_TRUSTED_PROVIDERS` set could leave it empty.
- **The token default changes the default render.** The default Pod now projects the API-server token. Two existing assertions assumed no `serviceAccountToken` in the default render, so I changed them to check for no `audience: netcracker` instead. Two label assertions grepped for single quotes, and I loosened them to accept either quote, because the new template uses `| quote`.
- **`AUTHZ_IDP_REALMS`, `AUTHZ_TRUSTED_PROVIDERS` and the old ConfigMap are untouched.**

**Proposed, not done**
- **Cluster CA:** ADR-0094 names `/var/run/secrets/tokens/kubernetes/ca.crt`. The provider file has no CA member, so I did not mount it. How the agent trusts the API server's TLS is for the wiring pull request to settle.
- **Old Pods on a provider-file change:** until their Pods roll, they see the new files. A container that restarts in one reads the new file, which is harmless while the format is unchanged.
- **Legacy cleanup:** once the wiring lands, drop the `trusted-providers.json` ConfigMap and the `AUTHZ_*` values that feed it.
- **Existing checker findings:** `check-chart.mjs` still reports older findings in `configmap.yaml` and `deployment.yaml`, such as quoted interpolation. I left them alone. It reports none for the new code.
