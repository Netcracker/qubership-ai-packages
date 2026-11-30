**Reviewer message**

**What changed**

The chart now writes the provider files that `keys.ReadDir` will read from `/etc/authz/providers`. The agent does not read them yet, so nothing changes at runtime. No Go code changed and nothing is committed.

- **New ConfigMap `<name>-provider-files`** (`templates/provider-files.yaml`):
  - It holds `identity-provider.json` and `kubernetes.json`, and both are written in every installation.
  - `identity-provider` is a `realms` provider with audience mode `ignore`.
  - The agent reads each file once, at start. A `checksum/provider-files` annotation on the Pod template means an upgrade that changes a file restarts the Pods.
- **New values keys**, both objects, so Helm merges them member by member across several `-f` files:
  - `AUTHZ_IDENTITY_PROVIDER` has `issuerTemplate` and `jwksUri`, both null by default, and `readinessRealms`, default `[cloud-common]`.
    - A null member is derived from `IDENTITY_PROVIDER_URL` through a `joinURL` helper that leaves exactly one slash. The other member is still derived when only one is overridden.
    - `readinessRealms` is a list, so a values file that sets it replaces the whole list.
    - `IDENTITY_PROVIDER_URL` is required only when a member has to be derived. An empty value fails with a message naming the key.
  - `AUTHZ_KUBERNETES_PROVIDER` has `issuer`, `jwksUri` and `jwksBearerToken`.
    - The defaults are the cluster issuer and keys address you specified, and `true` for the token.
    - `false` removes `jwksBearerTokenFile` from the file and the token from the Pod.
- **Schema:**
  - The new keys are typed and listed in `required`. The URL patterns are copied from `api/provider-file.v1.schema.json`, so a bad override fails the render naming the key.
  - `IDENTITY_PROVIDER_URL` also got `^[^?#]*$`, because a path is now appended to it.
- **Deployment:**
  - The Pod gets a `kubernetes/token` source with no audience, so it carries the API server's. It lives in the existing `projected-tokens` volume at `/var/run/secrets/tokens`, and the volume now renders when either M2M or the token is on.
  - A single `authz-agent.tokensDir` helper feeds both the mount and the path in the file.
- **Tests:** `test/scripts/test-chart-render.sh` now covers:
  - the defaults, each override and a two-file merge;
  - the `IDENTITY_PROVIDER_URL` guard;
  - the mounts, the token toggle and the checksum change.

  The script passes, `helm lint` passes with all four resource profiles, and `check-chart.mjs` reports nothing on the lines I wrote. It still reports findings on lines I did not touch, and I left those alone.

**Decision for you: the mount**

- `/etc/authz` is now a projected volume instead of a plain ConfigMap volume. It combines the unchanged `trusted-providers` ConfigMap, whose `trusted-providers.json` stays at `/etc/authz/trusted-providers.json`, with the new one under `providers/`.
- I did this because a second mount at `/etc/authz/providers` would sit inside a read-only ConfigMap mount, where the runtime has no directory to mount onto.
- It is still a whole-directory mount, so kubelet updates and the agent's reload keep working.
- The `trusted-providers` ConfigMap, its settings and the legacy values are untouched.
- I could only render here. Please confirm on a real cluster that the projected layout updates in place.

**Changes to existing tests**

- Two assertions in the existing test script had to change. The token check read the first `path:`, and the "no token" check matched `serviceAccountToken`. Both now match what they meant.
- The label checks now accept `"` as well as `'` around the value, because I wrote the new ConfigMap's labels through `quote`, as the skill requires.
- The old labels still use hand-written quotes. I did not rewrite them.

**Proposed, not done**

- `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, `AUTHZ_JWKS_BOOTSTRAP_REQUIRED`, `AUTHZ_TRUSTED_PROVIDERS_FILE`, the legacy ConfigMap and the legacy helper stay until the wiring PR, which should remove them.
  - The release note should say that removing them breaks values files that still set them, and that `--reuse-values` users need `--reset-then-reuse-values`.
- The legacy ConfigMap still requires `IDENTITY_PROVIDER_URL` while `AUTHZ_TRUSTED_PROVIDERS` is empty. So an install that overrides both identity-provider members still has to set the URL until then.
- Token rotation: the projected API-server token expires after 600 s and kubelet rotates the file. The wiring PR must make the agent re-read `jwksBearerTokenFile` on each keys request.
