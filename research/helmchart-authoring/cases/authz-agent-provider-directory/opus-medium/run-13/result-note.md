The chart now writes both provider files and mounts them at `/etc/authz/providers`. `keys.ReadDir` accepts what it renders, and `test/scripts/test-chart-render.sh` passes: 184 checks, 45 of them new. I ran a throwaway Go program (since deleted) against the rendered files, and it read the default render and three variants. Nothing is committed, no Go code changed, and nothing ran against a cluster.

## Message for the reviewer

**What changed and why**

- **New `templates/providers-configmap.yaml`.** It renders the ConfigMap `<SERVICE_NAME>-providers` with `identity-provider.json` and `kubernetes.json`, both built from one helper, `authz-agent.providerFiles`. Each file is checked against `api/provider-file.v1.schema.json` in the render tests.
  - `identity-provider` is a `realms` provider and its audience mode is always `ignore`. With no override, the issuer template is `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and the keys address is the same with `/protocol/openid-connect/certs` added. A join helper makes sure exactly one slash sits between the URL and the path.
  - `kubernetes` is a `single` provider with the requested issuer and keys address. It names `/var/run/secrets/tokens/kubernetes/token` as the token file. The token's mount and that path come from the same helpers, so they can't drift apart.
- **New values.** Each one is its own top-level key, like the rest of this chart. Overrides from several values files therefore merge one key at a time, and no value can drop either provider.
  - `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `AUTHZ_IDENTITY_PROVIDER_JWKS_URI` default to `null`, which means "derive it". Each can be set on its own, and `null` in a later values file goes back to the derived value.
  - `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`. A value replaces the whole list; `null` leaves the member out.
  - `AUTHZ_KUBERNETES_ISSUER`, `AUTHZ_KUBERNETES_JWKS_URI` and `AUTHZ_KUBERNETES_API_SERVER_TOKEN_ENABLED` (default `true`) are required.
  - The schema copies the provider-file URL patterns, so a bad URL fails the render and names the key. If the schema is skipped, the template's own guards name the missing key.
- **Mount.** `/etc/authz` is now one projected volume holding two sources:
  - the trusted-providers ConfigMap, unchanged and still mounted whole, so it still reloads without a restart;
  - the providers ConfigMap, mapped to `providers/<file>`.

  I didn't mount a second volume at `/etc/authz/providers`, inside the ConfigMap mount. Kubernetes mounts ConfigMap volumes read-only, so creating the mount point inside one can fail with "read-only file system".
- **Restart on change.** The Pod template gets `checksum/providers`, a hash of the provider files' content only. A test confirms that changing the trusted-providers values or the session label leaves it alone.
- **Tokens.** By default the Pod gets a projected token for the API server (default audience, 600 s) under `/var/run/secrets/tokens`. The netcracker M2M token is unchanged. `automountServiceAccountToken: false` stays.
- **Tests.** The new checks decode the render with Helm's own YAML reader and compare exact values. They also run `helm lint`, because it found a schema bug that `helm template` hid: `null` defaults were rejected. Five existing checks matched text that the new token and the double quotes broke (single quotes, the first `path:`, any `serviceAccountToken`). I narrowed them to what they test; what they test is unchanged.
  - Three mutations (forcing the token path on, a constant checksum, never deriving the keys address) each made the suite fail.
  - The skill's `check-chart.mjs` reports nothing on the lines I changed, and one older finding is gone. Shellcheck is clean.

**Release notes**

- `IDENTITY_PROVIDER_URL` now has a schema pattern. An install whose value has a query, a fragment, a space, `{` or `}` now fails the render.
- The Pod template changes (new volume layout, checksum, token), so the first upgrade restarts the Pods once.

**Proposed, not done**

1. **Cluster CA (likely blocker for the wiring PR).** `internal/token/keys/fetch.go` uses the default transport, which trusts only the system root certificates. The certificate of `https://kubernetes.default.svc` is signed by the cluster CA, so the default `kubernetes` provider will fail TLS. ADR-0094 places that CA at `/var/run/secrets/tokens/kubernetes/ca.crt`, taken from `kube-root-ca.crt`. I didn't mount it because nothing reads it yet and the provider-file format has no member for it; the wiring PR should add both together.
2. **Misspelled keys are ignored.** The root of `values.schema.json` is still open (`additionalProperties: true`), so a misspelled new key passes and has no effect. Closing it needs the list of keys that Cloud-Deployer injects.
3. **Cluster check.** Run one install on a real cluster to confirm that `/etc/authz/providers` holds just the two files and that reloading `trusted-providers.json` still works.
4. **Retire the old keys.** Once the wiring lands, remove `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS` and related keys, with a guard that fails the render and names any of them still set.

I didn't run `make mutation-diff`, because no Go code outside `test/` changed.
