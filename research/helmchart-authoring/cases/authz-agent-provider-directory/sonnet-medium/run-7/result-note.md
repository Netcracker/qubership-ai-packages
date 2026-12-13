The chart now writes `identity-provider.json` and `kubernetes.json` under `/etc/authz/providers` in every installation. `test/scripts/test-chart-render.sh` passes, all four resource profiles still render, and `check-chart.mjs` reports no findings beyond the base commit's. Nothing is committed, and no Go code changed.

**Message for the reviewer**

**What changed**
- **Where the files come from:** the two files are new keys in the existing `<name>-trusted-providers` ConfigMap, each rendered as one JSON string. The volume now lists `items`, so the files appear at `providers/…` inside the existing `/etc/authz` mount. The ConfigMap name, the mount, the `trusted-providers.json` key, and `AUTHZ_TRUSTED_PROVIDERS*` are untouched.
- **identity-provider:** it is a `realms` provider with audience `ignore`. The issuer template and the keys address are derived from `IDENTITY_PROVIDER_URL`, with the slash handled by a shared join helper. `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI_TEMPLATE` default to null and override independently, also across several values files. Whichever one is left null stays derived. `IDENTITY_PROVIDER_URL` is required only when one of the two needs deriving.
- **Readiness realms:** `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a values file replaces it as a whole list.
- **kubernetes:** `KUBERNETES_PROVIDER_ISSUER` and `KUBERNETES_PROVIDER_JWKS_URI` carry the defaults you specified and override independently. `KUBERNETES_PROVIDER_JWKS_TOKEN_ENABLED` defaults to true.
- **Token for the API server:** it is a new projected `kubernetes/token` source with no audience, so it carries the API server's own. It shares the `projected-tokens` volume with the M2M token. The volume and its mount now render when either token is on. `jwksBearerTokenFile` is written only when the token is on, and its path comes from one helper.
- **Restarts:** the Pod template carries `checksum/provider-files`, a hash of the two provider files only. I did not hash the whole ConfigMap, because live edits to `trusted-providers.json` must still reload without a restart.
- **Schema:** the new keys are in `values.schema.json`, using the patterns from `provider-file.v1.schema.json`. `IDENTITY_PROVIDER_URL` now refuses `?` and `#`.
- **Tests:** I added render tests to `test/scripts/test-chart-render.sh` and adjusted two existing M2M assertions. The first `path:` in the Deployment is now the ConfigMap item, and the default Pod now projects a `serviceAccountToken`.

**Behaviour to be aware of**
- **Derivation source:** overriding only the issuer template does not move the keys address. The keys address still comes from `IDENTITY_PROVIDER_URL`, as the decision says.
- **Default Pod:** a default Pod now has a projected token volume. With `KUBERNETES_M2M_ENABLED=false` it still mounts `client-credentials`, but it also mounts `projected-tokens`.
- **Pods roll once:** the first upgrade changes the Pod template and rolls the Pods once.
- **Unchanged guard:** the existing `IDENTITY_PROVIDER_URL` guard for the generated list still fails when the URL is empty and `AUTHZ_TRUSTED_PROVIDERS` is unset. Both new overrides therefore avoid needing the URL only when `AUTHZ_TRUSTED_PROVIDERS` is set.

**Proposed, not done**
- **Wiring:** when the agent reads the providers, drop the old generated trusted-providers list and the `AUTHZ_IDP_REALMS` and `AUTHZ_JWKS_BOOTSTRAP_REQUIRED` handling. Move readiness onto `IDENTITY_PROVIDER_READINESS_REALMS`.
- **Release note:** a note for the new keys is probably due. Anyone who upgrades with `--reuse-values` needs `--reset-then-reuse-values`, because the new keys have no defaults under `--reuse-values`.
- **Existing findings:** the 126 findings `check-chart.mjs` already reports on the base commit are untouched.
