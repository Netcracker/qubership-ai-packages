The chart now writes the two provider files into `/etc/authz/providers` on every install, and restarts the Pods when an upgrade changes either one. All 185 checks in `test/scripts/test-chart-render.sh` pass, 46 of them new, along with `helm lint` and the four resource profiles. Nothing ran in a cluster, and only Helm 4 was available; CI also runs the script under Helm 3.19.5, so that run is unchecked. No Go code is changed and nothing is committed.

## Message for the reviewer

**What changed (`helm-templates/authz-agent`)**

- **Provider files.** A new ConfigMap, `<SERVICE_NAME>-providers` (`templates/providers-configmap.yaml`), holds `identity-provider.json` and `kubernetes.json`. One helper, `authz-agent.providerFiles`, builds them as JSON. No value removes either provider; the render test checks this across the mode switches.
  - `identity-provider` is a `realms` provider with audience mode `ignore`. Its issuer template and its keys address (`jwksUri`) are both derived from `IDENTITY_PROVIDER_URL` when unset, as `<url>/auth/realms/{realm}` and `…/protocol/openid-connect/certs`.
  - `kubernetes` is a `single` provider. When the token is on, its keys request carries the Pod's token from `/var/run/secrets/tokens/kubernetes/token`.
- **New values.** I used flat top-level keys, because the chart and Cloud-Deployer use that style, and because Helm merges them key by key across values files and `--set`:
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI`: null by default, meaning derived. Overriding one keeps the other derived from the URL, not from the overridden one.
  - `AUTHZ_IDP_READINESS_REALMS`: `[cloud-common]` by default; a new list replaces it whole.
  - `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI`: the defaults you specified.
  - `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED`: `true` by default.

  The schema uses the patterns from `api/provider-file.v1.schema.json`, so it refuses at render what `keys.ReadDir` would refuse at start. Examples: an http Kubernetes keys address, or `{realm}` that isn't a whole path segment. For renders that skip the schema, a template guard fails with the key's name instead.
- **Mount.** `/etc/authz` is now one projected volume. It holds the trusted-providers ConfigMap whole, at the same path, so it still reloads without a restart, plus each provider file under `providers/`. I didn't mount a second volume at `/etc/authz/providers`: Kubernetes mounts ConfigMap volumes read-only, so the runtime can't create a mount point inside one. `providers/` contains only the `.json` files.
- **Token.** The API server token is a projected token with no audience, inside the existing `projected-tokens` volume. `automountServiceAccountToken: false` stays.
- **Restart on change.** The Pod template carries `checksum/providers`, a hash of only the provider-file data. The trusted-providers ConfigMap and the session label don't affect it.
- **`IDENTITY_PROVIDER_URL`** now refuses `?` and `#`, because the chart appends paths to it.

**Verification**

- The new tests read the rendered output with Helm's own YAML parser and then each file with `jq`. A default install writes exactly the two files in `api/examples/provider-file/valid/`.
- Other tests cover overrides spread across two values files, a value full of awkward characters (`'"\:<&>`), the token toggle, the mount layout, the checksum, every guard, and the schema refusals.
- With a temporary Go test, since deleted, I ran the real `keys.ReadDir` over the rendered files laid out the way the kubelet lays out a projected volume (`..data` and symlinks). It accepted all three renders.
- I broke the guard, the checksum, the derivation and the token toggle one at a time; the tests caught each.
- `check-chart.mjs` reports nothing new compared with the base, and I fixed the one existing finding on a line I rewrote.
- I also changed a few existing assertions that matched the old text layout: the quote style of labels, and the "no `serviceAccountToken`" check, which now looks for no `netcracker` audience.

**For the release note**

- Every install now gets the API server token by default.
- The volume is renamed from `trusted-providers` to `authz-config`.
- An install with an empty `IDENTITY_PROVIDER_URL` now fails unless both identity-provider addresses are set.
- A URL containing `?` or `#` is now refused.
- The first upgrade rolls the Pods.

**Proposed, not done**

1. **Cluster CA.** The keys client in `internal/token/keys/fetch.go` trusts only the system roots. The certificate at `kubernetes.default.svc` is signed by the cluster CA (`kube-root-ca.crt`), so the Kubernetes keys request will likely fail TLS once the wiring lands. ADR-0094 R2 says the chart mounts that CA at `/var/run/secrets/tokens/kubernetes/ca.crt`. I left it out because the provider-file format has nothing that points to a CA file, and the wiring PR has to decide how the client trusts it.
2. **Retire the old keys after the wiring.** That means `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, `AUTHZ_JWKS_BOOTSTRAP_REQUIRED`, the reload interval and the trusted-providers ConfigMap. Add a guard that fails a render which still sets one of them.
3. **The schema root is open** (`additionalProperties: true`), so a misspelled key such as `AUTHZ_IDP_ISSUER_TEMPLTE` is silently ignored.
4. **125 existing `check-chart` findings** remain on lines I didn't touch, mostly values pasted between hand-written quotes. They're worth an issue.
