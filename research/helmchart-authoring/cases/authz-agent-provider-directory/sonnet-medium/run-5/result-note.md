The chart now writes both provider files and mounts them at `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, and `helm lint` is clean for all four resource profiles. The default and several overridden files also validate against `api/provider-file.v1.schema.json`, which I checked with a one-off Python script, not a test in the repo. I changed no Go code and made no commit.

**What changed**
- **`templates/provider-files-configmap.yaml`** is new. It creates the ConfigMap `<SERVICE_NAME>-providers` with `identity-provider.json` and `kubernetes.json`. Both are written on every install, and no value removes either.
- **`identity-provider`** is a `realms` provider with audience mode `ignore`. Its issuer template and keys address derive from `IDENTITY_PROVIDER_URL`, each independently. The keys address derives from the URL even when only the issuer template is overridden, so an issuer set to a gateway address does not move the fetch address.
- **New values keys** are `IDENTITY_PROVIDER_ISSUER_TEMPLATE`, `IDENTITY_PROVIDER_JWKS_URI`, `IDENTITY_PROVIDER_READINESS_REALMS`, `KUBERNETES_PROVIDER_ISSUER`, `KUBERNETES_PROVIDER_JWKS_URI` and `KUBERNETES_PROVIDER_TOKEN_ENABLED`.
  - They are flat scalars rather than a nested provider map, so values files layered on each other override one key without repeating the rest. The two keys `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` default to null, as do the two `KUBERNETES_PROVIDER_ISSUER`/`KUBERNETES_PROVIDER_JWKS_URI` keys, and the templates compute the defaults.
  - `KUBERNETES_PROVIDER_TOKEN_ENABLED` defaults to true. A null in any of these keys falls back to the default, which also keeps `--reuse-values` upgrades working.
  - `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a later values file replaces the list whole.
- **`kubernetes` provider:** `jwksBearerTokenFile` comes from the same helpers as the `projected-tokens` mount path and the token's source path. The Pod now gets a projected API-server token at `/var/run/secrets/tokens/kubernetes/token`, with no audience of its own, so it takes the API server's default. It sits beside the M2M token when `KUBERNETES_M2M_ENABLED` is true. With the toggle off and M2M off, the Pod has no `projected-tokens` volume.
- **`/etc/authz`** is now one projected volume that holds the unchanged trusted-providers ConfigMap and the provider files under `providers/`. A second mount at `/etc/authz/providers` would have needed the runtime to create that directory inside the read-only first mount. The mount path and the trusted-providers file are unchanged, and it is still a whole-directory mount, so reload without restart still works.
- **Restart on upgrade:** the Pod template carries `checksum/provider-files`, a hash of the new ConfigMap only. Editing the trusted-providers file does not roll the Pods.
- **`values.schema.json`:** the new keys have URL patterns that match the provider-file schema. `IDENTITY_PROVIDER_URL` is now restricted to http(s) with no query, fragment or braces, and may be empty.
- **`test/scripts/test-chart-render.sh`:** it covers defaults, each override alone and from two values files, the readiness list, the token toggle and the null cases. It also covers the empty-URL guard, with and without the schema, the volume and mount layout, the checksum, and schema rejections.
- **Changes to existing tests:** I loosened three existing checks that expected hand-written single quotes, so they now accept `quote`'s double quotes. One check looked for `serviceAccountToken` in the default render, which is now there for the API-server token, so I changed it to look for the netcracker token.
- **`check-chart.mjs`:** it reports no findings in the new template or helpers. Findings in `deployment.yaml` fell from 43 to 42, and the rest were already there.

**For the release note**
- **Stricter `IDENTITY_PROVIDER_URL`:** an install whose URL has a query, a fragment, braces or a non-http(s) scheme now fails the schema. Those URLs already produced a broken issuer.
- **Empty `IDENTITY_PROVIDER_URL`:** this now fails with a message naming the key, unless both identity-provider addresses are set. An explicit `AUTHZ_TRUSTED_PROVIDERS` list does not exempt it.
- **Ready before the wiring lands:** the files are mounted but nothing reads them yet. Pod readiness is not affected, because the agent does not call `keys.ReadDir` yet.

**Proposed, not done**
- The agent reads `/etc/authz/providers` at its fixed path. Nothing in the chart sets it, and the Go side has no setting either, as `ReadDir`'s error message says.
- `AUTHZ_M2M_TOKEN_URL` in the Deployment still builds its URL with `printf`, so a trailing slash on `IDENTITY_PROVIDER_URL` doubles there. It should use `authz-agent.joinURL`, but that changes an existing render, so I left it.
- The rest of `deployment.yaml`, `configmap.yaml` and the other templates still use hand-quoted interpolation, which `check-chart.mjs` reports. I did not touch those lines.
- The `check-jsonschema` step in the new tests only runs if that tool is installed. CI could install it, or a Go test could validate the rendered files against the schema.
- I did not test the projected-volume layout on a real cluster. Rendering and schema validation cover it, but a kind cluster would show that `ReadDir` sees only the two files.
