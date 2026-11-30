The chart now writes both provider files and mounts them under `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes with my new checks. I rendered both files for a default install and for token-off with no readiness realms, and `keys.ReadDir` accepted each render. I used a temporary Go test file for that, which I deleted. Nothing is committed, and I changed no Go code, so I didn't run `make mutation-diff`.

**What changed** (`helm-templates/authz-agent`)
- **Provider files:** a new `templates/providers-configmap.yaml` makes the ConfigMap `<SERVICE_NAME>-providers`, with `identity-provider.json` and `kubernetes.json`. Both are written in every installation.
- **`identity-provider`:**
  - It is a `realms` provider with `audience.mode: ignore`.
  - With no other value, the issuer template is `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and the keys are at `.../protocol/openid-connect/certs`.
  - `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` default to `''`, and each is derived on its own when empty. Overriding one keeps the other derived, also across several values files.
  - A single helper (`authz-agent.joinURL`) joins a URL and a path, so a trailing slash on `IDENTITY_PROVIDER_URL` leaves one slash.
- **Readiness realms:** `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a values file replaces the list. An empty list leaves `readinessRealms` out of the file.
- **`kubernetes`:**
  - `KUBERNETES_PROVIDER_ISSUER` and `KUBERNETES_PROVIDER_JWKS_URI` default to the addresses you specified.
  - `KUBERNETES_PROVIDER_JWKS_TOKEN_ENABLED` defaults to `true` and turns the token off when `false`.
  - With the token on, the Pod gets a `kube-api-token` volume with a projected `serviceAccountToken` for the API server's own audience. It is mounted at `/var/run/secrets/authz/kube-api`, and `jwksBearerTokenFile` points at it. One helper supplies that path to both the mount and the file.
- **Upgrades:** the Pod template carries `checksum/providers`, a hash of the providers ConfigMap only. A change to a provider file restarts the Pods, and a change to the trusted-providers ConfigMap does not.
- **Guards:**
  - A `{realm}` missing from either override fails the render naming the key.
  - An unset `KUBERNETES_PROVIDER_ISSUER`, `KUBERNETES_PROVIDER_JWKS_URI` or `IDENTITY_PROVIDER_URL` fails the render naming the key.
  - The schema types the new keys and restricts the address keys with patterns.
  - `IDENTITY_PROVIDER_URL` now has the pattern `^[^?#]*$`, so a value with a query or fragment is rejected at render.
- **Tests:** I added render checks for the defaults, overrides across files, the token toggle, the checksum and every guard. I also loosened two label-count assertions in the script to accept either quote style, because my new ConfigMap uses `| quote`.

**Please check**
1. I changed the `trusted-providers` volume from a plain `configMap` to a `projected` volume. It combines the same ConfigMap with the providers ConfigMap, whose files land at `providers/*.json`.
   - **Why:** a second mount at `/etc/authz/providers` would nest inside a read-only ConfigMap mount, which some runtimes refuse.
   - **Unchanged:** the mount path, the whole-directory mount with no `subPath`, the file name and the ConfigMap's content. The file is still replaced atomically when the ConfigMap changes.
   - **Not run:** there is no cluster here, so I haven't run a live reload on a projected volume.
2. `ReadDir` rejects any entry in the directory that doesn't end in `.json`, apart from names starting with `.`. Projected and ConfigMap volumes add only dot-prefixed entries, so this works. A later change that puts another file there will break the agent's start.

**Proposed, not done**
- Two existing lines build `IDENTITY_PROVIDER_URL + "/auth/realms/..."` without the join helper: `AUTHZ_M2M_TOKEN_URL` in `deployment.yaml` and the generated issuers in `authz-agent.trustedProviders`.
- `check-chart.mjs` still reports about 130 findings on lines I didn't touch, mostly `'{{ ... }}'` quoting. None remain on lines I wrote. I left them for a separate change.
- When the wiring lands, the old `AUTHZ_TRUSTED_PROVIDERS*` keys and the trusted-providers ConfigMap will need to go. That is a removal of values keys and needs a release note.
