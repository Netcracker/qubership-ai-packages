**For the reviewer**

The chart now writes `identity-provider.json` and `kubernetes.json` into a new `<SERVICE_NAME>-providers` ConfigMap. They reach `/etc/authz/providers/` in the Pod. I validated both default renders and the override renders against `api/provider-file.v1.schema.json`. `test/scripts/test-chart-render.sh` passes, and `check-chart.mjs` reports nothing on the lines I wrote. I haven't run it on a cluster. I changed no Go code and made no commit.

**What changed**
- **Provider files:** both are written on every install.
  - `identity-provider` is a `realms` provider with `audience: ignore`. `issuerTemplate` and `jwksUri` are derived from `IDENTITY_PROVIDER_URL` when unset, and each is derived on its own. Two values files can each set one, and the other stays derived. A trailing slash on the URL is absorbed by a join helper.
  - `kubernetes` trusts `https://kubernetes.default.svc.cluster.local` and loads keys from `https://kubernetes.default.svc/openid/v1/jwks`. It sets `jwksBearerTokenFile` to `/var/run/secrets/tokens/kubernetes/token`.
- **New values:** `AUTHZ_PROVIDER_IDENTITY_PROVIDER` (`issuerTemplate`, `jwksUri`, `readinessRealms`, default `[cloud-common]`) and `AUTHZ_PROVIDER_KUBERNETES` (`issuer`, `jwksUri`, `jwksBearerToken`, default `true`).
  - They are maps, so values files merge member by member. Setting a member to `null` falls back to its default.
  - The schema refuses the values the agent would refuse at start: an `http` keys address for `kubernetes`, a `{realm}` that isn't a whole path segment, and unknown members.
- **Mounts:** the `trusted-providers` volume is now a `projected` volume, still mounted at `/etc/authz`. Its first source is the unchanged `-trusted-providers` ConfigMap. Its second source is the new ConfigMap, placed at `providers/*.json` through `items`. There is no `subPath`, so live reload of the old file still works.
- **Token:** the `kubernetes/token` source has no audience, so the API server's default applies. It is added to the `projected-tokens` volume, which now exists when either the M2M token or this token is wanted. The M2M source is unchanged. `jwksBearerToken: false` drops the source, and the volume is dropped too unless M2M needs it. One helper supplies the mount directory to both the mount and the file path.
- **Restarts:** the Pod template carries `checksum/providers`, a hash of the providers ConfigMap, which holds no secret. A change to a provider file rolls the Pods, and an unrelated change doesn't.
- **Tests:** I added provider-file cases to `test/scripts/test-chart-render.sh`: defaults, layered values files, nulls, schema refusals, mounts, token on and off, and the checksum.
- **Existing assertions I edited (3):**
  - The M2M token check now reads the `netcracker` source, because a default install has a `serviceAccountToken` now.
  - The client-credentials check looks for `audience: netcracker` instead of any `serviceAccountToken`.
  - The label counts accept double quotes, since the skill asks for `quote`.

**Things to check**
- **Nested mount:** I chose a projected volume over a second mount at `/etc/authz/providers`. A mount point inside a read-only ConfigMap volume is the likely failure, but I couldn't try it without a cluster. Please confirm on a real cluster that `ReadDir` sees both files. It skips dot entries and follows symlinks, so the layout should work.
- **`IDENTITY_PROVIDER_URL`:** the `identity-provider` file now needs this URL on every install, and I added a schema pattern that rejects `?`, `#`, braces and whitespace. An install with an explicit `AUTHZ_TRUSTED_PROVIDERS` and an empty URL used to render, and now fails. Nobody should set it that way, but it deserves a release note.
- **Other `check-chart.mjs` findings:** the many in `deployment.yaml`, `configmap.yaml` and `_helpers.tpl` existed before and I left them alone.

**Proposed, not done**
- Remove the trusted-providers ConfigMap, the `AUTHZ_TRUSTED_PROVIDERS*` and `AUTHZ_IDP_REALMS` values, and the projected-volume workaround in the PR that wires `keys.ReadDir` in.
- Add a release note for the `IDENTITY_PROVIDER_URL` change.
- Add `description` text to the `jwksBearerToken` and `readinessRealms` schema entries naming the symptom of a wrong value. Only `values.yaml` has it now.
