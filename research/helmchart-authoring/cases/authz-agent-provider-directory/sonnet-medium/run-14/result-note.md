The chart now writes `identity-provider.json` and `kubernetes.json` into `/etc/authz/providers` in every installation. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and both rendered files validate against `api/provider-file.v1.schema.json`. `check-chart.mjs` reports nothing on the lines I added. It still reports the 126 findings the base commit already has, and I left those alone. I changed no Go code and did not commit, so `make mutation-diff` doesn't apply.

## Reviewer message

**What changed (`helm-templates/authz-agent`)**
- **New `templates/provider-files.yaml`:** a ConfigMap `<SERVICE_NAME>-provider-files` with the two files as JSON.
- **Identity provider:** `identity-provider` is a `realms` provider with audience `ignore`. The issuer template and the keys address are each derived from `IDENTITY_PROVIDER_URL` through a one-slash join helper. Each one is derived independently when the values leave it out.
- **Kubernetes provider:** `kubernetes` trusts `https://kubernetes.default.svc.cluster.local`. It loads its keys from `https://kubernetes.default.svc/openid/v1/jwks`, with `jwksBearerTokenFile` set to `/var/run/secrets/tokens/kubernetes/token`.
- **Values:** a new top-level map `AUTHZ_PROVIDER_FILES` holds the overrides. Because it is a map, overrides merge across several values files.
  - `identityProvider.issuerTemplate` and `identityProvider.jwksUri` default to null, which means derived.
  - `identityProvider.readinessRealms` defaults to `[cloud-common]`. A list replaces it whole, and `[]` waits for no realm.
  - `kubernetes.issuer` and `kubernetes.jwksUri` default to null, which means the defaults above.
  - `kubernetes.jwksBearerToken` defaults to true. False turns the token off.
  - A null always means the default.
- **Schema:** `values.schema.json` types each new key, with patterns copied from the API schema. I added `^[^?#{}]*$` to `IDENTITY_PROVIDER_URL`, because it is now joined with a path and must hold no `{realm}` placeholder.
- **Token:** `deployment.yaml` adds a projected token `kubernetes/token` with no audience, so it is issued for the API server. It shares the `projected-tokens` volume with the `netcracker` token when `KUBERNETES_M2M_ENABLED` is true. The mount directory and token path each come from one helper, so the file member and the mount can't drift.
- **Restart on upgrade:** a `checksum/provider-files` annotation hashes only the new ConfigMap. An edit to the trusted-providers ConfigMap or `AUTHZ_IDP_REALMS` doesn't restart Pods, and a test covers this.
- **Tests:** `test/scripts/test-chart-render.sh` gets new checks. They decode each file with `jq` and check:
  - the defaults and the overrides, including across two values files;
  - the null cases;
  - both guards, with message text asserted;
  - the schema refusal;
  - the token volume in each mode;
  - the checksum.

  I also adjusted four assertions that depended on the old rendering.

**One deviation to check:** I changed the `trusted-providers` volume from a ConfigMap volume to a projected volume. It has the same name, the same `/etc/authz` directory mount with no `subPath`, and the same ConfigMap source. A second mount at `/etc/authz/providers` inside the read-only ConfigMap mount may fail to create its mount point. The projected volume lets one directory mount carry `trusted-providers.json` and `providers/*.json`, and it still reloads through `..data`. I couldn't run this without a cluster, so please confirm on a real one.

**Behaviour changes**
- Every installation now gets a projected API-server token, even with `KUBERNETES_M2M_ENABLED` false. `automountServiceAccountToken: false` is unchanged.
- The Pod template gains an annotation, so the first upgrade rolls the Pods.
- `--reuse-values` upgrades don't see the new defaults, so the release note should say to use `--reset-then-reuse-values`.

**Proposed, not done**
- ADR-0094 lists the cluster CA at `/var/run/secrets/tokens/kubernetes/ca.crt` next to the token, and the provider-file schema has no member for it. Adding a `kube-root-ca.crt` source to the projected volume would deliver it. I held back because you didn't ask for it and I don't know how the agent will find it.
- I'd also add the release note and a README entry for `AUTHZ_PROVIDER_FILES`.
