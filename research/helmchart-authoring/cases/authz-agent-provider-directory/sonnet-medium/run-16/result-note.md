The chart now writes `identity-provider.json` and `kubernetes.json` into a new ConfigMap, `<SERVICE_NAME>-providers`, and mounts it at `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and `check-chart.mjs` reports nothing the base commit lacked. Nothing is committed, and no Go code changed.

## What changed (`helm-templates/authz-agent`)
- **New ConfigMap, `providers-configmap.yaml`.** It holds one file per provider. The default render of both files equals `api/examples/provider-file/valid/identity-provider.json` and `kubernetes.json`. Both providers are written whatever the values say. The Deployment mounts the ConfigMap as a directory, not through `subPath`, because `ReadDir` skips `..data` entries and follows symlinks.
- **Trusted-providers ConfigMap untouched.** It stays at `/etc/authz`, with the same settings and reload behavior.
- **`identity-provider`.**
  - It is a `realms` provider with audience `ignore`.
  - The issuer template and the address of the keys are derived from `IDENTITY_PROVIDER_URL`: `<base>/auth/realms/{realm}` and `<base>/auth/realms/{realm}/protocol/openid-connect/certs`. A trailing slash on the base is absorbed.
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI` default to `null`. Each overrides alone, and the other is still derived, also across several values files.
  - `IDENTITY_PROVIDER_URL` is required only when one of the two has to be derived.
  - `AUTHZ_IDP_READINESS_REALMS` defaults to `[cloud-common]`, and a later values file replaces the whole list.
- **`kubernetes`.**
  - `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI` override like the identity provider's keys. When left unset they give `https://kubernetes.default.svc.cluster.local` and `https://kubernetes.default.svc/openid/v1/jwks`.
  - `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` defaults to `true`. It adds a projected `kubernetes/token` to the `projected-tokens` volume, with the API server's default audience. The file names `/var/run/secrets/tokens/kubernetes/token`. `false` drops both the token and `jwksBearerTokenFile`.
  - The `projected-tokens` volume now renders when either the M2M token or this token is on. The `client-credentials` Secret still depends only on `KUBERNETES_M2M_ENABLED`. The mount path and the token path each come from one helper.
- **Restart on change.** The Pod template carries `checksum/providers`, a hash of the providers ConfigMap only. A provider change rolls the Pods, and a change to the trusted providers does not.
- **Schema and docs.** `values.schema.json` and `values.yaml` have entries for the new keys. The patterns follow the provider-file schema, so a bad value fails at render naming the key. I also gave `IDENTITY_PROVIDER_URL` a pattern that refuses `?`, `#`, `{`, `}` and spaces.

## Tests (`test/scripts/test-chart-render.sh`)
- **New checks.** They cover the example equality, the derivation, each override alone and across two values files, `null`, readiness realms, the token on and off with and without M2M, the mounts, the checksum, both guards, and the schema errors.
- **Two existing tests changed.** The default render now has a `serviceAccountToken` in it, so "client-credentials without M2M" tests for `audience: netcracker` instead. The label counting greps accept either quote style, because the new ConfigMap uses `quote`. I also adjusted the expected mount path in the projected-token test, which `quote` now renders in double quotes.

## For the reviewer
- **Nested mount, unverified.** `/etc/authz/providers` sits inside the read-only `/etc/authz` ConfigMap mount. A ConfigMap key cannot contain `/`, so a second volume is the only way to reach that path. I expect it to work, but there is no cluster here, so please try it on one.
- **Upgrade with `--reuse-values`.** The release note should say to use `--reset-then-reuse-values`. The old release has no `AUTHZ_IDP_READINESS_REALMS`, and the render fails naming it.
- **Not done: validating the rendered files against the schema.** The comparison with the valid examples and the schema patterns catch most mistakes. I'd add a Go test that validates the rendered files against `api/provider-file.v1.schema.json`, but you asked me not to touch Go.
- **Not done: the old trusted-providers machinery.** When the wiring lands, `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, the trusted-providers ConfigMap and the related env vars can go.
